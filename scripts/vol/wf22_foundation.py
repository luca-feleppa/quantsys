# WF22: walk-forward 2022-2024 of two pretrained models that saw only synthetic data in training, so that their
# weights cannot contain these years. Nothing is tuned: columns, context and corrections are fixed below, ex ante.
#   tabicl   in-context regression on the tree target (y - wls_lag), context rebuilt every quarter
#   chronos  zero-shot forecast of the sum of the next 30 squared returns from the hourly squared returns
#   fetch | tabicl | chronos      with --coin btc | eth
# Needs its own environment (torch >= 2.7 with CUDA, tabicl 2.2.1, chronos-forecasting 3.0.0), not the project's.
# Writes forecasts, coverage and runtimes. No loss is computed here.
import argparse
import importlib.util
import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

_s = importlib.util.spec_from_file_location("wf22_judge", Path(__file__).with_name("wf22_judge.py"))
J = importlib.util.module_from_spec(_s)
_s.loader.exec_module(J)

STORE = J.HOME / "pretrained"
WEIGHTS = {"tabicl": ("jingang/TabICL", "4dcd344ece2c00be9e831fdd35bed57b5ad83e19", "tabicl-regressor-v2-20260212.ckpt"),
           "chronos": ("amazon/chronos-3-synth-base", "4fd8fc67ace6a2c77567042f42dfc9d295c9d23a", None)}

# 57 of the 249 tree inputs, chosen by name. The pretraining prior stops at 100 columns; most of the 249 are 24h and
# 120h means of the same bar statistics, lags of them, or variances already present as lrv_*.
# spread_proxy is left out: it is range / volume in raw units, whose level is not stationary (it moves with the volume regime).
COLUMNS = (
    *(f"lrv_{k}" for k in (1, 3, 6, 12, 24, 48, 120, 240, 720)), "xc_h", "xc_w", "xc_m",            # variance persistence, with and without jumps
    "hour_sin", "hour_cos", "dow_sin", "dow_cos",                                                   # which hours the 30 bars cover
    "log_ret", "vol_mean_5", "vol_mean_20", "vol_mean_60", "log_ret_m120", "momentum_30d",          # leverage effect: signed past returns
    "dist_ath_30d", "dist_atl_30d", "price_vs_ma200m", "vwap_60_dev",                               # drawdown and stretch of the price
    "body_ratio", "body_ratio_m24",                                                                 # range the closes do not show
    "ret_skew_20", "ret_kurt_20", "ret_kurt_20_m120",                                               # recent jumps
    "log_ret_vol", "log_ret_vol_m24", "vol_zscore_20", "vol_zscore_60", "vol_zscore_20_m24",        # volume: arrival of information
    "vol_zscore_60_m24", "vol_zscore_60_m120", "lag_vol_1", "lag_vol_2",
    "taker_buy_ratio", "taker_buy_ratio_m24", "taker_buy_ratio_m120", "cvd_pct_20", "cvd_pct_60",   # one-sided flow
    "obv_roc_60_n", "cvd_divergence", "cvd_x_vol",
    "funding_rate", "funding_rate_1d", "funding_rate_dev", "momentum_x_funding",                    # leverage of the crowd
    "vp_concentration", "vp_concentration_short", "vp_poc_dist", "vp_vah_dist", "vp_val_dist")      # where volume traded
# Neighbouring targets share 29 bars of 30, so one row in five loses little. Five is prime to 168: every phase meets
# every hour of the week. The five phases together use all the rows, each phase as one context.
STEP, VIEWS = 5, 2                                                      # views: raw and power-transformed inputs
CONTEXT_H = 2048                                                        # 12 weekly cycles, about 3 times the longest HAR term
CORRECTION_M = 12                                                       # months of realized labels behind the level correction


# ---- pure parts, with the model passed in ----------------------------------------------------------------

