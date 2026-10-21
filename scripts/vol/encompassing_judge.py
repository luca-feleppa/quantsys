# ENC1 — ENCOMPASSING JUDGE (pre-registered in STATUS.md 2026-10-21, commit 64ce834).
# Question: does the NN's 30h log-RV forecast carry information beyond implied vol?
#   y = c + b_IV·x_IV + b_NN·x_NN + e
#   y    = log RV_fwd(h)             (same target definition as dev_vols_qlike.py)
#   x_IV = log((DVOL/100)²·h/8760)   (DVOL hourly candle with open == t: it closes
#                                     exactly at the decision instant, same
#                                     information set as the NN input window)
#   x_NN = log RV̂ from models/canonical_1h_vols (full z→raw inversion)
# Inference: OLS with Newey-West HAC errors, lag 30 (overlapping 30h targets).
# Family: 2 tests (① b_NN > 0 on val, ③ test-stage DM), Holm with m = 2.
# Holm, made operational BEFORE any number was computed: ③ is only computed if ①
# passes, so ① must clear the first Holm step on its own (p ≤ 0.025) and ③ is then
# compared against the second step (p ≤ 0.05).
# Stages: val first (QUANTSYS_VOLS_SPLIT=val); test is ONE-SHOT, only after a val
# PASS, with coefficients estimated on val and frozen.
# Read-only: no production path is written; reports go to results/vols/.
import argparse
import json
import logging
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from quantsys.utils import (setup_logging, load_config, interval_minutes_from_cfg,  # noqa: E402
                            models_root, dataset_npz_path)
from quantsys.model.vol_metrics import (qlike, qlike_series, diebold_mariano,  # noqa: E402
                                        build_har_cj_frame, HAR_C_COLS, EPS)

setup_logging()
log = logging.getLogger("quantsys.script.encompassing_judge")

ARCH = "canonical_1h_vols"      # pre-registered model (only scaler match vs current npz)
HAC_LAG = 30                    # pre-registered Newey-West lag
HOLM_STEP1 = 0.025              # ① threshold (first Holm step, m = 2)
HOLM_STEP2 = 0.05               # ③ threshold (second Holm step)
CONTROL_T_MIN = 3.0             # positive control: HAC t of b_IV
MIN_COVERAGE = 0.95             # minimum fraction of split rows with finite y, x_IV, x_NN
MATERIALITY = 0.95              # test stage: QLIKE_comb ≤ 0.95·QLIKE_IV
HOURS_PER_YEAR = 8760.0
OUT_DIR = Path("results/vols")


def report_path(split: str) -> Path:
    return OUT_DIR / f"encompassing_{split}.json"


# OLS with Newey-West HAC covariance; returns params, HAC t-stats and one-sided
# p-values for H1: coef > 0 (normal reference, as statsmodels' HAC default).
def ols_hac(y: np.ndarray, X: np.ndarray, names: list[str]) -> dict:
    import statsmodels.api as sm                                       # noqa: PLC0415
    from scipy import stats                                            # noqa: PLC0415
    fit = sm.OLS(y, X).fit(cov_type="HAC", cov_kwds={"maxlags": HAC_LAG})
    out = {}
    for i, n in enumerate(names):
        t = float(fit.tvalues[i])
        out[n] = {"coef": float(fit.params[i]), "se_hac": float(fit.bse[i]), "t_hac": t,
                  "p_one_sided_gt0": float(stats.norm.sf(t))}
    out["_resid_var"] = float(np.var(fit.resid, ddof=X.shape[1]))
    out["_r2"] = float(fit.rsquared)
    out["_n"] = int(len(y))
    return out


