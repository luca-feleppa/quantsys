"""
Script 02 — Training with Knowledge Distillation support.

Modes:
  - Standard:     python scripts/02_train.py
  - Distillation: python scripts/02_train.py --distill --teacher itransformer

Distillation mode:
  1. Loads the pre-trained teacher
  2. Transfers the output-head weights to the student model
  3. Uses a mixed loss: 0.7 × real_loss + 0.3 × distillation_loss
  4. Cuts epochs to 60% (accelerated convergence)
"""
import json, logging, math, os, shutil, subprocess, sys, time
from datetime import datetime
from pathlib import Path

# aliases to avoid shadowing by local variables with matching names
_json = json
_sh   = shutil

# CPU/BLAS caps from config (must precede numpy/torch imports)
import yaml as _yaml
with open(Path(__file__).resolve().parent.parent / "config" / "default.yaml", encoding="utf-8") as _f:
    _cpu_frac = _yaml.safe_load(_f).get("hardware", {}).get("cpu_fraction", 0.5)
_cpu_limit = str(max(1, int(os.cpu_count() * _cpu_frac)))
os.environ.setdefault("OMP_NUM_THREADS",      _cpu_limit)
os.environ.setdefault("MKL_NUM_THREADS",      _cpu_limit)
os.environ.setdefault("OPENBLAS_NUM_THREADS",  _cpu_limit)
os.environ.setdefault("NUMEXPR_NUM_THREADS",   _cpu_limit)

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F
from torch.utils.data import DataLoader, TensorDataset

torch.set_num_threads(int(_cpu_limit))

from quantsys.utils import load_config, setup_logging, setup_device, ensure_dirs, models_root, dataset_npz_path, canonical_state_for, state_of_dataset
from quantsys.model import QuantLSTM, student_t_nll, quantile_loss, EarlyStopping, set_clip_bounds

log = logging.getLogger("quantsys.script.02")


# directional accuracy — fraction of correctly predicted signs
def directional_accuracy(y_true, y_pred):
    return float(np.mean(np.sign(y_true) == np.sign(y_pred)))