# Training rows of one phase, by absolute hour: adding or removing later data never moves them.
def context_rows(d: pd.DataFrame, origin: pd.Timestamp, phase: int) -> pd.DatetimeIndex:
    t = J.train_rows(d, origin)
    return t[(t - pd.Timestamp("2019-01-01")) // pd.Timedelta(hours=1) % STEP == phase]


# log E[exp(target)]: mean over equally spaced quantiles and over phases, then the known HAR-C level.
def tabicl_quarter(d: pd.DataFrame, origin: pd.Timestamp, quantiles) -> pd.Series:
    b, e = J.eval_rows(d, origin), []
    for phase in range(STEP):
        a = context_rows(d, origin, phase)
        q = quantiles(d.loc[a, list(COLUMNS)].values, (d.loc[a, "y"] - d.loc[a, "wls_lag"]).values, d.loc[b, list(COLUMNS)].values, phase)
        e.append(np.exp(q.astype(float)).mean(axis=1))
    return pd.Series(np.log(np.mean(e, axis=0)) + d.loc[b, "wls_lag"].values, index=b)


# Hourly squared returns in percent, on a complete clock: a missing bar stays missing.
def squared_returns(raw: pd.DataFrame) -> pd.Series:
    at = pd.DatetimeIndex(pd.to_datetime(raw["open_time"], utc=True)).tz_localize(None)
    r2 = pd.Series((100 * np.log(raw["close"].astype(float) / raw["close"].astype(float).shift(1)).values) ** 2, index=at)
    return r2.reindex(pd.date_range(at[0], at[-1], freq="h"))


# For label t the last bar read is t-1, as for the trees.
def histories(r2: pd.Series, t: pd.DatetimeIndex) -> np.ndarray:
    i = r2.index.get_indexer(t)
    if (i < CONTEXT_H).any():
        raise SystemExit("a label has no full context")
    return np.lib.stride_tricks.sliding_window_view(r2.values, CONTEXT_H)[i - CONTEXT_H].astype(np.float32)


# Mean of a distribution given by a few quantiles: linear between them, flat beyond the outermost.
def mean_of(q: np.ndarray, levels: np.ndarray) -> np.ndarray:
    return q[:, 0] * levels[0] + ((q[:, 1:] + q[:, :-1]) / 2 * np.diff(levels)).sum(axis=1) + q[:, -1] * (1 - levels[-1])


def chronos_raw(r2: pd.Series, t: pd.DatetimeIndex, quantiles) -> pd.Series:
    q, levels = quantiles(histories(r2, t))
    return pd.Series(np.log(mean_of(q.astype(float), levels) / 1e4), index=t)


# Level correction, always applied: mean of RV / forecast over the labels of the last 12 months already realized at
# the origin. The mean ratio, not the median one, because it is the constant that a variance forecast should have.
def corrected(raw: pd.Series, y: pd.Series, origins: pd.DatetimeIndex) -> pd.Series:
    out = []
    for o in origins:
        a = raw.index[(raw.index > o - pd.DateOffset(months=CORRECTION_M)) & (raw.index <= o - pd.Timedelta(hours=J.C1.REALIZED_H))]
        b = raw.index[(raw.index >= o) & (raw.index < o + pd.DateOffset(months=3))]
        out.append(raw[b] + np.log(np.exp(y[a] - raw[a]).mean()))
    return pd.concat(out)


# ---- models ----------------------------------------------------------------------------------------------

def weights(name: str, fetch: bool = False) -> Path:
    os.environ |= {"HF_HOME": str(STORE.resolve()), "HF_HUB_DISABLE_TELEMETRY": "1", "HF_HUB_DISABLE_IMPLICIT_TOKEN": "1",
                   "HF_HUB_DISABLE_SYMLINKS_WARNING": "1"}
    from huggingface_hub import snapshot_download                       # noqa: PLC0415
    repo, revision, file = WEIGHTS[name]
    p = Path(snapshot_download(repo, revision=revision, cache_dir=STORE.resolve() / "hub", token=False, local_files_only=not fetch,
                               allow_patterns=[file] if file else ["*.json", "*.safetensors"]))
    return p / file if file else p


def tabicl_model(device: str = "cuda"):
    from tabicl import TabICLRegressor                                  # noqa: PLC0415
    path = weights("tabicl")

    def quantiles(x, y, z, phase):
        m = TabICLRegressor(n_estimators=VIEWS, norm_methods=["none", "power"], batch_size=1, model_path=path, allow_auto_download=False,
                            device=device, use_amp=False, random_state=phase).fit(x, y)
        return m.predict(z, output_type="raw_quantiles")
    return quantiles


def chronos_model(device: str = "cuda", batch: int = 64):
    import torch                                                        # noqa: PLC0415
    from chronos import Chronos3Pipeline                                # noqa: PLC0415
    p = Chronos3Pipeline.from_pretrained(weights("chronos"), device_map=device, dtype=torch.float32)

    # Step 0 is bar t itself, not yet known and not in the target: the sum runs over steps 1..30.
    def quantiles(h):
        q = p.predict([torch.from_numpy(x) for x in h], prediction_length=J.F3.H + 1, aggregation="sum", aggregation_indices=list(range(1, J.F3.H + 1)),
                      cross_learning=False, snap_integers=False, batch_size=batch, context_length=CONTEXT_H)
        return np.stack([k[0, :, 0].numpy() for k in q]), np.asarray(p.quantiles)
    return quantiles


# ---- stages ----------------------------------------------------------------------------------------------

# One file per quarter, so that an interrupted run resumes. Returns the forecasts and the seconds spent.
def by_quarter(name: str, coin: str, origins: pd.DatetimeIndex, one) -> tuple[pd.Series, dict]:
    (STORE / "parts").mkdir(parents=True, exist_ok=True)
    out, sec = [], {}
    for o in origins:
        p, t0 = STORE / "parts" / f"{name}_{coin}_{o:%Y%m}.parquet", time.time()
        if not p.exists():
            one(o).to_frame(name).to_parquet(p.with_suffix(".tmp"))
            p.with_suffix(".tmp").replace(p)
            sec[f"{o:%Y-%m}"] = round(time.time() - t0, 1)
            print(p.name, sec[f"{o:%Y-%m}"], "s", flush=True)
        out.append(pd.read_parquet(p)[name])
    return pd.concat(out), sec


def finish(name: str, coin: str, f: pd.Series, sec: dict, fixed: dict) -> dict:
    import platform                                                     # noqa: PLC0415
    from importlib.metadata import version                              # noqa: PLC0415
    d = J.load_base(coin)
    t = d.index[d.index >= J.SPAN[0]]
    if not f.index.equals(t):
        raise SystemExit("the forecasts do not cover exactly the evaluation labels")
    path, w = J.HOME / f"fc_{name}_{coin}.parquet", weights(name)
    f.astype(np.float32).rename(name).rename_axis("t").to_frame().to_parquet(path)
    repo, revision, file = WEIGHTS[name]
    files = [w] if file else sorted(w.glob("*.safetensors"))
    meta = {"repo": repo, "revision": revision, "weights_sha256": {p.name: J.C1.sha(p) for p in files}, **fixed,
            "packages": {k: version(k) for k in ("torch", "numpy", "pandas", "scikit-learn", "transformers", "tabicl", "chronos-forecasting")},
            "python": platform.python_version(), "base_sha256": J.C1.sha(J.HOME / f"base_{coin}.parquet"), "forecast_sha256": J.C1.sha(path),
            "labels": len(f), "of": len(pd.date_range(*J.SPAN, freq="h", inclusive="left")), "finite": float(np.isfinite(f).mean()), "seconds": sec}
    meta_path = path.with_suffix(".json")
    if meta_path.exists():                                              # keep the timings of quarters computed by an earlier run
        meta["seconds"] = json.loads(meta_path.read_text(encoding="utf-8"))["seconds"] | sec
    meta_path.write_text(json.dumps(meta, indent=2), encoding="utf-8")
    return {k: meta[k] for k in ("labels", "of", "finite", "seconds")}


def run_tabicl(coin: str) -> dict:
    d, m = J.load_base(coin), tabicl_model()
    f, sec = by_quarter("tabicl", coin, J.ORIGINS, lambda o: tabicl_quarter(d, o, m))
    rows = {f"{o:%Y-%m}": [len(context_rows(d, o, k)) for k in range(STEP)] for o in J.ORIGINS}
    return finish("tabicl", coin, f, sec, {"columns": list(COLUMNS), "step": STEP, "views": VIEWS, "seeds": list(range(STEP)), "precision": "float32", "context_rows": rows})


def run_chronos(coin: str) -> dict:
    d, m = J.load_base(coin), chronos_model()
    raw = J.candles(coin)[0]
    r2 = squared_returns(raw[raw["open_time"] < pd.Timestamp(J.SPAN[1], tz="UTC")])
    first = J.ORIGINS[0] - pd.DateOffset(months=CORRECTION_M)
    f, sec = by_quarter("chronos", coin, pd.date_range(first, J.SPAN[1], freq="QS", inclusive="left"), lambda o: chronos_raw(r2, J.eval_rows(d, o), m))
    return finish("chronos", coin, corrected(f, d["y"], J.ORIGINS), sec, {
        "context_h": CONTEXT_H, "last_bar": "t-1", "cross_learning": False, "aggregation": "sum of steps 1..30", "correction_months": CORRECTION_M,
        "seeds": "none, the forecast is deterministic", "precision": "float32"})


def main() -> int:
    ap = argparse.ArgumentParser(description="WF22: walk-forward forecasts of two models pretrained on synthetic data")
    ap.add_argument("stage", choices=("fetch", "tabicl", "chronos"))
    ap.add_argument("--coin", choices=list(J.CANDLES), default="btc")
    a = ap.parse_args()
    if a.stage == "fetch":
        res = {k: str(weights(k, fetch=True)) for k in WEIGHTS}
    else:
        res = {"tabicl": run_tabicl, "chronos": run_chronos}[a.stage](a.coin)
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    for _st in (sys.stdout, sys.stderr):
        _st.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