def build_eval_frame(split: str, cfg: dict) -> tuple[pd.DataFrame, dict]:
    h = int(cfg["features"].get("forecast_horizon", 30))
    bars_day = 1440 // interval_minutes_from_cfg(cfg)

    # Ground truth: identical construction to dev_vols_qlike.py.
    raw = pd.read_parquet("data/raw_candles.parquet").sort_values("open_time").reset_index(drop=True)
    lr2 = np.log(raw["close"] / raw["close"].shift(1)) ** 2
    rv_fwd = lr2.rolling(h).sum().shift(-h)
    gt = pd.Series(np.log(rv_fwd + EPS).values,
                   index=pd.to_datetime(raw["open_time"]).dt.tz_localize(None), name="y")

    d = np.load(str(dataset_npz_path()), allow_pickle=True)
    t_eval = pd.to_datetime(d[f"t_{split}"]).tz_localize(None)
    t_train = pd.to_datetime(d["t_train"]).tz_localize(None)

    # NN forecast — same load / guard / batching / inversion as dev_vols_qlike.py.
    from quantsys.model.ensemble import EnsembleModel                  # noqa: PLC0415
    from quantsys.utils import PipelineState, assert_model_dataset_scaler  # noqa: PLC0415
    model_dir = models_root() / ARCH
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = EnsembleModel.load(str(model_dir), device)
    ps = PipelineState.load(str(model_dir / "pipeline_state.pkl"))
    idx = ps.scale_cols.index("target_ret")
    c, s = float(ps.scaler.center_[idx]), float(ps.scaler.scale_[idx])
    assert c < -3, "center ≈ 0 → PipelineState is not from the log-RV dataset"
    prov = assert_model_dataset_scaler(ps, model_dir=model_dir, arch=ARCH,
                                       npz=dataset_npz_path(), allow_mismatch=False,
                                       npz_arrays=d, allow_macro_mismatch=False, logger=log)
    X = torch.tensor(d[f"X_{split}"], dtype=torch.float32)
    Xm = torch.tensor(d[f"X_macro_{split}"], dtype=torch.float32) if f"X_macro_{split}" in d.files else None
    mus = []
    with torch.no_grad():
        for i in range(0, len(X), 256):
            xb = X[i:i + 256].to(device)
            xmb = Xm[i:i + 256].to(device) if Xm is not None else None
            mu, _, _ = model(xb, xmb)
            mus.append(mu.detach().cpu().numpy().ravel())
    x_nn = pd.Series(np.concatenate(mus) * s + c, index=t_eval, name="x_nn")

    # Implied vol: DVOL candle whose OPEN equals t (exact match, no forward fill,
    # so no later candle can ever be used).
    dv = pd.read_parquet("data/iv/dvol.parquet")
    dv = pd.Series(dv["dvol"].values,
                   index=pd.to_datetime(dv["timestamp"]).dt.tz_localize(None)).sort_index()
    dv = dv[~dv.index.duplicated(keep="last")]
    x_iv = np.log((dv.reindex(t_eval) / 100.0) ** 2 * h / HOURS_PER_YEAR)
    x_iv.name = "x_iv"

    # HAR-C (fit on train only) — for the declared non-decisional reading (a).
    har = build_har_cj_frame(raw, h, bars_day)
    har.index = pd.to_datetime(har.index).tz_localize(None)
    tr = har.loc[har.index.intersection(t_train)]
    beta_c, *_ = np.linalg.lstsq(np.column_stack([np.ones(len(tr)), tr[HAR_C_COLS].values]),
                                 tr["y"].values, rcond=None)
    ev = har.reindex(t_eval)
    x_harc = pd.Series(np.column_stack([np.ones(len(ev)), ev[HAR_C_COLS].values]) @ beta_c,
                       index=t_eval, name="x_harc")

    df = pd.concat([gt.reindex(t_eval), x_iv, x_nn, x_harc], axis=1)
    df["dvol"] = dv.reindex(t_eval).values
    meta = {"h": h, "n_split": int(len(t_eval)), "scaler_provenance": prov,
            "har_c_beta": [float(b) for b in beta_c],
            "t_first": str(t_eval[0]), "t_last": str(t_eval[-1])}
    return df, meta


