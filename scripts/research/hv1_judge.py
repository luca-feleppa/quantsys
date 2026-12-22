# HV1 (pre-reg 2026-12-22): does the regime model refitted daily improve the variance forecast of
# the next 4 hours? Forecasts at the start of each Rome slot (00, 04, .. 20), one log regression
# per side fitted before the output period.
#   T1  HAR + HMM vs HAR          confirms the exploratory reading of DIR1 (val, t -2.8)
#   T2  HARX + HMM vs HARX        HARX adds what the HMM reads (recent variance, volume, absolute
#                                 return, 180-day slot seasonality): is it the regime or the inputs?
# Stages, each read once: val (2024, T2 needs t <= -1.645 to go on), test (2025-01 -> 2026-10-21).
import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).parent))
import dir1_features as DF  # noqa: E402
import dir1_judge as DJ  # noqa: E402
from quantsys.model.vol_metrics import qlike_series  # noqa: E402

SPLIT = {"val": ("2024-01-01", "2025-01-01"), "test": ("2025-01-01", "2026-10-22")}
SCREEN_T, ALPHA, M_FAMILY, ADOPT, MIN_N = -1.645, 0.05, 2, 0.95, 2000
KNOWN_VAL = {"har": 0.24254475235831346, "har_hmm": 0.23496018002585042}   # results/vols/dir1v2_val.json
HARX = ["lrv_15", "lrv_60", "lrv_240", "lrv_1440", "relvol_15", "relvol_60_1440", "abs_ret_15", "seas_180"]
OUT = Path("results/vols")


def slots() -> pd.DataFrame:
    f = pd.read_parquet(DF.DATA / "features.parquet")
    loc = f.index.tz_localize("UTC").tz_convert("Europe/Rome")
    k = (loc.minute == 0) & (loc.hour % 4 == 0)
    f, loc = f[k], loc[k]
    c = np.log(pd.read_parquet(DF.DATA / "BTCUSDT.parquet", columns=["close"])["close"].values)
    cr2, i = DF.cs(np.diff(c, prepend=c[0]) ** 2), f["i"].values.astype(np.int64)
    x = pd.DataFrame({"y": f["rvfut_240"], "har": f["lrv_240"], "hmm": f["hmm_slot_lrv"], "relvol_15": f["relvol_15"],
                      "relvol_60_1440": f["relvol_60_1440"], "abs_ret_15": f["ret_15"].abs()}, index=f.index)
    for w in (15, 60, 240, 1440):
        x[f"lrv_{w}"] = np.log(DF.back(cr2, i, w) / w + DF.EPS)
    x["seas_180"] = seasonal(x["y"], loc.hour, loc.dayofweek >= 5)
    return x


# Mean log variance of the same slot and day type over the past 180 days; the current slot is excluded.
def seasonal(y: pd.Series, hour, weekend) -> pd.Series:
    g = y.groupby([np.asarray(hour), np.asarray(weekend)])
    return g.transform(lambda s: s.shift(1).rolling("180D", min_periods=10).mean())


# Level forecasts for the output rows; each regression sees only targets realized before them.
def forecasts(x: pd.DataFrame, start: str, end: str) -> tuple[pd.DataFrame, np.ndarray]:
    a, b = pd.Timestamp(start), pd.Timestamp(end)
    ok = np.isfinite(x).all(axis=1).values
    past, now = ok & (x.index < a - pd.Timedelta(days=1)), ok & (x.index >= a) & (x.index < b - pd.Timedelta(minutes=242))
    out = {}
    for name, cols in {"har": ["har"], "har_hmm": ["har", "hmm"], "harx": ["har", *HARX], "harx_hmm": ["har", *HARX, "hmm"]}.items():
        A = np.column_stack([np.ones(len(x)), x[cols].values])
        c, *_ = np.linalg.lstsq(A[past], x["y"].values[past], rcond=None)
        out[name] = np.exp(A[now] @ c + (x["y"].values[past] - A[past] @ c).var() / 2)
    return pd.DataFrame(out, index=x.index[now]), np.exp(x["y"].values[now])


def read(stage: str) -> dict:
    from scipy import stats                                            # noqa: PLC0415
    f, rv = forecasts(slots(), *SPLIT[stage])
    loss = {k: qlike_series(rv, f[k].values) for k in f}
    q = {k: float(v.mean()) for k, v in loss.items()}
    res = {"n": len(f), "qlike": q}
    for name, a, b in (("T1", "har_hmm", "har"), ("T2", "harx_hmm", "harx"), ("reading_harx_vs_har", "harx", "har")):
        t = DJ.nw_t(DJ.daily(loss[a] - loss[b], f.index))
        res[name] = {"ratio": q[a] / q[b], "t": t, "p": float(stats.norm.cdf(t))}
    return res


def main() -> int:
    ap = argparse.ArgumentParser(description="HV1: daily regime model for the next 4 hours of variance")
    ap.add_argument("stage", choices=list(SPLIT))
    stage = ap.parse_args().stage
    path = OUT / f"hv1_{stage}.json"
    if path.exists():
        raise SystemExit(f"{path} already exists: the stage is read once")
    if stage == "test":
        v = json.loads((OUT / "hv1_val.json").read_text(encoding="utf-8"))
        if v["verdict"] == "NO_CONCLUSION":
            raise SystemExit("the val control failed, the test is not read")
    res = read(stage)
    if stage == "val":
        # positive control: the exploratory reading of DIR1 must come back
        same = all(abs(res["qlike"][k] - v) < 5e-4 for k, v in KNOWN_VAL.items())
        res = {"verdict": "OK" if same else "NO_CONCLUSION", "advanced": ["T1"] + (["T2"] if res["T2"]["t"] <= SCREEN_T else []), **res}
    else:
        p = {k: res[k]["p"] if k in v["advanced"] else 1.0 for k in ("T1", "T2")}
        h = DJ.holm(p, M_FAMILY)
        if "T2" not in v["advanced"]:
            res.pop("T2")                                              # not read
        res = {"verdict": {k: "PASS" if h[k] else "FAIL" for k in p} if res["n"] >= MIN_N else "NO_CONCLUSION",
               "adopt": bool(h["T1"] and res["T1"]["ratio"] <= ADOPT), **res}
    path.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    for _st in (sys.stdout, sys.stderr):
        _st.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