# lightweight metric set for frequent logging (DA + global spearman)
def prediction_metrics_fast(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    """Lightweight metrics for intermediate validation: DA + global spearman only."""
    # lightweight set for frequent logging; see prediction_metrics for full
    da = directional_accuracy(y_true, y_pred)
    try:
        from scipy.stats import spearmanr
        with np.errstate(invalid='ignore'):
            corr, _ = spearmanr(y_true, y_pred)
        sp = float(corr) if not np.isnan(corr) else 0.0
    except Exception:
        sp = 0.0
    return {"directional_acc": da, "spearman": sp,
            "spearman_pvalue": 1.0, "weighted_hit_rate": 0.0,
            "ic_mean": 0.0, "icir": 0.0}


# full predictive metric set (DA, spearman, WHR, IC, ICIR)
def prediction_metrics(y_true: np.ndarray, y_pred: np.ndarray) -> dict:
    """
    Full predictive-quality metrics (Fix 7).
    Handles degenerate cases correctly (constant arrays, NaN).
    """
    from scipy.stats import spearmanr

    da = directional_accuracy(y_true, y_pred)

    try:
        with np.errstate(invalid='ignore'):
            corr, p_value = spearmanr(y_true, y_pred)
        spearman = float(corr)   if not np.isnan(corr)    else 0.0
        p_val    = float(p_value) if not np.isnan(p_value) else 1.0
    except Exception:
        spearman, p_val = 0.0, 1.0

    # Weighted Hit Rate — weighs correct signs by |y|, so big moves count more
    correct_mask = np.sign(y_true) == np.sign(y_pred)
    total_abs    = np.abs(y_true).sum()
    weighted_hr  = float(np.abs(y_true[correct_mask]).sum() / (total_abs + 1e-10))

    # IC/ICIR over K non-overlapping temporal slices.
    # Fix 2026-06-02: previous window=50 was inflated by autocorrelation
    # (target h=30 → consecutive samples share 29 candles → local spearman
    # measured signal persistence, not skill). K=5 slices of ≥1000 samples
    # each are independent → Spearman per slice ≈ genuine skill.
    n_periods       = 5
    min_per_period  = 1000
    if len(y_true) >= n_periods * min_per_period:
        slice_size = len(y_true) // n_periods
        ics = []
        for k in range(n_periods):
            s, e = k * slice_size, (k + 1) * slice_size
            yt = y_true[s:e]; yp = y_pred[s:e]
            if yt.std() < 1e-10 or yp.std() < 1e-10:
                continue
            with np.errstate(invalid='ignore'):
                ic, _ = spearmanr(yt, yp)
            if not np.isnan(ic):
                ics.append(ic)
        if len(ics) > 1:
            ics_arr = np.array(ics)
            ic_mean = float(ics_arr.mean())
            icir    = float(ic_mean / (ics_arr.std() + 1e-10))
        else:
            ic_mean, icir = spearman, 0.0
    else:
        # test set too small for independent slices → fall back to global Spearman
        ic_mean, icir = spearman, 0.0

    return {
        "directional_acc":    da,
        "spearman":           spearman,
        "spearman_pvalue":    p_val,
        "weighted_hit_rate":  weighted_hr,
        "ic_mean":            ic_mean,
        "icir":               icir,
    }


# scheduler: linear warmup followed by cosine decay down to min_frac
class CosineWarmup(torch.optim.lr_scheduler.LambdaLR):
    # store warmup/total/min_frac params and register the LR lambda
    def __init__(self, opt, warmup, total, min_frac=0.05):
        self.w, self.t, self.m = warmup, total, min_frac
        super().__init__(opt, self._lr)
    # per-step LR multiplier: linear warmup then cosine decay
    def _lr(self, step):
        if step < self.w: return step / max(self.w, 1)
        p = (step - self.w) / max(self.t - self.w, 1)
        return self.m + (1 - self.m) * 0.5 * (1 + math.cos(math.pi * p))


# one training epoch (asymmetric loss + CRPS + distill + mixup + grad accum)
# Batches gathered on the GPU from tensors that live there (QUANTSYS_GPU_DATA=1).
# On Windows the DataLoader runs with 0 workers and assembles every batch row by row
# in Python: 20.3 -> 14.5 ms per step measured on the RTX 2070. Same samples per epoch,
# but a different shuffle stream, so runs are not bit-identical to the DataLoader path.
class DeviceBatches:
    def __init__(self, tensors, batch_size, shuffle, device):
        self.t = [x.to(device) for x in tensors]
        self.bs, self.shuffle, self.device = batch_size, shuffle, device
        self.n = len(self.t[0])

    def __len__(self):
        return math.ceil(self.n / self.bs)

    def __iter__(self):
        idx = torch.randperm(self.n) if self.shuffle else torch.arange(self.n)
        for i in idx.to(self.device).split(self.bs):
            yield [x[i] for x in self.t]


def run_train(model, loader, opt, scaler, sched, device, use_amp, has_macro,
              asym_alpha: float = 2.0, asym_threshold: float = 0.002,
              crps_weight: float = 0.0, grad_accum_steps: int = 1,
              multitask_alpha: float = 0.7, multitask_threshold: float = 0.0001,
              use_distillation: bool = False, distill_alpha: float = 0.3,
              batch_size: int = 32, dv_lambda: float = 0.0,
              input_noise_std: float = 0.0,
              use_sample_weights: bool = False,
              mixup_alpha: float = 0.0,
              crps_distill_weight: float = 0.0,
              use_regime_gate: bool = False,
              attn_entropy_lambda: float = 0.0,
              median_scale: float = None):
    """Training with asymmetric loss + auxiliary CRPS + distillation + direction-value loss.

    If use_distillation=True, the dataloader carries soft labels as extra
    tensors (mu, ls2, lnu) that are extracted from the batch — shuffle-safe.

    If use_sample_weights=True, the dataloader carries a per-sample weight
    tensor as the LAST element of the batch. Weights are proportional to
    |target| / std(target), so large moves contribute more to the gradients
    than sideways noise.

    If use_regime_gate=True (A3 regime-MoE), the dataloader carries the (N,3)
    regime gate as an extra tensor placed BEFORE any sample weights (i.e. last
    or second-to-last): popped from the tail with the same pattern and passed
    to forward as `g=`. The resulting loss is on the MIXTURE (the regime_moe
    forward already returns the mixed output via total variance law /
    Vincentization) — pinball on the mixed quantiles, Student-t NLL on the
    mixture. Default False = bit-identical behaviour.
    """
    from quantsys.model.distillation import distillation_loss_t_student
    from quantsys.model import direction_value_loss

    # under distill the teacher already calibrates sigma/nu via soft labels;
    # keeping CRPS on the supervised loss would fight that signal.
    _crps_effective = crps_distill_weight if use_distillation else crps_weight

    model.train(); total = 0.0
    _grad_norms_acc = []  # pre-clip norms to detect exploding/vanishing grads
    # A10 — H_norm accumulators (only if λ>0). They stay at zero on the
    # production path, where the branch that increments them never runs.
    entropy_sum, entropy_n = 0.0, 0
    opt.zero_grad(set_to_none=True)
    for step, batch in enumerate(loader):
        # when present, sample weights are ALWAYS the last tensor in the batch
        if use_sample_weights:
            batch, sw_batch = list(batch[:-1]), batch[-1].to(device, non_blocking=True)
        else:
            batch, sw_batch = list(batch), None

        # regime gate (A3): tail tensor after the sample-weights pop.
        if use_regime_gate:
            batch, g_batch = list(batch[:-1]), batch[-1].to(device, non_blocking=True)
        else:
            g_batch = None

        if use_distillation:
            if has_macro:
                Xb, Xm, yb, t_mu, t_ls2, t_lnu = [x.to(device, non_blocking=True) for x in batch]
            else:
                Xb, yb, t_mu, t_ls2, t_lnu = [x.to(device, non_blocking=True) for x in batch]; Xm = None
        elif has_macro:
            Xb, Xm, yb = [x.to(device, non_blocking=True) for x in batch]
        else:
            Xb, yb = [x.to(device, non_blocking=True) for x in batch]; Xm = None
        if input_noise_std > 0:
            Xb = Xb + torch.randn_like(Xb) * input_noise_std  # gaussian input noise

        # temporal mixup (B,T,F): single lam per batch for AMP stability;
        # mixes target/macro/soft labels; weights/dir labels follow the original i.
        if mixup_alpha > 0:
            lam = float(torch.distributions.Beta(
                torch.tensor(mixup_alpha), torch.tensor(mixup_alpha)
            ).sample().item())
            lam = max(lam, 1.0 - lam)  # bias toward the original sample
            perm = torch.randperm(Xb.size(0), device=Xb.device)
            Xb = lam * Xb + (1.0 - lam) * Xb[perm]
            yb = lam * yb + (1.0 - lam) * yb[perm]
            if Xm is not None:
                Xm = lam * Xm + (1.0 - lam) * Xm[perm]
            if use_distillation:
                t_mu  = lam * t_mu  + (1.0 - lam) * t_mu[perm]
                t_ls2 = lam * t_ls2 + (1.0 - lam) * t_ls2[perm]
                t_lnu = lam * t_lnu + (1.0 - lam) * t_lnu[perm]
            # the gate follows the input mixup (convex combination → stays
            # on the simplex); no input noise on the gate (it's a prob).
            if g_batch is not None:
                g_batch = lam * g_batch + (1.0 - lam) * g_batch[perm]
        with torch.amp.autocast(device_type=device.type, enabled=use_amp):
            # regime-MoE path passes g= to forward; default path UNCHANGED.
            if g_batch is not None:
                out = model(Xb, Xm, g=g_batch)
            else:
                out = model(Xb, Xm) if has_macro else model(Xb)

            # branch on model output head (quantile vs t-Student)
            if model.loss_type == "quantile":
                quantile_preds = out[0]
                main_loss = quantile_loss(yb, quantile_preds,
                                         sample_weights=sw_batch, median_scale=median_scale)
            else:
                mu, log_s2, log_nu = out[0], out[1], out[2]
                main_loss = student_t_nll(yb, mu, log_s2, log_nu,
                                         asymmetry_alpha=asym_alpha,
                                         large_move_threshold=asym_threshold,
                                         crps_weight=_crps_effective,
                                         sample_weights=sw_batch)

            # multitask head — SHORT/HOLD/LONG with soft labels driven by |y|
            # (larger |y| -> stronger directional confidence).
            if model.use_multitask:
                dir_logits = out[-1]
                thr = multitask_threshold
                conf = torch.tanh(yb.abs() / max(thr, 1e-8))
                soft_labels = torch.zeros(yb.shape[0], 3, device=yb.device)
                soft_labels[:, 1] = 1.0 - conf  # HOLD
                soft_labels[:, 2] = torch.where(yb > 0, conf, torch.zeros_like(conf))  # LONG
                soft_labels[:, 0] = torch.where(yb < 0, conf, torch.zeros_like(conf))  # SHORT
                dir_loss = -(soft_labels * F.log_softmax(dir_logits, dim=-1)).sum(dim=-1).mean()
                loss_real = multitask_alpha * main_loss + (1 - multitask_alpha) * dir_loss
            else:
                loss_real = main_loss

            # direction-value loss — penalises wrong-sign mu predictions
            if dv_lambda > 0 and model.loss_type != "quantile":
                loss_real = loss_real + direction_value_loss(yb, mu, lambda_dv=dv_lambda)

            # distillation loss — soft labels pulled from batch (shuffle-safe)
            if use_distillation:
                # for quantile heads we map q50/IQR to mu/log-sigma equivalents
                # so we can reuse the t-Student distillation loss.
                if model.loss_type == "quantile":
                    s_mu  = out[0][:, 2]
                    s_ls2 = (out[0][:, 4] - out[0][:, 0]).clamp(min=1e-6)
                    s_lnu = torch.full_like(s_mu, 5.0)
                else:
                    s_mu, s_ls2, s_lnu = out[0], out[1], out[2]

                d_loss = distillation_loss_t_student(
                    s_mu, s_ls2, s_lnu, t_mu, t_ls2, t_lnu
                )
                loss = (1.0 - distill_alpha) * loss_real + distill_alpha * d_loss
            else:
                loss = loss_real

            # A10 (STATUS 2026-07-28 pre-reg) — attention entropy penalty. Effective
            # objective on the quantile branch: 0.7·pinball + 0.3·CE + λ·H_norm.
            # H_norm ∈ [0,1] (entropy normalized by log N), so λ is the MAXIMUM cost
            # in loss units. At λ=0 the block is skipped entirely and
            # `attn_entropy_penalty()` is never called → unchanged path.
            # `getattr`: only the iTransformer exposes the penalty (nhits/tcnmamba don't).
            if attn_entropy_lambda > 0:
                _pen_fn = getattr(model, "attn_entropy_penalty", None)
                _pen = _pen_fn() if _pen_fn is not None else None
                if _pen is not None:
                    loss = loss + attn_entropy_lambda * _pen
                    entropy_sum += float(_pen.detach()); entropy_n += 1

            loss = loss / grad_accum_steps
        loss_val = loss.item() * grad_accum_steps
        # NaN/Inf skip to avoid poisoning AMP scaler statistics
        if math.isnan(loss_val) or math.isinf(loss_val):
            opt.zero_grad(set_to_none=True)
            continue

        scaler.scale(loss).backward()
        total += loss_val

        # optimizer step every grad_accum_steps (gradient accumulation)
        if (step + 1) % grad_accum_steps == 0 or step + 1 == len(loader):
            scaler.unscale_(opt)
            # keep pre-clip norm to monitor exploding/vanishing gradients
            gnorm = nn.utils.clip_grad_norm_(model.parameters(), _GRAD_CLIP)
            try:
                _grad_norms_acc.append(float(gnorm.item()))
            except Exception:
                pass
            scaler.step(opt); scaler.update()
            opt.zero_grad(set_to_none=True)
            if sched is not None:
                sched.step()

    # stash grad-norm stats on opt so the main loop can fetch them
    if _grad_norms_acc:
        import numpy as _np_g
        _opt_state = getattr(opt, "_qs_gradnorm_stats", None)
        opt._qs_gradnorm_stats = {
            "mean": float(_np_g.mean(_grad_norms_acc)),
            "p95":  float(_np_g.percentile(_grad_norms_acc, 95)),
            "max":  float(max(_grad_norms_acc)),
        }
    # A10 — epoch-mean H_norm stashed on `opt` (same pattern as the grad
    # norms): run_train's return contract stays unchanged and the main loop can
    # log the H_norm trajectory without a new signature.
    opt._qs_attn_entropy = (entropy_sum / entropy_n) if entropy_n else None
    return total / len(loader)


# one eval epoch — symmetric NLL + collect mu/sigma/nu for the metrics
def run_eval(model, loader, device, has_macro, full_metrics: bool = False,
             use_regime_gate: bool = False, median_scale: float = None):
    """Validation with standard symmetric loss for comparability across runs.

    Returns (loss, mu_arr, y_arr, metrics, sigma_arr, nu_arr).
    sigma_arr and nu_arr are always computed to avoid a second forward pass.

    use_regime_gate=True (A3): the (N,3) regime gate is the LAST tensor of
    the eval batch (val/test carry no sample weights) and is passed to the
    forward as `g=`. Default False = bit-identical.
    """
    # SWA AveragedModel hides loss_type — resolve via .module once
    loss_type = getattr(model, "loss_type", None)
    if loss_type is None and hasattr(model, "module"):
        loss_type = getattr(model.module, "loss_type", "t_student")
    if loss_type is None:
        loss_type = "t_student"

    model.eval(); total, mus, ys, sigs, nus = 0.0, [], [], [], []
    with torch.inference_mode():
        for batch in loader:
            # pop the regime gate (A3) from the batch tail, when active.
            if use_regime_gate:
                g_b   = batch[-1].to(device, non_blocking=True)
                batch = batch[:-1]
            else:
                g_b = None
            if has_macro:
                Xb, Xm, yb = [x.to(device, non_blocking=True) for x in batch]
                out = model(Xb, Xm, g=g_b) if g_b is not None else model(Xb, Xm)
            else:
                Xb, yb = [x.to(device, non_blocking=True) for x in batch]
                out = model(Xb, g=g_b) if g_b is not None else model(Xb)

            if loss_type == "quantile":
                quantile_preds = out[0]
                total += quantile_loss(yb, quantile_preds, median_scale=median_scale).item()
                mu_batch = quantile_preds[:, 2]  # q50 as point estimate
                iqr = (quantile_preds[:, 3] - quantile_preds[:, 1]).abs()  # proxy for sigma
                sigs.append(iqr.cpu().numpy())
                nus.append(np.full(len(iqr), 10.0))  # placeholder nu
            else:
                mu_batch = out[0]
                total += student_t_nll(yb, out[0], out[1], out[2]).item()
                sigs.append((F.softplus(out[1])+1e-6).sqrt().cpu().numpy())
                nus.append((F.softplus(out[2])+2.0+1e-6).cpu().numpy())

            mus.append(mu_batch.cpu().numpy()); ys.append(yb.cpu().numpy())
    mu_arr = np.concatenate(mus); y_arr = np.concatenate(ys)
    sigma_arr = np.concatenate(sigs); nu_arr = np.concatenate(nus)
    _mfn = prediction_metrics if full_metrics else prediction_metrics_fast
    metrics = _mfn(y_arr, mu_arr)
    return total / len(loader), mu_arr, y_arr, metrics, sigma_arr, nu_arr


_GRAD_CLIP = 1.0  # overridden by main() from config


# align Markov-Switching regime labels to validation samples (merge_asof)
def _load_val_regimes(data) -> "np.ndarray | None":
    """Aligns the (Markov-Switching) regime labels to the validation samples.

    Reads `data/regime_probs.parquet` (produced by 01b_download_macro.py), which
    holds `regime_dominant` for each daily timestamp. Aligns it with `t_val`
    from the npz dataset via backward merge_asof (last known regime).

    Returns:
        np.ndarray (N_val,) of int regime labels, or None if data is missing.
    """
    if "t_val" not in data.files:
        log.info("Stratified val: t_val non nel dataset → skip per-regime metrics")
        return None
    reg_path = Path("data") / "regime_probs.parquet"
    if not reg_path.exists():
        log.info(f"Stratified val: {reg_path} non trovato → skip per-regime metrics")
        return None
    try:
        import pandas as pd
        df_reg = pd.read_parquet(reg_path)
        if "regime_dominant" not in df_reg.columns:
            log.info("Stratified val: regime_dominant non presente nel parquet → skip")
            return None
        # needs a timestamp index/column compatible with t_val
        if not isinstance(df_reg.index, pd.DatetimeIndex):
            tcol = next((c for c in ("open_time", "timestamp", "date") if c in df_reg.columns), None)
            if tcol is None:
                log.info("Stratified val: nessuna colonna timestamp nel parquet → skip")
                return None
            df_reg = df_reg.set_index(pd.to_datetime(df_reg[tcol])).sort_index()
        else:
            df_reg = df_reg.sort_index()
        # merge_asof needs identical dt resolution (ns) and tz-naive on both sides
        def _to_ns_naive(idx_or_series):
            s = pd.to_datetime(idx_or_series)
            if getattr(s, "tz", None) is not None:
                s = s.tz_convert("UTC").tz_localize(None)
            return s.astype("datetime64[ns]")
        df_reg.index = _to_ns_naive(df_reg.index)
        t_val_raw = data["t_val"]
        t_val = _to_ns_naive(pd.Index(pd.to_datetime(t_val_raw)))
        df_val = pd.DataFrame({"_t": t_val})
        merged = pd.merge_asof(
            df_val.sort_values("_t"),
            df_reg[["regime_dominant"]].reset_index().rename(columns={df_reg.index.name or "index": "_t"}),
            on="_t", direction="backward"
        )
        regimes = merged["regime_dominant"].to_numpy()
        # merge_asof sorts the result — restore original t_val ordering
        order = np.argsort(np.argsort(t_val.values))
        regimes = regimes[order]
        return regimes
    except Exception as e:
        log.warning(f"Stratified val: errore caricamento regime — {e}")
        return None


# t-Student NLL computed separately for each market regime
def _per_regime_nll(mu_arr, sigma_arr, nu_arr, y_arr, regimes) -> dict:
    """Computes a separate val_nll for each regime (Student-t NLL).

    Returns: dict {regime_id: nll_value}. NaN regimes skipped.
    """
    if regimes is None or len(regimes) != len(y_arr):
        return {}
    # t-Student NLL with sigma/nu already in natural space (closed form below)
    # log p(y|mu,sigma,nu) = lgamma((nu+1)/2) - lgamma(nu/2) - 0.5*log(nu*pi)
    #                        - log(sigma) - ((nu+1)/2)*log(1 + (y-mu)^2/(nu*sigma^2))
    from scipy.special import gammaln
    sigma2 = np.clip(sigma_arr.astype(np.float64), 1e-8, None) ** 2
    nu = np.clip(nu_arr.astype(np.float64), 2.01, None)
    z2 = (y_arr.astype(np.float64) - mu_arr.astype(np.float64)) ** 2 / (nu * sigma2)
    nll = -(gammaln((nu + 1) / 2) - gammaln(nu / 2) - 0.5 * np.log(nu * np.pi)
            - 0.5 * np.log(sigma2) - ((nu + 1) / 2) * np.log1p(z2))
    valid = ~np.isnan(regimes.astype(float))
    out = {}
    for r in np.unique(regimes[valid]):
        mask = (regimes == r) & valid
        if mask.sum() < 10:
            continue
        out[int(r)] = float(nll[mask].mean())
    return out


# parse distillation CLI flags (--distill, --teacher, alpha schedule)
def _parse_distill_args():
    """Parse --distill and --teacher CLI flags."""
    import argparse
    parser = argparse.ArgumentParser(description="Training on the current dataset; writes models/{arch}")
    parser.add_argument("--distill", action="store_true",
                        help="Enable knowledge distillation from teacher")
    parser.add_argument("--teacher", type=str, default="itransformer",
                        help="Teacher architecture (default: itransformer)")
    parser.add_argument("--multi-teacher", action="store_true",
                        help="Use all 3 architectures as weighted teachers")
    parser.add_argument("--distill-alpha", type=float, default=0.6,
                        help="Initial weight for distillation loss (default: 0.6; scheduled to --distill-alpha-final)")
    parser.add_argument("--distill-alpha-final", type=float, default=0.1,
                        help="Final distillation alpha after decay (default: 0.1)")
    parser.add_argument("--distill-alpha-decay-epochs", type=int, default=20,
                        help="Epoche per decay lineare di distill_alpha (default: 20)")
    parser.add_argument("--student-epoch-fraction", type=float, default=0.6,
                        help="Fraction of epochs for student training (default: 0.6)")
    parser.add_argument("--n-ensemble", type=int, default=None,
                        help="Override n_ensemble from config (used by --distill pipeline)")
    parser.add_argument("--mc-samples", type=int, default=1,
                        help="MC Dropout samples per teacher in distillation (default: 1 = deterministico). "
                             "Valori tipici: 5-10 per soft labels stocastiche che catturano uncertainty teacher")
    args, _ = parser.parse_known_args()
    return args


# entrypoint — setup, data, ensemble loop, training, test eval, artifact export
def main():
    global _GRAD_CLIP
    # Force UTF-8 on stdout/stderr — avoids cp1252 UnicodeEncodeError on Unicode banners when
    # output is redirected/piped on Windows (e.g. `02_train.py *> file.log`, or background).
    # Bug observed 2026-06-06 (background distill → exit 1 on the final print, model already
    # saved). Same fix as 04_live_signals.py / run_all.py / 99_replay_live_vs_training.py.
    import sys as _sys
    for _stream in (_sys.stdout, _sys.stderr):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    distill_args = _parse_distill_args()     # first: --help must exit before anything is written
    setup_logging()
    cfg   = load_config("config/default.yaml")
    _GRAD_CLIP = cfg.get("training", {}).get("grad_clip_norm", 1.0)
    # 2026-05-15: opt-in SN on mu_head only (anti-overfit). Default False = legacy
    # (compatible with pre-2026-05-15 checkpoints).
    from quantsys.model import set_sn_on_mu_only
    set_sn_on_mu_only(bool(cfg.get("training", {}).get("sn_on_mu_only", False)))

    use_distillation = distill_args.distill
    use_multi_teacher = distill_args.multi_teacher
    teacher_arch     = distill_args.teacher
    distill_alpha    = distill_args.distill_alpha
    distill_alpha_final = distill_args.distill_alpha_final
    distill_alpha_decay_epochs = distill_args.distill_alpha_decay_epochs
    student_epoch_frac = distill_args.student_epoch_fraction
    mc_samples = max(1, int(getattr(distill_args, "mc_samples", 1)))

    # create timestamped experiment dir — archives each run (config + metrics)
    exp_name = datetime.now().strftime("%Y%m%d_%H%M%S")
    # env-aware out_dir — redirects the WRITE to QUANTSYS_MODELS_ROOT keeping the
    # config arch-name (default "models/{arch}" = identical). Isolates an experimental
    # train/distill from the LIVE model (e.g. models/itransformer of the 04b forward test).
    _out_dir_early = models_root() / Path(cfg["training"]["output_dir"]).name
    exp_dir  = _out_dir_early / "experiments" / exp_name
    exp_dir.mkdir(parents=True, exist_ok=True)

    # persist the config used (reproducibility)
    try:
        shutil.copy("config/default.yaml", exp_dir / "config.yaml")
    except Exception as _e:
        log.warning(f"Impossibile copiare config: {_e}")

    # record the git hash when available (code traceability)
    try:
        git_hash = subprocess.check_output(
            ["git", "rev-parse", "--short", "HEAD"],
            stderr=subprocess.DEVNULL, cwd=str(Path(__file__).parent.parent)
        ).decode().strip()
    except Exception:
        git_hash = "no-git"

    exp_meta = {
        "timestamp": exp_name,
        "git_hash":  git_hash,
        "python":    sys.version.split()[0],
        "config":    cfg,
    }
    with open(exp_dir / "meta.json", "w", encoding="utf-8") as _f:
        json.dump(exp_meta, _f, indent=2, default=str)

    log.info(f"Experiment tracking: {exp_dir}  (git={git_hash})")

    tcfg  = cfg["training"]; mcfg = cfg["model"]
    hwcfg = cfg["hardware"]; mccfg = cfg.get("macro", {})
    device = setup_device(cfg)
    # same env-aware root as _out_dir_early (WRITE isolable via QUANTSYS_MODELS_ROOT).
    out_dir = _out_dir_early
    ensure_dirs(str(out_dir))
    out_dir.mkdir(parents=True, exist_ok=True)

    # env-aware npz path (QUANTSYS_DATASET_NPZ, default unchanged — DVOL probe).
    _npz = dataset_npz_path()
    # Path comparison (not strings): on Windows str(Path) uses backslashes
    # → the string compare ALWAYS fired (spurious warning on every run).
    if _npz != Path("data/lstm_dataset.npz"):
        log.warning(f"Dataset OVERRIDE via QUANTSYS_DATASET_NPZ: {_npz}")
    data  = np.load(str(_npz), allow_pickle=True)
    # `copy=False` — on an ALREADY-float32 npz member `astype` returns the same
    # ndarray instead of allocating a copy, and `torch.from_numpy` shares its
    # buffer: load-time peak memory drops by ~2.42 GiB on the production dataset,
    # bit-identically. ⚠ This is safe ONLY because `NpzFile.__getitem__`
    # materialises a fresh, unshared array on every access — otherwise the IN-PLACE
    # `clamp_` a few lines below would mutate shared state and a re-read of the same
    # key would silently return already-clipped data. That assumption is not
    # assumed: it is pinned by `tests/test_npz_load_aliasing.py`, which fails if a
    # future numpy starts caching or memory-mapping members, and which also checks
    # that no `to_t` key is re-read elsewhere in this file.
    to_t  = lambda k: torch.from_numpy(data[k].astype(np.float32, copy=False))

    X_tr, y_tr = to_t("X_train"), to_t("y_train")
    X_vl, y_vl = to_t("X_val"),   to_t("y_val")
    X_te, y_te = to_t("X_test"),  to_t("y_test")
    n_feat = X_tr.shape[2]

    # Read here, used when the state is saved: a dataset rebuilt during a long run also replaces the
    # canonical on disk, and this run's weights belong to the npz just loaded. Sandboxes have their own.
    _canon_state = None
    if not (os.environ.get("QUANTSYS_MODELS_ROOT") or os.environ.get("QUANTSYS_DATASET_NPZ")):
        _canon_state = canonical_state_for(len(y_tr), logger=log)

    # ── Stratified validation by regime (2026-05-15) ───────────────────────
    # load regime labels per val sample; if absent → None (graceful degrade)
    val_regimes = _load_val_regimes(data)
    if val_regimes is not None:
        _uniq, _cnt = np.unique(val_regimes[~np.isnan(val_regimes.astype(float))], return_counts=True)
        log.info(f"Stratified val: {len(val_regimes)} sample, distribuzione regime: "
                 + ", ".join(f"r{int(r)}={int(c)} ({c/len(val_regimes):.0%})"
                             for r, c in zip(_uniq, _cnt)))

    # adaptive clip bounds (per-feature p0.1/p99.9 from X_train); no val/test leakage
    log.info("Calcolo clip bounds adattivi da X_train (p0.1 / p99.9) ...")
    _X_flat = X_tr.reshape(-1, n_feat).numpy()
    _clip_lo = np.nanpercentile(_X_flat, 0.1, axis=0).astype(np.float32)
    _clip_hi = np.nanpercentile(_X_flat, 99.9, axis=0).astype(np.float32)
    clip_lo_t = torch.from_numpy(_clip_lo).to(device)   # (F,) — broadcastable over (B,T,F)
    clip_hi_t = torch.from_numpy(_clip_hi).to(device)
    del _X_flat

    # pre-clip once over the whole dataset (no per-batch clamp); in-model clip
    # stays for live inference on non-pre-clipped data.
    _clip_lo_cpu = torch.from_numpy(_clip_lo)
    _clip_hi_cpu = torch.from_numpy(_clip_hi)
    # IN-PLACE clamp_, not clamp(): the out-of-place form allocates a fresh
    # tensor and rebinds the name, so old and new coexist during the op — a peak
    # equal to the FULL SIZE of the tensor (X_train alone is 2.59 GB out of 15.9 GB
    # of RAM, with the npz already mapped). The tensors own their memory (to_t
    # calls .astype(), which always copies) and no view onto them survives at this
    # point (_X_flat was already deleted), so in-place is safe; the result is
    # bit-identical, element by element.
    X_tr.clamp_(_clip_lo_cpu, _clip_hi_cpu)
    X_vl.clamp_(_clip_lo_cpu, _clip_hi_cpu)
    X_te.clamp_(_clip_lo_cpu, _clip_hi_cpu)
    del _clip_lo_cpu, _clip_hi_cpu
    if n_feat > 57:
        log.info(f"  ret_kurt_20: [{_clip_lo[57]:.2f}, {_clip_hi[57]:.2f}]  "
                 f"log_ret: [{_clip_lo[9]:.2f}, {_clip_hi[9]:.2f}]")
    else:
        log.info(f"  feature[0]: [{_clip_lo[0]:.2f}, {_clip_hi[0]:.2f}]  "
                 f"n_feat={n_feat}")

    # dual-stream — read the dynamic/structural feature boundary from the dataset
    n_dynamic = int(data["n_dynamic_features"][0]) if "n_dynamic_features" in data.files else None
    if n_dynamic is not None:
        log.info(f"Dual-stream: {n_dynamic} feature dinamiche + {n_feat-n_dynamic} strutturali")
    else:
        log.info("Single-stream (n_dynamic_features non nel dataset)")

    has_macro = (mcfg.get("use_macro", True)
                 and "X_macro_train" in data.files
                 and "X_macro_val"   in data.files)
    n_macro = 0

    if has_macro:
        Xm_tr = to_t("X_macro_train"); Xm_vl = to_t("X_macro_val")
        Xm_te = to_t("X_macro_test") if "X_macro_test" in data.files \
                else Xm_vl[:1].expand(X_te.shape[0], -1)
        n_macro = Xm_tr.shape[1]
        log.info(f"MacroEncoder ATTIVO: {n_macro} features → {mccfg.get('embed_dim',16)} dim")
    else:
        log.info("MacroEncoder non presente — QuantLSTM standard.")

    # ── A3 — Regime-MoE gate (config-gated: model.head_type, absent by default) ──
    # head_type="regime_moe" enables shared backbone + 3 regime heads with an
    # external CAUSAL gate g(t)=filtered probs (never learned). Key absent or
    # "single" → ZERO behaviour change (same loss, same batches, bit-identical).
    # Gate aligned to the dataset timestamps with the same backward merge_asof
    # as the val stratification (_load_val_regimes).
    _head_type = mcfg.get("head_type", "single") or "single"
    use_regime_gate = (_head_type == "regime_moe")
    G_tr_t = G_vl_t = G_te_t = None
    if use_regime_gate:
        # scope guards — regime_moe is iTransformer-only (for now), exclusive
        # with the learned MoE and with distillation (single-output soft labels).
        if mcfg.get("architecture", "lstm") != "itransformer":
            raise ValueError(
                "model.head_type='regime_moe' è supportato SOLO con "
                "architecture='itransformer' / supported ONLY with "
                "architecture='itransformer'"
            )
        if int(mcfg.get("n_output_experts", 1)) > 1:
            raise ValueError(
                "model.head_type='regime_moe' richiede n_output_experts=1 "
                "(MoE appreso e regime-MoE mutuamente esclusivi) / requires "
                "n_output_experts=1 (learned MoE and regime-MoE are exclusive)"
            )
        if use_distillation:
            raise ValueError(
                "model.head_type='regime_moe' incompatibile con --distill "
                "(soft labels single-output) / incompatible with --distill"
            )
        for _tk in ("t_train", "t_val", "t_test"):
            if _tk not in data.files:
                raise KeyError(
                    f"regime_moe: {_tk} assente dal dataset npz — rigenerare con "
                    f"01_download_data.py / missing from the npz dataset"
                )
        from quantsys.model.regime_gate import build_regime_gate
        G_tr_t = torch.from_numpy(build_regime_gate(data["t_train"]))
        G_vl_t = torch.from_numpy(build_regime_gate(data["t_val"]))
        G_te_t = torch.from_numpy(build_regime_gate(data["t_test"]))
        log.info(
            f"Regime-MoE ATTIVO (A3): gate (N,3) da regime_probs.parquet — "
            f"medie train={np.round(G_tr_t.mean(dim=0).numpy(), 3).tolist()}  "
            f"val={np.round(G_vl_t.mean(dim=0).numpy(), 3).tolist()}"
        )

    # ── Sample weights proportional to |target| (large moves contribute more) ──
    # per-sample weights ∝ |y|/std(y) — big moves contribute more to the loss
    _sw_alpha = tcfg.get("sample_weight_alpha", 0.0)
    _use_sw   = _sw_alpha > 0.0
    if _use_sw:
        _y_std = y_tr.std().clamp(min=1e-8)
        sample_weights_tr = 1.0 + _sw_alpha * (y_tr.abs() / _y_std)
        log.info(f"Sample weighting ATTIVO: alpha={_sw_alpha:.1f}  "
                 f"y_std={_y_std:.6f}  "
                 f"w_range=[{sample_weights_tr.min():.2f}, {sample_weights_tr.max():.2f}]  "
                 f"w_mean={sample_weights_tr.mean():.2f}")
    else:
        sample_weights_tr = None
        log.info("Sample weighting disabilitato (sample_weight_alpha=0)")

    # ── Anti-trap guard: loss keys that are INERT on the quantile branch ───────
    # asymmetry_alpha/crps_weight only feed student_t_nll and dv_lambda sits
    # behind an explicit guard (loss_type != "quantile"): on the quantile branch
    # they are no-ops. They still hold non-zero config values and LOOK like live
    # levers -> tuning them would return "no effect" for implementation, not
    # scientific, reasons. Logging only: numeric path unchanged.
    if mcfg.get("loss_type", "quantile") == "quantile":
        _inert = [(k, tcfg.get(k, 0.0)) for k in
                  ("asymmetry_alpha", "crps_weight", "dv_lambda")
                  if float(tcfg.get(k, 0.0)) != 0.0]
        if _inert:
            log.warning(
                "loss_type=quantile: %s NON hanno effetto su questo ramo "
                "(termini del ramo t_student) - vedi THEORY.md 7.0",
                ", ".join(f"{k}={v}" for k, v in _inert))

    _nw = hwcfg["num_workers"]
    if sys.platform == "win32":
        _nw = 0
    kw = dict(pin_memory=hwcfg["pin_memory"], num_workers=_nw,
              persistent_workers=_nw > 0,
              prefetch_factor=4 if _nw > 0 else None)

    _bs_train = tcfg["batch_size"]
    _bs_eval  = _bs_train * 4
    # sample_weights_tr is ALWAYS the last tensor of the train TensorDataset;
    # run_train() pops it before unpacking the rest. The regime gate (A3, if
    # active) sits RIGHT BEFORE the sample weights and is the last tensor of
    # the eval datasets; with head_type absent the lists are bit-identical.
    _g_tr = [G_tr_t] if use_regime_gate else []
    _g_vl = [G_vl_t] if use_regime_gate else []
    _g_te = [G_te_t] if use_regime_gate else []
    if has_macro:
        _tr_tensors = [X_tr, Xm_tr, y_tr] + _g_tr + ([sample_weights_tr] if _use_sw else [])
        train_dl = DataLoader(TensorDataset(*_tr_tensors), _bs_train, shuffle=True,  **kw)
        val_dl   = DataLoader(TensorDataset(X_vl, Xm_vl, y_vl, *_g_vl), _bs_eval,  shuffle=False, **kw)
        test_dl  = DataLoader(TensorDataset(X_te, Xm_te, y_te, *_g_te), _bs_eval,  shuffle=False, **kw)
    else:
        _tr_tensors = [X_tr, y_tr] + _g_tr + ([sample_weights_tr] if _use_sw else [])
        train_dl = DataLoader(TensorDataset(*_tr_tensors), _bs_train, shuffle=True,  **kw)
        val_dl   = DataLoader(TensorDataset(X_vl, y_vl, *_g_vl), _bs_eval,  shuffle=False, **kw)
        test_dl  = DataLoader(TensorDataset(X_te, y_te, *_g_te), _bs_eval,  shuffle=False, **kw)

    # opt-in: whole dataset resident on the GPU (about 3.3 GB at 1h, T=120).
    if os.environ.get("QUANTSYS_GPU_DATA") == "1" and device.type == "cuda" and not use_distillation:
        _ev = lambda x, xm, y, g: [x, *([xm] if has_macro else []), y, *g]  # noqa: E731
        # Accumulated micro-batches are merged into one: all losses are batch means, so the
        # gradient is the same with half the steps. With fused AdamW below: 17.0 -> 7.7 s
        # per epoch measured on the RTX 2070.
        _bs_train *= tcfg.get("gradient_accumulation_steps", 1)
        tcfg["batch_size"], tcfg["gradient_accumulation_steps"] = _bs_train, 1
        train_dl = DeviceBatches(_tr_tensors, _bs_train, True, device)
        val_dl   = DeviceBatches(_ev(X_vl, Xm_vl if has_macro else None, y_vl, _g_vl), _bs_eval, False, device)
        test_dl  = DeviceBatches(_ev(X_te, Xm_te if has_macro else None, y_te, _g_te), _bs_eval, False, device)
        log.info("QUANTSYS_GPU_DATA=1: dataset resident on the GPU")

    _arch = mcfg.get("architecture", "lstm")
    if _arch == "itransformer":
        model_type = "QuantiTransformer"
    elif _arch == "tft":
        model_type = "QuantTFT"
    elif _arch == "tcnmamba":
        model_type = "QuantTCNMamba"
    elif _arch == "nhits":
        model_type = "QuantNHiTS"
    elif has_macro:
        model_type = "QuantLSTMWithMacro"
    else:
        model_type = "QuantLSTM"
    use_amp    = tcfg["use_amp"] and device.type == "cuda"

    # ── Knowledge Distillation: load teacher and generate soft labels ──────
    # load teacher(s) and precompute soft labels aligned to the train set
    teacher_preds_train = None
    if use_distillation:
        from quantsys.model.distillation import (
            load_teacher, generate_teacher_predictions, transfer_output_heads,
            generate_multi_teacher_predictions, compute_teacher_weights,
        )
        current_arch = mcfg.get("architecture", "lstm")
        if current_arch == teacher_arch and not use_multi_teacher:
            log.warning(f"Distillation disattivata: student ({current_arch}) == teacher ({teacher_arch})")
            use_distillation = False
        else:
            log.info(f"Knowledge Distillation: teacher={teacher_arch} -> student={current_arch}")
            log.info(f"  distill_alpha={distill_alpha} (initial, schedulato a {distill_alpha_final} in {distill_alpha_decay_epochs} epoche)")
            log.info(f"  multi_teacher={use_multi_teacher}, student_epochs={student_epoch_frac:.0%}")

            # non-shuffled dataloader — teacher predictions aligned to samples
            if has_macro:
                _train_dl_ordered = DataLoader(
                    TensorDataset(X_tr, Xm_tr, y_tr), _bs_train, shuffle=False, **kw)
            else:
                _train_dl_ordered = DataLoader(
                    TensorDataset(X_tr, y_tr), _bs_train, shuffle=False, **kw)

            if use_multi_teacher:
                from quantsys.model.ensemble import get_distillation_archs
                all_archs = get_distillation_archs(cfg)
                log.info(f"  Multi-teacher: archs={all_archs} (da config/default.yaml)")
                log.info("  Multi-teacher: generazione soft labels pesate da tutti i modelli...")
                # target-aware scoring — on the vol target (log_rv) dir_acc=0.
                _ttype = cfg.get("features", {}).get("target_type", "ret")
                arch_weights = compute_teacher_weights(all_archs, target_type=_ttype)
                teacher_preds_train = generate_multi_teacher_predictions(
                    all_archs, arch_weights, _train_dl_ordered, device, has_macro,
                    mc_samples=mc_samples)
                teacher_arch = "multi-teacher"
                teacher_model = load_teacher(
                    max(arch_weights, key=arch_weights.get), device)
            else:
                teacher_model = load_teacher(teacher_arch, device)
                log.info("  Generazione soft labels dal teacher...")
                teacher_preds_train = generate_teacher_predictions(
                    teacher_model, _train_dl_ordered, device, has_macro,
                    mc_samples=mc_samples)

            log.info(f"  Soft labels generate: {teacher_preds_train['mu'].shape[0]} campioni")
            del _train_dl_ordered

            # rebuild the train dataloader with soft labels embedded (shuffle-safe);
            # sample_weights_tr (if active) stays ALWAYS the last tensor.
            _t_mu  = teacher_preds_train["mu"]
            _t_ls2 = teacher_preds_train["ls2"]
            _t_lnu = teacher_preds_train["lnu"]
            if has_macro:
                _distill_tensors = [X_tr, Xm_tr, y_tr, _t_mu, _t_ls2, _t_lnu] + \
                                   ([sample_weights_tr] if _use_sw else [])
                train_dl = DataLoader(
                    TensorDataset(*_distill_tensors),
                    _bs_train, shuffle=True, **kw)
            else:
                _distill_tensors = [X_tr, y_tr, _t_mu, _t_ls2, _t_lnu] + \
                                   ([sample_weights_tr] if _use_sw else [])
                train_dl = DataLoader(
                    TensorDataset(*_distill_tensors),
                    _bs_train, shuffle=True, **kw)
            log.info("  Training dataloader ricreato con soft labels integrate (shuffle-safe)")

            # cut student epochs (teacher accelerates convergence)
            original_epochs = tcfg["epochs"]
            tcfg["epochs"] = max(10, int(original_epochs * student_epoch_frac))
            log.info(f"  Epoche ridotte: {original_epochs} -> {tcfg['epochs']} "
                     f"({student_epoch_frac:.0%})")

            # force n_ensemble=1 — distillation uses one model per architecture
            if tcfg.get("n_ensemble", 1) > 1:
                log.info(f"  n_ensemble forzato a 1 (era {tcfg['n_ensemble']}): "
                         f"distillation usa 1 modello per architettura")
                tcfg["n_ensemble"] = 1

            # keep teacher in memory for output-head transfer (avoid reload)
            _teacher_for_transfer = teacher_model

    # compute-cost estimate (printed once before the ensemble loops)
    ram_gb    = X_tr.element_size() * X_tr.nelement() / 1e9
    n_batches = len(train_dl)
    eta_min   = n_batches * 0.05 / 60
    log.info(
        f"Dataset: X_train={tuple(X_tr.shape)} ({ram_gb:.1f} GB)  "
        f"{n_batches} batch/epoca  ETA ~{eta_min:.0f} min/epoca"
    )

    # FAM3 P3 - inert unless model.median_loss = "qlike": training and early stopping use
    # the QLIKE of the median forecast. The scale comes from the state of this run's dataset.
    _median_scale = None
    if mcfg.get("median_loss", "pinball") == "qlike":
        if mcfg.get("loss_type") != "quantile" or cfg["features"].get("target_type") != "log_rv":
            raise ValueError("model.median_loss=qlike needs loss_type=quantile and target_type=log_rv")
        from quantsys.utils import PipelineState
        _ps0 = state_of_dataset(PipelineState.load(str(out_dir / "pipeline_state.pkl")), _canon_state, log)
        _median_scale = float(_ps0.scaler.scale_[_ps0.scale_cols.index("target_ret")])
        log.info(f"median_loss=qlike: target scale {_median_scale:.4f}")

    n_ensemble = tcfg.get("n_ensemble", 1)
    if distill_args.n_ensemble is not None:
        n_ensemble = distill_args.n_ensemble
        tcfg["n_ensemble"] = n_ensemble
        log.info(f"n_ensemble override da CLI: {n_ensemble}")
    models_dir = out_dir

    # Warning-only anti-stale pre-check (2026-06-10 bug): a run with n_ensemble
    # lower than the numbered members already on disk only updates best_model.pt
    # (or a subset of the members), leaving stale checkpoints that
    # EnsembleModel.load will silently prefer over the new best.
    _existing_members = sorted(out_dir.glob("best_model_[0-9]*.pt"))
    if len(_existing_members) >= 2 and n_ensemble < len(_existing_members):
        _updated = ("solo best_model.pt" if n_ensemble == 1
                    else f"solo i primi {n_ensemble} membri numerati")
        log.warning(
            f"ANTI-STALE: in {out_dir} ci sono {len(_existing_members)} membri numerati "
            f"(best_model_*.pt) ma n_ensemble={n_ensemble}: questo run aggiornerà "
            f"{_updated}, lasciando membri stale che EnsembleModel.load preferirà "
            f"al posto del nuovo best. Rimedio: rimuovi/archivia i membri numerati "
            f"o ri-allena con n-ensemble pieno. | ANTI-STALE: {out_dir} holds "
            f"{len(_existing_members)} numbered members but n_ensemble={n_ensemble}: "
            f"this run will leave stale members that EnsembleModel.load will prefer "
            f"over the new best. Remedy: remove/archive the numbered members or "
            f"retrain with the full n-ensemble."
        )

    # final history/model — refer to member 0 (or the single one) for export
    history    = None
    model      = None
    test_mu    = None
    test_y     = None
    test_metrics = None
    sig_a      = None
    nu_a       = None
    elapsed    = 0.0

    for ensemble_idx in range(n_ensemble):
        seed = 42 + ensemble_idx
        torch.manual_seed(seed)
        np.random.seed(seed)
        if torch.cuda.is_available():
            torch.cuda.manual_seed_all(seed)

        log.info(f"Ensemble {ensemble_idx+1}/{n_ensemble} (seed={seed})")

        # ── Create a fresh model ─────────────────────────────────────────────
        # instantiate a fresh model for the current member per the chosen arch
        architecture = mcfg.get("architecture", "lstm")

        if architecture == "itransformer":
            from quantsys.model import QuantiTransformer
            _n_dyn = n_dynamic if n_dynamic is not None else n_feat
            _T     = mcfg.get("window_size", 120)
            _model = QuantiTransformer(
                n_features      = n_feat,
                T               = _T,
                n_dynamic       = _n_dyn,
                n_macro         = n_macro if has_macro else 0,
                d_model         = mcfg.get("tft_d_model", 128),
                n_heads         = mcfg.get("tft_n_heads", 4),
                n_layers        = mcfg.get("tft_n_layers", 3),
                dropout         = mcfg.get("tft_dropout", 0.1),
                # New parameters
                patch_size      = mcfg.get("patch_size", 1),
                drop_path_rate  = mcfg.get("drop_path_rate", 0.0),
                use_multitask   = mcfg.get("use_multitask", False),
                loss_type       = mcfg.get("loss_type", "t_student"),
                n_output_experts= mcfg.get("n_output_experts", 1),
                use_revin        = mcfg.get("use_revin", False),
                revin_target_idx = mcfg.get("revin_target_idx", 0),
                # A3 — default "single" = bit-identical legacy path.
                head_type       = _head_type,
                # A10 — default 0.0 = no attention-matrix materialization,
                # bit-identical path. >0 turns on measurement + penalty.
                attn_entropy_lambda = mcfg.get("attn_entropy_lambda", 0.0),
            ).to(device)
            log.info(f"Architettura: QuantiTransformer  d_model={mcfg.get('tft_d_model', 128)}  layers={mcfg.get('tft_n_layers', 3)}  T={_T}  head_type={_head_type}")
        elif architecture == "tft":
            from quantsys.model import QuantTFT
            # n_dynamic=None → single-stream: both streams receive all features
            _n_dyn    = n_dynamic if n_dynamic is not None else n_feat
            _n_struct = n_feat - _n_dyn  # 0 if single-stream
            _model = QuantTFT(
                n_dynamic    = _n_dyn,
                n_structural = _n_struct,   # 0 = single-stream, handled inside QuantTFT
                n_macro      = n_macro if has_macro else 0,
                d_model      = mcfg.get("tft_d_model", 64),
                n_heads      = mcfg.get("tft_n_heads", 4),
                dropout      = mcfg.get("tft_dropout", 0.1),
            ).to(device)
            log.info(f"Architettura: QuantTFT  d_model={mcfg.get('tft_d_model', 64)}")
        elif architecture == "tcnmamba":
            from quantsys.model import QuantTCNMamba
            _n_dyn = n_dynamic if n_dynamic is not None else n_feat
            _model = QuantTCNMamba(
                n_features         = n_feat,
                d_model            = mcfg.get("d_model", 128),
                tcn_layers         = mcfg.get("tcn_layers", 4),
                tcn_kernel         = mcfg.get("tcn_kernel", 3),
                mamba_layers       = mcfg.get("mamba_layers", 3),
                mamba_d_state      = mcfg.get("mamba_d_state", 16),
                mamba_expand       = mcfg.get("mamba_expand", 2),
                dropout            = mcfg.get("dropout", 0.1),
                drop_path_rate     = mcfg.get("drop_path_rate", 0.0),
                n_dynamic_features = _n_dyn,
                use_multitask      = mcfg.get("use_multitask", False),
                loss_type          = mcfg.get("loss_type", "t_student"),
                n_output_experts   = mcfg.get("n_output_experts", 1),
                use_revin          = mcfg.get("use_revin", False),
                revin_target_idx   = mcfg.get("revin_target_idx", 0),
            ).to(device)
            log.info(
                f"Architettura: QuantTCNMamba  d_model={mcfg.get('d_model', 128)}"
                f"  tcn_layers={mcfg.get('tcn_layers', 4)}  mamba_layers={mcfg.get('mamba_layers', 3)}"
            )
        elif architecture == "nhits":
            from quantsys.model import QuantNHiTS
            _n_dyn = n_dynamic if n_dynamic is not None else n_feat
            _T     = mcfg.get("window_size", 120)
            _model = QuantNHiTS(
                n_features         = n_feat,
                T                  = _T,
                n_dynamic_features = _n_dyn,
                n_macro            = n_macro if has_macro else 0,
                d_model            = mcfg.get("d_model", 128),
                hidden             = mcfg.get("nhits_hidden", 256),
                n_stacks           = mcfg.get("nhits_stacks", 3),
                pool_kernels       = tuple(mcfg.get("nhits_pool_kernels", [8, 4, 1])),
                n_blocks_per_stack = mcfg.get("nhits_blocks_per_stack", 1),
                n_mlp_layers       = mcfg.get("nhits_mlp_layers", 2),
                dropout            = mcfg.get("dropout", 0.1),
                loss_type          = mcfg.get("loss_type", "t_student"),
                use_multitask      = mcfg.get("use_multitask", False),
                n_output_experts   = mcfg.get("n_output_experts", 1),
                use_revin          = mcfg.get("use_revin", False),
                revin_target_idx   = mcfg.get("revin_target_idx", 0),
                # A9 — parallel MaxPool block, inert lever (default false).
                use_max_pool_block = mcfg.get("nhits_max_pool_block", False),
                max_pool_kernel    = mcfg.get("nhits_max_pool_kernel", 8),
            ).to(device)
            log.info(
                f"Architettura: QuantNHiTS  d_model={mcfg.get('d_model', 128)}"
                f"  stacks={mcfg.get('nhits_stacks', 3)}"
                f"  kernels={mcfg.get('nhits_pool_kernels', [8, 4, 1])}"
                f"  max_pool_block={mcfg.get('nhits_max_pool_block', False)}"
            )
        elif has_macro:
            from quantsys.macro.regime import QuantLSTMWithMacro
            _model = QuantLSTMWithMacro(
                n_price_features    = n_feat, n_macro_features=n_macro,
                lstm_hidden         = mcfg["lstm_hidden"], gru_hidden=mcfg["gru_hidden"],
                mlp_hidden          = mcfg["mlp_hidden"], macro_embed_dim=mccfg.get("embed_dim",16),
                n_lstm_layers       = mcfg["lstm_layers"], dropout=mcfg["dropout"],
                n_dynamic_features  = n_dynamic,
            ).to(device)
        else:
            _model = QuantLSTM(
                n_features         = n_feat,
                lstm_hidden        = mcfg["lstm_hidden"],
                gru_hidden         = mcfg["gru_hidden"],
                mlp_hidden         = mcfg["mlp_hidden"],
                n_lstm_layers      = mcfg["lstm_layers"],
                dropout            = mcfg["dropout"],
                n_dynamic_features = n_dynamic,
                # New parameters
                use_multitask      = mcfg.get("use_multitask", False),
                loss_type          = mcfg.get("loss_type", "t_student"),
                n_output_experts   = mcfg.get("n_output_experts", 1),
            ).to(device)

        # set clip bounds on the model — saved in the ckpt, reused at load time
        if hasattr(_model, "clip_lo"):
            set_clip_bounds(_model, _clip_lo, _clip_hi)

        # ── Knowledge Distillation: transfer output-head weights ─────────
        # copy output-head weights from teacher to student (member 0 only)
        _heads_transferred = False
        if use_distillation and ensemble_idx == 0:
            n_xfer = transfer_output_heads(_teacher_for_transfer, _model)
            log.info(f"  Transfer output heads: {n_xfer} parametri copiati dal teacher")
            _heads_transferred = (n_xfer > 0)
            del _teacher_for_transfer
            torch.cuda.empty_cache() if device.type == "cuda" else None

        # ── Optimizer ───────────────────────────────────────────────────────
        # TFT uses macro_proj instead of macro_encoder — check both
        _macro_mod = None
        if has_macro:
            if hasattr(_model, "macro_encoder"):
                _macro_mod = _model.macro_encoder
            elif hasattr(_model, "macro_proj"):
                _macro_mod = _model.macro_proj

        # ── Output heads (for discriminative LR post-transfer) ────────────
        # teacher-calibrated heads → reduced lr during warmup while the body
        # adapts, to avoid wrecking them. Only when transfer actually happened.
        _heads_warmup_epochs = int(tcfg.get("heads_warmup_epochs", 10))
        _heads_lr_factor     = float(tcfg.get("heads_lr_factor", 0.1))
        _heads_params = []
        if _heads_transferred:
            for hn in ("out_mu", "out_logsig2", "out_lognu",
                       "mu_head", "ls2_head", "lnu_head"):
                m = getattr(_model, hn, None)
                if m is not None and isinstance(m, torch.nn.Module):
                    _heads_params.extend(list(m.parameters()))
        _heads_ids = {id(p) for p in _heads_params}

        # optimizer with 1-3 distinct LR groups: body / macro / heads
        _macro_params = list(_macro_mod.parameters()) if _macro_mod is not None else []
        _macro_ids    = {id(p) for p in _macro_params}
        _body_params  = [p for p in _model.parameters()
                          if id(p) not in _macro_ids and id(p) not in _heads_ids]

        _opt_groups = [{"params": _body_params, "lr": tcfg["learning_rate"], "name": "body"}]
        if _macro_params:
            _opt_groups.append({"params": _macro_params,
                                 "lr": tcfg["learning_rate"] / 10, "name": "macro_proj"})
        if _heads_params:
            _opt_groups.append({"params": _heads_params,
                                 "lr": tcfg["learning_rate"] * _heads_lr_factor,
                                 "name": "heads"})
            log.info(f"  LR discriminato heads transferite: lr={tcfg['learning_rate']*_heads_lr_factor:.2e} "
                     f"per i primi {_heads_warmup_epochs} epoche, poi {tcfg['learning_rate']:.2e}")
        _opt = torch.optim.AdamW(_opt_groups, weight_decay=tcfg["weight_decay"],
                                 fused=True if isinstance(train_dl, DeviceBatches) else None)

        grad_accum_steps = tcfg.get("gradient_accumulation_steps", 1)
        _eff_steps = max(1, len(train_dl) // grad_accum_steps)
        _total_s   = tcfg["epochs"] * _eff_steps

        # mutually exclusive schedulers: CosineWarmup (per-batch) OR per-epoch;
        # combining them conflicts on the LR.
        if tcfg.get("lr_scheduler") == "plateau":
            _scheduler   = None
            _epoch_sched = torch.optim.lr_scheduler.ReduceLROnPlateau(
                _opt, mode="min",
                patience=tcfg.get("lr_scheduler_patience", 8),
                factor=tcfg.get("lr_scheduler_factor", 0.5),
                min_lr=1e-6,
            )
        elif tcfg.get("lr_scheduler") == "cosine":
            _scheduler   = None
            _epoch_sched = torch.optim.lr_scheduler.CosineAnnealingWarmRestarts(
                _opt,
                T_0=tcfg.get("lr_scheduler_T0", 10),
                T_mult=tcfg.get("lr_scheduler_T_mult", 2),
            )
        else:
            _scheduler   = CosineWarmup(_opt, min(500, _total_s//10), _total_s)
            _epoch_sched = None
        _amp_sc = torch.amp.GradScaler(device=device.type, enabled=use_amp)

        # SWA — averages weights to converge on flat minima (better generalization)
        _use_swa = tcfg.get("use_swa", False)
        _swa_start_frac = tcfg.get("swa_start_frac", 0.6)
        _swa_start_epoch = max(1, int(tcfg["epochs"] * _swa_start_frac))
        _swa_model = None
        if _use_swa:
            from torch.optim.swa_utils import AveragedModel, SWALR
            _swa_model = AveragedModel(_model)
            _swa_sched = SWALR(_opt, swa_lr=tcfg.get("swa_lr", 1e-5))
            log.info(f"SWA attivo: inizio a epoca {_swa_start_epoch}, swa_lr={tcfg.get('swa_lr', 1e-5)}")

        save_name = f"best_model_{ensemble_idx}.pt" if n_ensemble > 1 else "best_model.pt"
        _ckpt     = str(models_dir / save_name)
        _es       = EarlyStopping(patience=tcfg["patience"], path=_ckpt)
        _history  = {"train_nll": [], "val_nll": [], "val_dir_acc": [], "lr": [], "gap": []}

        # overfit detector on the train-val NLL gap; negative threshold (NLL),
        # N-epoch streak, disabled during warmup epochs (early shift is normal).
        _gap_threshold       = float(tcfg.get("gap_overfit_threshold", -0.5))
        _gap_overfit_streak  = int(tcfg.get("gap_overfit_streak",   3))
        _gap_overfit_warmup  = int(tcfg.get("gap_overfit_warmup_epochs", 10))
        _gap_consec          = 0

        log.info(f"Training  device={device}  AMP={use_amp}  macro={has_macro}  batch={tcfg['batch_size']}×{grad_accum_steps}={tcfg['batch_size']*grad_accum_steps}")
        log.info(f"Overfit guard: gap_threshold={_gap_threshold}, streak={_gap_overfit_streak} epoche, warmup={_gap_overfit_warmup} epoche")
        _t0 = time.time()
        vl_nll, da, sp = 0.0, 0.0, 0.0   # pre-loop init for epochs without val

        for epoch in range(1, tcfg["epochs"] + 1):
            # restore full lr on transferred heads once warmup ends
            if _heads_params and epoch == _heads_warmup_epochs + 1:
                for grp in _opt.param_groups:
                    if grp.get("name") == "heads":
                        grp["lr"] = tcfg["learning_rate"]
                log.info(f"  Heads warmup terminato a epoch {epoch}: lr restored a {tcfg['learning_rate']:.2e}")
            # linear distill_alpha schedule (initial→final); ignored when non-distill
            if use_distillation and distill_alpha_decay_epochs > 0:
                _t = min(1.0, (epoch - 1) / float(distill_alpha_decay_epochs))
                _alpha_now = distill_alpha + (distill_alpha_final - distill_alpha) * _t
            else:
                _alpha_now = distill_alpha
            tr_nll = run_train(
                _model, train_dl, _opt, _amp_sc, _scheduler, device, use_amp, has_macro,
                asym_alpha          = tcfg.get("asymmetry_alpha",       2.0),
                asym_threshold      = tcfg.get("asymmetry_threshold",   0.002),
                crps_weight         = tcfg.get("crps_weight",           0.1),
                grad_accum_steps    = grad_accum_steps,
                multitask_alpha     = mcfg.get("multitask_alpha",       0.7),
                multitask_threshold = mcfg.get("multitask_threshold",   0.0001),
                use_distillation    = use_distillation,
                distill_alpha       = _alpha_now,
                batch_size          = _bs_train,
                dv_lambda           = tcfg.get("dv_lambda",             0.0),
                input_noise_std     = tcfg.get("input_noise_std",       0.01),
                use_sample_weights  = _use_sw,
                mixup_alpha         = tcfg.get("mixup_alpha",            0.0),
                crps_distill_weight = tcfg.get("crps_distill_weight",    0.0),
                use_regime_gate     = use_regime_gate,
                # A10 — entropy-penalty λ (0.0 default = lever off).
                attn_entropy_lambda = mcfg.get("attn_entropy_lambda",     0.0),
                median_scale        = _median_scale,
            )
            # A10 — H_norm trajectory in the history: feeds manipulation check ④
            # (did the penalty actually concentrate the maps?) and shows whether
            # the term saturates. Absent on the production path (λ=0 → None).
            _attn_h = getattr(_opt, "_qs_attn_entropy", None)
            if _attn_h is not None:
                _history.setdefault("attn_entropy", []).append(float(_attn_h))
            vl_nll, _all_mu, _all_y, _val_metrics, _val_sig, _val_nu = run_eval(_model, val_dl, device, has_macro, use_regime_gate=use_regime_gate, median_scale=_median_scale)
            da = _val_metrics["directional_acc"]
            sp = _val_metrics["spearman"]
            do_val = True
            # log per-regime NLL every 5 epochs (cuts log spam)
            if val_regimes is not None and (epoch == 1 or epoch % 5 == 0):
                _per_reg = _per_regime_nll(_all_mu, _val_sig, _val_nu, _all_y, val_regimes)
                if _per_reg:
                    _spread = max(_per_reg.values()) - min(_per_reg.values())
                    _history.setdefault("val_nll_per_regime", []).append(_per_reg)
                    _history.setdefault("val_nll_regime_spread", []).append(_spread)
                    log.info("  ↳ val_nll per regime: " +
                             ", ".join(f"r{r}={v:+.3f}" for r, v in sorted(_per_reg.items())) +
                             f"  spread={_spread:.3f}")
            lr_now = _scheduler.get_last_lr()[0] if _scheduler else _opt.param_groups[0]["lr"]
            if _epoch_sched is not None:
                if isinstance(_epoch_sched, torch.optim.lr_scheduler.ReduceLROnPlateau):
                    _epoch_sched.step(vl_nll)
                else:
                    _epoch_sched.step(epoch)
            current_lr = _opt.param_groups[0]["lr"]
            _gap = tr_nll - vl_nll   # more negative = train ≪ val = overfit
            _history["train_nll"].append(tr_nll); _history["val_nll"].append(vl_nll)
            _history["val_dir_acc"].append(da);   _history["lr"].append(lr_now)
            _history["gap"].append(_gap)
            _history.setdefault("val_spearman", []).append(sp)
            _alpha_log = f"  α={_alpha_now:.3f}" if use_distillation else ""
            _gn_stats = getattr(_opt, "_qs_gradnorm_stats", None)
            _gn_log = f"  ‖∇‖μ={_gn_stats['mean']:.2f}/p95={_gn_stats['p95']:.2f}" if _gn_stats else ""
            _history.setdefault("grad_norm_mean", []).append(_gn_stats["mean"] if _gn_stats else None)
            _history.setdefault("grad_norm_p95",  []).append(_gn_stats["p95"]  if _gn_stats else None)
            log.info(
                f"[ens {ensemble_idx+1}/{n_ensemble}] "
                f"Ep {epoch:3d}  train={tr_nll:+.5f}  val={vl_nll:+.5f}{'*' if do_val else ' '}  "
                f"gap={_gap:+.4f}  DA={da:.3f}  ρ={sp:+.4f}  lr={lr_now:.2e}  clr={current_lr:.2e}"
                f"{_gn_log}{_alpha_log}"
            )
            if _swa_model is not None and epoch >= _swa_start_epoch:
                _swa_model.update_parameters(_model)
                _swa_sched.step()

            # early-stop on negative gap for N consecutive epochs (train memorizing);
            # skipped during warmup epochs to avoid false positives.
            if epoch > _gap_overfit_warmup:
                if _gap < _gap_threshold:
                    _gap_consec += 1
                    if _gap_consec >= _gap_overfit_streak:
                        log.warning(
                            f"Overfit detector triggered a epoch {epoch}: "
                            f"gap={_gap:+.3f} < {_gap_threshold} per {_gap_consec} epoche consecutive — stop"
                        )
                        break
                else:
                    _gap_consec = 0

            if do_val and _es(vl_nll, _model):
                log.info(f"Early stopping a epoch {epoch}"); break

        elapsed += time.time() - _t0
        _es.restore(_model)

        if _swa_model is not None:
            # update_bn recalibrates BatchNorm stats via a full pass; LayerNorm-only
            # models have no BN → skip (a costly, useless loop).
            _has_bn = any(isinstance(m, (nn.BatchNorm1d, nn.BatchNorm2d, nn.BatchNorm3d,
                                          nn.SyncBatchNorm))
                          for m in _model.modules())
            if _has_bn:
                torch.optim.swa_utils.update_bn(train_dl, _swa_model, device=device)
            else:
                log.info("  SWA: nessun BatchNorm rilevato → skip update_bn (LayerNorm only)")
            swa_vl, _, _, _, _, _ = run_eval(_swa_model, val_dl, device, has_macro, use_regime_gate=use_regime_gate, median_scale=_median_scale)
            if swa_vl < _es.best:
                log.info(f"SWA migliore: val={swa_vl:+.5f} vs best={_es.best:+.5f} — uso SWA")
                torch.save(_swa_model.module.state_dict(), _ckpt)
                _model.load_state_dict(_swa_model.module.state_dict())
            else:
                log.info(f"SWA peggiore: val={swa_vl:+.5f} vs best={_es.best:+.5f} — ignoro SWA")

        # copy the ckpt as best_model.pt for backward-compat (member 0 only)
        if n_ensemble > 1 and ensemble_idx == 0:
            _sh.copy(_ckpt, str(models_dir / "best_model.pt"))

        # test-set evaluation for the final report (member 0 or the single one)
        if ensemble_idx == 0:
            n_params = sum(p.numel() for p in _model.parameters() if p.requires_grad)
            log.info(f"Modello: {model_type}  |  Parametri: {n_params:,}")
            best_val_nll = _es.best
            _, test_mu, test_y, test_metrics, sig_a, nu_a = run_eval(_model, test_dl, device, has_macro, full_metrics=True, use_regime_gate=use_regime_gate)
            history = _history
            model   = _model

        log.info(f"Ensemble {ensemble_idx+1}/{n_ensemble} completato → {_ckpt}")

    from scipy.stats import t as t_dist
    # per-sample z90 with its own nu (not the mean): t(3)→2.35 vs t(10)→1.81
    z90_per_sample = t_dist.ppf(0.95, df=np.clip(nu_a, 2.01, None))
    cov90 = np.mean(
        (test_y >= test_mu - z90_per_sample * sig_a) &
        (test_y <= test_mu + z90_per_sample * sig_a)
    )

    da_t  = test_metrics["directional_acc"]
    sp_t  = test_metrics["spearman"]
    whr_t = test_metrics["weighted_hit_rate"]
    icir_t= test_metrics["icir"]

    # VALIDATION metrics at the best-val epoch (argmin val_nll) — persisted to
    # config.json for target-aware teacher scoring (compute_teacher_weights).
    _vnll = history.get("val_nll", [])
    _vsp  = history.get("val_spearman", [])
    _vda  = history.get("val_dir_acc", [])
    if _vnll:
        _best_ep = min(range(len(_vnll)), key=lambda i: _vnll[i])
        _best_val_spearman = float(_vsp[_best_ep]) if _best_ep < len(_vsp) else None
        _best_val_da       = float(_vda[_best_ep]) if _best_ep < len(_vda) else None
    else:
        _best_val_spearman = _best_val_da = None

    cfg_out = {
        **mcfg,
        "n_features":          int(n_feat),
        "n_dynamic_features":  n_dynamic,
        "n_macro":             int(n_macro),
        "has_macro":           has_macro,
        "macro_embed_dim":     mccfg.get("embed_dim", 16),
        "model_type":          model_type,
        "device":              str(device),
        "n_params":            n_params,
        "n_attention_heads":   mcfg.get("n_attention_heads", 4),
        "use_attention":       mcfg.get("use_attention", True),
        "tft_d_model":         mcfg.get("tft_d_model", 64),
        "tft_n_heads":         mcfg.get("tft_n_heads", 4),
        "tft_n_layers":        mcfg.get("tft_n_layers", 3),
        "tft_dropout":         mcfg.get("tft_dropout", 0.1),
        "window_size":         mcfg.get("window_size", 120),
        "loss_type":           mcfg.get("loss_type", "t_student"),
        "use_multitask":       mcfg.get("use_multitask", False),
        "n_output_experts":    mcfg.get("n_output_experts", 1),
        "patch_size":          mcfg.get("patch_size", 1),
        "drop_path_rate":      mcfg.get("drop_path_rate", 0.0),
        # A10 — record of the λ the model was trained with (0.0 = no penalty).
        # Makes the checkpoint self-describing: the judge evaluates both arms
        # with Flash attention regardless.
        "attn_entropy_lambda": mcfg.get("attn_entropy_lambda", 0.0),
        # TCNMamba parameters
        "d_model":             mcfg.get("d_model", 128),
        "tcn_layers":          mcfg.get("tcn_layers", 4),
        "tcn_kernel":          mcfg.get("tcn_kernel", 3),
        "mamba_layers":        mcfg.get("mamba_layers", 3),
        "mamba_d_state":       mcfg.get("mamba_d_state", 16),
        "mamba_expand":        mcfg.get("mamba_expand", 2),
        # validation metrics at the best-val epoch — read by
        # compute_teacher_weights to weight the multi-teacher blend (without
        # these keys the blend fell back to uniform). best_da is the
        # sign-vs-median: irrelevant on the vol target (weight 0 in scoring).
        "best_val_loss":       (float(min(history["val_nll"])) if history.get("val_nll") else None),
        "best_spearman":       _best_val_spearman,
        "best_da":             _best_val_da,
        # Distillation info
        "distilled":           use_distillation,
        "teacher_arch":        teacher_arch if use_distillation else None,
        "distill_alpha":             distill_alpha if use_distillation else None,
        "distill_alpha_final":       distill_alpha_final if use_distillation else None,
        "distill_alpha_decay_epochs": distill_alpha_decay_epochs if use_distillation else None,
    }
    with open(out_dir/"config.json","w",  encoding="utf-8") as f: json.dump(cfg_out, f, indent=2)
    with open(out_dir/"history.json","w", encoding="utf-8") as f: json.dump(history, f, indent=2)
    np.savez_compressed(out_dir/"test_predictions.npz", mu=test_mu, sigma=sig_a, nu=nu_a, y_true=test_y)

    # ── Reliability diagram (calibration plot) ─────────────────────────────
    # measures sigma calibration: per CI level counts the y inside; diagonal=
    # perfect, above=under-confident, below=over-confident.
    try:
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        from scipy.stats import t as _t_dist
        _nu_clip = np.clip(nu_a, 2.01, None)
        _levels = np.array([0.50, 0.60, 0.70, 0.80, 0.90, 0.95, 0.99])
        _empirical = []
        for lev in _levels:
            _z = _t_dist.ppf(0.5 + lev / 2, df=_nu_clip)
            _within = (test_y >= test_mu - _z * sig_a) & (test_y <= test_mu + _z * sig_a)
            _empirical.append(float(_within.mean()))
        _empirical = np.array(_empirical)
        _ece = float(np.mean(np.abs(_empirical - _levels)))
        fig, ax = plt.subplots(figsize=(6, 6))
        ax.plot([0, 1], [0, 1], "k--", linewidth=1, label="perfetta calibrazione")
        ax.plot(_levels, _empirical, "o-", linewidth=2, markersize=8, label=f"{model_type}")
        ax.set_xlabel("Confidenza nominale (livello CI)")
        ax.set_ylabel("Copertura empirica (frazione y entro CI)")
        ax.set_title(f"Reliability diagram — {model_type}  (ECE={_ece:.3f})")
        ax.legend(loc="lower right"); ax.grid(alpha=0.3)
        ax.set_xlim(0, 1); ax.set_ylim(0, 1); ax.set_aspect("equal")
        fig.tight_layout()
        fig.savefig(out_dir / "reliability_diagram.png", dpi=100)
        plt.close(fig)
        with open(out_dir / "calibration.json", "w", encoding="utf-8") as _cf:
            json.dump({
                "levels": _levels.tolist(),
                "empirical_coverage": _empirical.tolist(),
                "ece": _ece,
            }, _cf, indent=2)
        log.info(f"Reliability diagram salvato: ECE={_ece:.3f} → {out_dir/'reliability_diagram.png'}")
    except Exception as _e_cal:
        log.warning(f"Reliability diagram fallito: {_e_cal}")

    # update PipelineState with the trained model's config (Fix 6)
    _ps_path = out_dir / "pipeline_state.pkl"
    # fallback — look for pipeline_state.pkl in other archs (scalers are shared)
    if not _ps_path.exists() and os.environ.get("QUANTSYS_MODELS_ROOT"):
        # A sandbox has its own dataset: borrowing the production scaler would pass the
        # interval check below and silently corrupt every denormalized forecast.
        raise RuntimeError(f"{_ps_path} missing: a sandbox run needs the pipeline_state of "
                           f"its own dataset, the production one is not a substitute")
    if not _ps_path.exists():
        _legacy_ps = Path("models/pipeline_state.pkl")
        _root_ps = _legacy_ps if _legacy_ps.exists() else None
        if _root_ps is None:
            _cur_arch = os.environ.get("QUANTSYS_ARCH", "lstm")
            for _alt in ("lstm", "itransformer", "tcnmamba", "tft", "nhits"):
                if _alt == _cur_arch:
                    continue
                _alt_ps = Path("models") / _alt / "pipeline_state.pkl"
                if _alt_ps.exists():
                    _root_ps = _alt_ps
                    break
        if _root_ps:
            shutil.copy(_root_ps, _ps_path)
            log.info(f"PipelineState copiato da {_root_ps} → {_ps_path}")
        else:
            log.warning(
                "pipeline_state.pkl mancante in tutte le arch. "
                "Esegui 01_download_data.py per generarlo."
            )
    try:
        from quantsys.utils import PipelineState
        state = PipelineState.load(str(_ps_path))
    except Exception as e:
        log.warning(f"PipelineState load fallito (non critico): {e}")
        state = None
    if state is not None:
        state = state_of_dataset(state, _canon_state, log)
        # anti-stale guard — if the arch-local pkl interval mismatches the current
        # config, the pkl belongs to a previous dataset (e.g. 1m under the 1h pivot):
        # try 01_download_data's canonical copy, else fail fast. Saving it stale would
        # propagate wrong target_scale/scalers into denormalization.
        from quantsys.utils import interval_minutes_from_cfg
        _cfg_im = interval_minutes_from_cfg(cfg)
        if state.interval_minutes != _cfg_im:
            _stale_im = state.interval_minutes
            _canon = Path("models/pipeline_state.pkl")
            _fixed = False
            if _canon.exists():
                _cs = PipelineState.load(str(_canon))
                if _cs.interval_minutes == _cfg_im:
                    state = _cs
                    _fixed = True
                    log.warning(
                        f"PipelineState arch-locale stale ({_stale_im}min): "
                        f"sostituito con la copia canonica {_canon} ({_cfg_im}min)."
                    )
            if not _fixed:
                raise RuntimeError(
                    f"PipelineState stale: {_ps_path} è a {_stale_im}min ma la config "
                    f"è a {_cfg_im}min, e nessuna copia canonica valida in models/pipeline_state.pkl. "
                    f"Rilancia scripts/01_download_data.py per rigenerarlo."
                )
        state.set_model_config(cfg_out)
        # M1 — record the fingerprint of the MACRO VINTAGE of the npz just used.
        # This is the only moment when the model↔macro pairing is known by
        # construction: afterwards `01b` may rewrite `X_macro_*` without touching
        # the weights or the price scaler, and nothing would flag it. Source is
        # "measured" since it is computed on the array actually read, not inferred
        # from a date.
        try:
            from quantsys.utils import macro_fingerprint
            _mfp = macro_fingerprint(data)
            state.macro_vintage_fp = _mfp
            state.macro_vintage_fp_source = "measured" if _mfp is not None else None
            if _mfp is not None:
                log.info(f"impronta vintage macro registrata: "
                         f"n_macro={_mfp.get('n_macro_features')} "
                         f"train_md5={_mfp['splits']['X_macro_train']['md5'][:12]}")
        except Exception as _e:
            # non-blocking — a missing fingerprint degrades to "not verifiable",
            # never to "verified". Breaking training over an md5 would be disproportionate.
            log.warning(f"impronta vintage macro non calcolata (non critico): {_e}")
        state.save(str(_ps_path))

    # copy best_model + PipelineState into the exp dir (no scalers = unusable ckpt)
    best_model_src = out_dir / "best_model.pt"
    if best_model_src.exists():
        try:
            _sh.copy(best_model_src, exp_dir / "best_model.pt")
        except Exception as _e:
            log.warning(f"Impossibile copiare best_model.pt: {_e}")
    pipeline_state_src = out_dir / "pipeline_state.pkl"
    if pipeline_state_src.exists():
        try:
            _sh.copy(pipeline_state_src, exp_dir / "pipeline_state.pkl")
        except Exception as _e:
            log.warning(f"Impossibile copiare pipeline_state.pkl: {_e}")

    # persist the final metrics into the experiment dir
    _train_losses = history.get("train_nll", [])
    _val_losses   = history.get("val_nll", [])
    _val_da       = history.get("val_dir_acc", [])
    exp_results = {
        "train_loss_final":          float(_train_losses[-1]) if _train_losses else None,
        "val_loss_final":            float(_val_losses[-1])   if _val_losses   else None,
        "best_val_loss":             float(min(_val_losses))  if _val_losses   else None,
        "n_epochs_trained":          len(_train_losses),
        "directional_accuracy_val":  float(_val_da[-1])       if _val_da       else None,
    }
    with open(exp_dir / "results.json", "w", encoding="utf-8") as _f:
        _json.dump(exp_results, _f, indent=2, default=str)

    log.info(f"Experiment salvato → {exp_dir}/")
    log.info("  Per confrontare esperimenti: ls models/experiments/")

    print(f"""
{'═'*58}
  02 · TRAINING · COMPLETATO  ({elapsed/60:.1f} min)
{'═'*58}
  Modello           : {model_type}
  Macro embedding   : {'✓ ATTIVO' if has_macro else '✗ assente'}
  Distillation      : {'✓ multi-teacher alpha=' + str(distill_alpha) if use_distillation and use_multi_teacher else '✓ teacher=' + teacher_arch + ' alpha=' + str(distill_alpha) if use_distillation else '✗ standard'}
  DV Joint Loss     : {'✓ lambda=' + str(tcfg.get('dv_lambda', 0.0)) if tcfg.get('dv_lambda', 0.0) > 0 else '✗ disabilitata'}

  ── Metriche predittive (test set) ──────────────────
  Directional Acc   : {da_t:.3f}  ({da_t*100:.1f}%)
  Spearman ρ        : {sp_t:+.4f}  (p={test_metrics['spearman_pvalue']:.3f})
  Weighted Hit Rate : {whr_t:.3f}  (pesato per |Δ prezzo|)
  IC medio          : {test_metrics['ic_mean']:+.4f}  (Spearman su 5 sub-periodi)
  ICIR              : {icir_t:+.4f}  (mean/std sub-periodi; >1.0 = stabile)

  ── Calibrazione distribuzione ──────────────────────
  90%% CI coverage   : {cov90:.3f}  (target 0.90)
  σ medio           : {sig_a.mean():.5f}
  ν medio           : {nu_a.mean():.2f}
  Best val NLL      : {best_val_nll:+.5f}
  Parametri         : {n_params:,}

  {'✓ Calibrazione OK'   if abs(cov90-0.90)<0.05 else '⚠ Controlla calibrazione'}
  {'✓ Segnale predittivo' if sp_t > 0.03         else '△ Spearman basso — valuta più dati'}
  {'✓ ICIR consistente'   if icir_t > 1.0        else '△ Segnale inconsistente tra sub-periodi'}

  Ensemble          : {n_ensemble} modelli
  Checkpoint → {str(models_dir / 'best_model.pt')}
  → Prossimo: python scripts/03_backtest.py
""")


if __name__ == "__main__":
    main()