def run_val(df: pd.DataFrame, meta: dict) -> dict:
    ok = df[["y", "x_iv", "x_nn"]].notna().all(axis=1) & np.isfinite(df[["y", "x_iv", "x_nn"]]).all(axis=1)
    e = df[ok]
    coverage = len(e) / meta["n_split"]
    log.info(f"coverage {len(e)}/{meta['n_split']} = {coverage:.4f} (min {MIN_COVERAGE})")

    X = np.column_stack([np.ones(len(e)), e["x_iv"], e["x_nn"]])
    main = ols_hac(e["y"].values, X, ["const", "b_iv", "b_nn"])

    # Conditions (pre-registered).
    c_n = coverage >= MIN_COVERAGE
    c_ctrl = main["b_iv"]["coef"] > 0 and main["b_iv"]["t_hac"] >= CONTROL_T_MIN
    c_nn = main["b_nn"]["coef"] > 0 and main["b_nn"]["p_one_sided_gt0"] <= HOLM_STEP1
    if not c_n or not c_ctrl:
        verdict = "NO_CONCLUSION"
    else:
        verdict = "PASS" if c_nn else "FAIL"

    # IV-only regression on the same rows: frozen for the test stage.
    iv_only = ols_hac(e["y"].values, X[:, :2], ["const", "b_iv"])

    # Declared non-decisional readings.
    ra = None
    okc = e["x_harc"].notna()
    if okc.sum() > 0:
        ec = e[okc]
        ra = ols_hac(ec["y"].values,
                     np.column_stack([np.ones(len(ec)), ec["x_iv"], ec["x_nn"], ec["x_harc"]]),
                     ["const", "b_iv", "b_nn", "b_harc"])
    rb = {}
    terc = pd.qcut(e["dvol"], 3, labels=["low", "mid", "high"])
    for lab in ["low", "mid", "high"]:
        g = e[terc == lab]
        rb[lab] = ols_hac(g["y"].values,
                          np.column_stack([np.ones(len(g)), g["x_iv"], g["x_nn"]]),
                          ["const", "b_iv", "b_nn"])
        rb[lab]["dvol_range"] = [float(g["dvol"].min()), float(g["dvol"].max())]

    return {"stage": "val", "verdict": verdict,
            "conditions": {"1_b_nn_gt0_holm_step1": bool(c_nn),
                           "2_positive_control_b_iv_t_ge_3": bool(c_ctrl),
                           "n_coverage_ge_95pct": bool(c_n)},
            "coverage": coverage, "n_eff_approx": len(e) / meta["h"],
            "encompassing": main, "iv_only_frozen": iv_only,
            "reading_a_with_har_c": ra, "reading_b_by_dvol_tercile": rb,
            "meta": meta}


def run_test(df: pd.DataFrame, meta: dict, val: dict) -> dict:
    ok = df[["y", "x_iv", "x_nn"]].notna().all(axis=1) & np.isfinite(df[["y", "x_iv", "x_nn"]]).all(axis=1)
    e = df[ok]
    coverage = len(e) / meta["n_split"]
    enc, ivo = val["encompassing"], val["iv_only_frozen"]
    # Frozen val coefficients; level forecast exp(ŷ + s²/2) with val residual variance.
    yhat_c = enc["const"]["coef"] + enc["b_iv"]["coef"] * e["x_iv"] + enc["b_nn"]["coef"] * e["x_nn"]
    yhat_i = ivo["const"]["coef"] + ivo["b_iv"]["coef"] * e["x_iv"]
    rv_c = np.exp(yhat_c + enc["_resid_var"] / 2)
    rv_i = np.exp(yhat_i + ivo["_resid_var"] / 2)
    rv_true = np.exp(e["y"].values)
    q_c, q_i = qlike(rv_true, rv_c.values), qlike(rv_true, rv_i.values)
    dm = diebold_mariano(qlike_series(rv_true, rv_c.values), qlike_series(rv_true, rv_i.values),
                         h=meta["h"], lag=HAC_LAG)
    from scipy import stats                                            # noqa: PLC0415
    p1 = float(stats.t.cdf(dm["dm_hln"], df=dm["n"] - 1))              # H1: comb loses less
    c_n = coverage >= MIN_COVERAGE
    c3 = (q_c <= MATERIALITY * q_i) and (p1 <= HOLM_STEP2)
    verdict = "NO_CONCLUSION" if not c_n else ("PASS" if c3 else "FAIL")
    return {"stage": "test", "verdict": verdict, "coverage": coverage,
            "qlike_comb": q_c, "qlike_iv_only": q_i, "ratio": q_c / q_i,
            "dm": dm, "dm_p_one_sided": p1,
            "conditions": {"3_materiality_and_dm": bool(c3), "n_coverage_ge_95pct": bool(c_n)},
            "meta": meta}


def main():
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    argparse.ArgumentParser(description="ENC1 encompassing judge (NN vs DVOL), val-first").parse_args()
    split = os.environ.get("QUANTSYS_VOLS_SPLIT", "val")
    assert split in ("val", "test")
    cfg = load_config("config/default.yaml")
    assert cfg["features"].get("target_type") == "log_rv", "target_type must be log_rv"

    # One-shot discipline: the test stage needs a val PASS and runs only once.
    if split == "test":
        vp = report_path("val")
        if not vp.exists():
            raise SystemExit("ENC1: no val report — run val first")
        val = json.loads(vp.read_text(encoding="utf-8"))
        if val["verdict"] != "PASS":
            raise SystemExit(f"ENC1: val verdict is {val['verdict']} — test stage not authorized")
        if report_path("test").exists():
            raise SystemExit("ENC1: test report already exists — the test split is one-shot")

    df, meta = build_eval_frame(split, cfg)
    res = run_val(df, meta) if split == "val" else run_test(df, meta, val)

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    report_path(split).write_text(json.dumps(res, indent=2, default=str), encoding="utf-8")

    print(f"\n══════ ENC1 [{split}] ══════")
    if split == "val":
        m = res["encompassing"]
        print(f"  coverage {res['coverage']:.4f} · n_eff≈{res['n_eff_approx']:.0f}")
        for k in ("const", "b_iv", "b_nn"):
            print(f"  {k:6s} coef {m[k]['coef']:+.4f}  t_HAC {m[k]['t_hac']:+.3f}  "
                  f"p(>0) {m[k]['p_one_sided_gt0']:.4f}")
        print(f"  R² {m['_r2']:.4f}")
        if res["reading_a_with_har_c"]:
            ra = res["reading_a_with_har_c"]
            print(f"  [reading a, +HAR-C] b_nn {ra['b_nn']['coef']:+.4f} (t {ra['b_nn']['t_hac']:+.3f})"
                  f"  b_harc {ra['b_harc']['coef']:+.4f} (t {ra['b_harc']['t_hac']:+.3f})")
        for lab, r in res["reading_b_by_dvol_tercile"].items():
            print(f"  [reading b, DVOL {lab} {r['dvol_range'][0]:.1f}-{r['dvol_range'][1]:.1f}] "
                  f"b_iv {r['b_iv']['coef']:+.3f}  b_nn {r['b_nn']['coef']:+.3f} (t {r['b_nn']['t_hac']:+.2f})")
    else:
        print(f"  QLIKE comb {res['qlike_comb']:.5f} · IV-only {res['qlike_iv_only']:.5f} · "
              f"ratio {res['ratio']:.4f} · DM p(1-sided) {res['dm_p_one_sided']:.4f}")
    print(f"  conditions: {res['conditions']}")
    print(f"  VERDICT [{split}]: {res['verdict']}   → {report_path(split)}")


if __name__ == "__main__":
    main()
