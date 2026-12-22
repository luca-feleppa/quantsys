# ENC2 / D1-bis / STRAT1 JUDGE (pre-registered in STATUS.md, 2026-12-22).
# Stages, each written once to results/vols/ and refused if already there:
#   enc2-val    y ~ IV30 + HAR-C + NN on val, H1 b_nn > 0
#   enc2-test   expanding HAR-IV+NN vs HAR-IV, QLIKE ratio and DM (needs enc2-val PASS)
#   d1bis       D1 design with the corrected 2026-12-22 input window
#   strat-dev   five strategies on their development window
#   strat-test  the strategies that advanced, one-sided p, Holm with m = 5 fixed
# Timing: a decision tick is the CLOSE of the last candle. y = log variance of the
# next 30 hourly returns; IV30 uses trades <= tick; the NN window ends on that candle
# (npz label == tick); HAR-C is fitted on the npz train split only.
# No row after 2026-10-20 is ever loaded into a statistic (reserved sample).
import argparse
import importlib.util
import json
import math
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from quantsys.model.vol_metrics import (EPS, HAR_C_COLS, build_har_cj_frame,       # noqa: E402
                                        diebold_mariano, qlike, qlike_series)


def _load(name):
    s = importlib.util.spec_from_file_location(name, Path(__file__).with_name(f"{name}.py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


ENC1, D1 = _load("encompassing_judge"), _load("divergence_judge")
ols_hac = ENC1.ols_hac

H, HOURS = 30, 8760.0
VAL = ("2025-01-23 21:00", "2025-10-21 00:00")
TEST = ("2025-10-21 02:00", "2026-06-16 00:00")
RESERVED_FROM = pd.Timestamp("2026-10-20", tz="UTC")
MIN_COVERAGE, CONTROL_T, ALPHA = 0.95, 3.0, 0.05
MATERIALITY = 0.95
WARMUP_DAYS = 60
# STRAT1 costs: median taker slippage of the 30h ATM straddle vs mark (98 days of the
# recorded chain) and the venue option fee per leg.
SLIP, FEE_LEG, FEE_CAP = 0.070, 0.0003, 0.125
EDGE = 0.23                       # log-variance edge that pays the ~11% premium cost
DEV_T = 1.0                       # advance to test: net mean > 0 and t >= 1
FAMILY = ["S1_short", "S2_nn", "S3_hariv", "S4_carry", "S5_trend"]
MIN_TRADES = {"S1_short": 100, "S2_nn": 40, "S3_hariv": 40}
LONG_DEV, LONG_TEST = ("2019-10-15", "2024-12-31"), ("2025-01-01", "2026-07-18")
OUT = Path("results/vols")


def utc(x):
    return pd.Timestamp(x, tz="UTC")


def candles() -> pd.Series:
    raw = pd.read_parquet("data/raw_candles.parquet")
    s = pd.Series(raw["close"].astype(float).values, index=pd.to_datetime(raw["open_time"], utc=True)).sort_index()
    return s


# NN log-RV on the npz splits, indexed by tick (npz label t: window ends on bar t-1h).
def nn_forecast(splits) -> pd.Series:
    cache = Path("data/iv_hist/nn_canonical_npz.parquet")
    if cache.exists():
        c = pd.read_parquet(cache)["x_nn"]
        return c
    import torch                                                       # noqa: PLC0415
    from quantsys.model.ensemble import EnsembleModel                  # noqa: PLC0415
    from quantsys.utils import PipelineState, assert_model_dataset_scaler  # noqa: PLC0415
    import logging                                                     # noqa: PLC0415
    mdir, npz = Path("models") / ENC1.ARCH, Path("data/lstm_dataset.npz")
    d = np.load(npz, allow_pickle=True)
    ps = PipelineState.load(str(mdir / "pipeline_state.pkl"))
    assert_model_dataset_scaler(ps, model_dir=mdir, arch=ENC1.ARCH, npz=npz, allow_mismatch=False,
                                npz_arrays=d, allow_macro_mismatch=False, logger=logging.getLogger("enc2"))
    i = ps.scale_cols.index("target_ret")
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model, out = EnsembleModel.load(str(mdir), dev), []
    for sp in splits:
        X, Xm = d[f"X_{sp}"], d[f"X_macro_{sp}"]
        with torch.no_grad():
            mu = [model(torch.from_numpy(X[a:a + 256]).float().to(dev), torch.from_numpy(Xm[a:a + 256]).float().to(dev))[0]
                  .cpu().numpy().ravel() for a in range(0, len(X), 256)]
        out.append(pd.Series(np.concatenate(mu) * float(ps.scaler.scale_[i]) + float(ps.scaler.center_[i]),
                             index=pd.to_datetime(d[f"t_{sp}"]).tz_localize("UTC")))
    s = pd.concat(out).rename("x_nn")
    s.to_frame().to_parquet(cache)
    return s


def frame() -> pd.DataFrame:
    c = candles()
    raw = pd.read_parquet("data/raw_candles.parquet").sort_values("open_time").reset_index(drop=True)
    har = build_har_cj_frame(raw, H, 24)
    har.index = pd.to_datetime(har.index, utc=True)
    tr = har[har.index <= utc("2025-01-22 12:00")]          # target fully inside the npz train span
    b, *_ = np.linalg.lstsq(np.column_stack([np.ones(len(tr)), tr[HAR_C_COLS]]), tr["y"], rcond=None)
    idx = c.index[(c.index >= utc("2024-11-21")) & (c.index < RESERVED_FROM - pd.Timedelta(hours=H + 1))]
    lr2 = np.log(c / c.shift(1)) ** 2
    df = pd.DataFrame({"y": np.log(lr2.rolling(H).sum().shift(-H) + EPS).reindex(idx),
                       "harc": pd.Series(np.column_stack([np.ones(len(har)), har[HAR_C_COLS]]) @ b, har.index).reindex(idx)})
    df.index = df.index + pd.Timedelta(hours=1)             # bar open -> decision tick
    iv = pd.read_parquet("data/iv_hist/iv30_trades.parquet").set_index("tick")["iv30"]
    iv.index = pd.to_datetime(iv.index, utc=True)
    df["iv"] = np.log((iv.reindex(df.index) / 100) ** 2 * H / HOURS)
    df["nn"] = nn_forecast(("val", "test")).reindex(df.index)
    return df


def _fit(e, cols):
    return ols_hac(e["y"].values, np.column_stack([np.ones(len(e)), *[e[c] for c in cols]]), ["const", *cols])


def cut(df, win):
    return df[(df.index >= utc(win[0])) & (df.index <= utc(win[1]))]


def enc2_val(df) -> dict:
    v = cut(df, VAL)
    e = v[np.isfinite(v).all(axis=1)]
    ctrl, main = _fit(e, ["iv"]), _fit(e, ["iv", "harc", "nn"])
    ok = len(e) / len(v) >= MIN_COVERAGE and ctrl["iv"]["t_hac"] >= CONTROL_T
    passed = main["nn"]["coef"] > 0 and main["nn"]["p_one_sided_gt0"] <= ALPHA
    return {"verdict": ("PASS" if passed else "FAIL") if ok else "NO_CONCLUSION", "n": len(e),
            "coverage": len(e) / len(v), "control_iv_only": ctrl, "main": main,
            "readings": {"iv_nn": _fit(e, ["iv", "nn"]), "iv_harc": _fit(e, ["iv", "harc"]), "nn_only": _fit(e, ["nn"])}}


# Expanding log-linear forecast, refitted daily on targets fully realized before the
# refit; level = exp(yhat + s2/2).
def expanding(df, cols) -> pd.DataFrame:
    e = df[np.isfinite(df[cols]).all(axis=1)]
    out = []
    for day, g in e.groupby(e.index.floor("D")):
        p = e[(e.index <= day - pd.Timedelta(hours=H)) & np.isfinite(e["y"])]
        if len(p) < WARMUP_DAYS * 24 * 0.9:
            continue
        X = np.column_stack([np.ones(len(p)), p[cols]])
        b, *_ = np.linalg.lstsq(X, p["y"], rcond=None)
        s2 = float(np.var(p["y"] - X @ b, ddof=X.shape[1]))
        out.append(pd.DataFrame({"yhat": np.column_stack([np.ones(len(g)), g[cols]]) @ b, "s2": s2}, index=g.index))
    return pd.concat(out)


def enc2_test(df) -> dict:
    df = df[df.index >= utc(VAL[0])]
    arms = {"hariv_nn": ["iv", "harc", "nn"], "hariv": ["iv", "harc"], "iv": ["iv"], "harc": ["harc"]}
    f = {k: expanding(df, c) for k, c in arms.items()}
    t = cut(df, TEST)
    base = t.index[np.isfinite(t).all(axis=1)]
    rv = np.exp(df["y"].reindex(base).values)
    lev = {k: np.exp(v["yhat"] + v["s2"] / 2).reindex(base).values for k, v in f.items()}
    q = {k: qlike(rv, v) for k, v in lev.items()}
    from scipy import stats                                            # noqa: PLC0415

    def dm(a, b):
        r = diebold_mariano(qlike_series(rv, lev[a]), qlike_series(rv, lev[b]), h=H, lag=H)
        return {"ratio": q[a] / q[b], "dm": r, "p_one_sided": float(stats.t.cdf(r["dm_hln"], df=r["n"] - 1))}
    m = dm("hariv_nn", "hariv")
    ok = len(base) / len(t) >= MIN_COVERAGE
    passed = m["ratio"] <= MATERIALITY and m["p_one_sided"] <= ALPHA
    return {"verdict": ("PASS" if passed else "FAIL") if ok else "NO_CONCLUSION", "n": len(base),
            "coverage": len(base) / len(t), "qlike": q, "main": m,
            "readings": {"hariv_vs_iv": dm("hariv", "iv"), "hariv_vs_harc": dm("hariv", "harc")}}


def d1bis(arm_b: Path) -> dict:
    df = D1.build_frame({"B": D1.load_arm(arm_b)})
    e = df[df["B"].notna()]
    one = np.ones(len(e))
    ctrl = {k: ols_hac(e["y"].values, np.column_stack([one, e[k]]), ["const", k]) for k in ("atm", "dvol")}
    fit = {k: ols_hac(e["y"].values, np.column_stack([one, e[k], e["B"]]), ["const", "b_k", "b_x"]) for k in ctrl}
    good = {k: ctrl[k][k]["t_hac"] >= CONTROL_T and len(e) / len(df) >= MIN_COVERAGE for k in ctrl}
    p = {k: fit[k]["b_x"]["p_one_sided_gt0"] if good[k] else 1.0 for k in ctrl}
    rej = D1.holm(p)
    return {"n": len(e), "coverage": len(e) / len(df), "controls": ctrl, "fits": fit, "p": p,
            "holm_pass": {k: (rej[k] if good[k] else None) for k in p},
            "nn_only": ols_hac(e["y"].values, np.column_stack([one, e["B"]]), ["const", "B"])}


# ---- STRAT1 ---------------------------------------------------------------
def black_straddle(F, K, sd):
    from scipy.stats import norm                                       # noqa: PLC0415
    d1 = (np.log(F / K) + sd ** 2 / 2) / sd
    c = F * norm.cdf(d1) - K * norm.cdf(d1 - sd)
    return (2 * c - F + K) / F                                         # BTC per 1 BTC notional


def delivery_prices() -> pd.Series:
    import requests                                                    # noqa: PLC0415
    rows, off = [], 0
    while off < 900:
        r = requests.get("https://www.deribit.com/api/v2/public/get_delivery_prices",
                         params={"index_name": "btc_usd", "offset": off, "count": 100}, timeout=30).json()["result"]["data"]
        rows, off = rows + r, off + len(r)
    d = pd.DataFrame(rows).drop_duplicates("date")
    return pd.Series(d["delivery_price"].astype(float).values, index=pd.to_datetime(d["date"], utc=True) + pd.Timedelta(hours=8))


# One 30h ATM straddle a day, opened at 02:00 UTC on the expiry 30h ahead; PnL as a
# fraction of the premium, net of slippage and venue fees.
def straddles(df) -> pd.DataFrame:
    c, dp = candles(), delivery_prices()
    e = df[(df.index.hour == 2) & np.isfinite(df["iv"])].copy()
    F = c.reindex(e.index - pd.Timedelta(hours=1)).values
    step = np.where(F > 0, 500.0, np.nan)
    K = np.round(F / step) * step
    prem = black_straddle(F, K, np.exp(e["iv"].values / 2))
    P = dp.reindex(e.index + pd.Timedelta(hours=H)).values
    payoff = np.abs(P - K) / P
    fee = 2 * np.minimum(FEE_LEG, FEE_CAP * prem / 2)
    e["short"] = (prem * (1 - SLIP) - fee - payoff) / prem
    e["long"] = (payoff - prem * (1 + SLIP) - fee) / prem
    e["short_gross"] = (prem - payoff) / prem
    return e[np.isfinite(e["short"])]


def signal_pnl(tr, fc) -> pd.Series:
    f = fc.reindex(tr.index).dropna()
    t = tr.loc[f.index]
    edge = f["yhat"] + f["s2"] / 2 - t["iv"]
    r = pd.Series(np.where(edge < -EDGE, t["short"], np.where(edge > EDGE, t["long"], np.nan)), index=t.index)
    return r.dropna()


def daily_long_history() -> pd.DataFrame:
    c = candles()
    d = c.groupby(c.index.floor("D")).last()
    f = pd.read_parquet("data/funding_rate.parquet")
    fr = pd.Series(f["funding_rate"].astype(float).values, index=pd.to_datetime(f["open_time"], utc=True)).sort_index()
    m = pd.read_parquet("data/macro_fred.parquet")["fed_funds"]
    m.index = pd.to_datetime(m.index, utc=True)
    out = pd.DataFrame({"r": d.pct_change()})
    out["rf"] = (m.reindex(m.index.union(out.index)).ffill().shift(1).reindex(out.index) / 100 / 365).values
    # carry: hold through funding k+1 when the mean of the last 21 fundings annualizes above 5%,
    # leave below 0; 15 bps per side (spot taker 10 + perp taker 5); capital 1.2x notional.
    ann = fr.rolling(21).mean() * 3 * 365
    pos, st = [], 0
    for a in ann.values:
        st = 1 if a > 0.05 else (0 if a < 0 else st)
        pos.append(st)
    pos = pd.Series(pos, index=fr.index).shift(1).fillna(0)
    pay = pos * fr - 0.0015 * pos.diff().abs().fillna(0)
    held = pos.groupby(pos.index.floor("D")).mean()
    out["carry"] = pay.groupby(pay.index.floor("D")).sum().reindex(out.index) / 1.2 - held.reindex(out.index) * out["rf"]
    # trend: weekly, long when the 28d return is positive, size min(1, 40%/30d vol), 10 bps per turnover.
    vol = out["r"].rolling(30).std() * math.sqrt(365)
    w = ((d / d.shift(28) - 1 > 0) * np.minimum(1.0, 0.40 / vol)).where(d.index.dayofweek == 6).ffill().shift(1)
    out["trend"] = w * (out["r"] - out["rf"]) - 0.0010 * w.diff().abs()
    out["mkt"] = out["r"] - out["rf"]
    return out


def _mean_test(r: pd.Series, lag: int) -> dict:
    import statsmodels.api as sm                                       # noqa: PLC0415
    from scipy import stats                                            # noqa: PLC0415
    if len(r) < 10:
        return {"n": len(r), "mean": None, "t": None, "p": 1.0}
    f = sm.OLS(r.values, np.ones(len(r))).fit(cov_type="HAC", cov_kwds={"maxlags": lag})
    return {"n": len(r), "mean": float(f.params[0]), "sd": float(r.std()), "t": float(f.tvalues[0]),
            "p": float(stats.norm.sf(f.tvalues[0]))}


def strat(stage: str, df: pd.DataFrame) -> dict:
    import statsmodels.api as sm                                       # noqa: PLC0415
    from scipy import stats                                            # noqa: PLC0415
    win, lwin = (VAL, LONG_DEV) if stage == "dev" else (TEST, LONG_TEST)
    df = df[df.index >= utc(VAL[0])]
    tr = straddles(df)
    s = {"S1_short": tr["short"], "S2_nn": signal_pnl(tr, expanding(df, ["iv", "harc", "nn"])),
         "S3_hariv": signal_pnl(tr, expanding(df, ["iv", "harc"]))}
    res = {k: _mean_test(cut(v, win), 2) for k, v in s.items()}
    L = cut(daily_long_history(), lwin)
    res["S4_carry"] = _mean_test(L["carry"].dropna(), 30)
    t = L[["trend", "mkt"]].dropna()
    f = sm.OLS(t["trend"].values, sm.add_constant(t["mkt"].values)).fit(cov_type="HAC", cov_kwds={"maxlags": 30})
    res["S5_trend"] = {"n": len(t), "mean": float(f.params[0]), "beta": float(f.params[1]), "t": float(f.tvalues[0]),
                       "p": float(stats.norm.sf(f.tvalues[0])), "sharpe": float(t["trend"].mean() / t["trend"].std() * 365 ** .5),
                       "sharpe_btc": float(t["mkt"].mean() / t["mkt"].std() * 365 ** .5)}
    return {"results": res, "gross_short_premium": _mean_test(cut(tr["short_gross"], win), 2)}


def run(stage: str, arm_b: Path) -> dict:
    path = lambda s: OUT / f"enc2_{s}.json"                            # noqa: E731
    if path(stage).exists():
        raise SystemExit(f"{path(stage)} already exists: each stage is read once")
    prev = {"enc2-test": "enc2-val", "strat-test": "strat-dev"}.get(stage)
    p = json.loads(path(prev).read_text()) if prev else None
    if stage == "enc2-test" and p["verdict"] != "PASS":
        raise SystemExit("enc2-val is not a PASS: test not authorized")
    if stage == "d1bis":
        res = d1bis(arm_b)
    elif stage.startswith("enc2"):
        res = (enc2_val if stage == "enc2-val" else enc2_test)(frame())
    else:
        res = strat(stage.split("-")[1], frame())
        if stage == "strat-dev":
            res["advance"] = [k for k, r in res["results"].items() if r["mean"] and r["mean"] > 0 and r["t"] >= DEV_T
                              and r["n"] >= MIN_TRADES.get(k, 0) / 2]
        else:
            keep = [k for k in p["advance"] if res["results"][k]["n"] >= MIN_TRADES.get(k, 0)]
            res["results"] = {k: v for k, v in res["results"].items() if k in p["advance"]}
            res["holm_pass"] = D1.holm({k: (res["results"][k]["p"] if k in keep else 1.0) for k in FAMILY})
    path(stage).write_text(json.dumps(res, indent=2, default=str), encoding="utf-8")
    return res


if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):
        _s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="ENC2 / D1-bis / STRAT1 judge")
    ap.add_argument("stage", choices=["enc2-val", "enc2-test", "d1bis", "strat-dev", "strat-test"])
    ap.add_argument("--arm-b", type=Path, default=Path("results/vol_paper/replay/forecasts_replay_canonical_1h_vols_fixed.parquet"))
    a = ap.parse_args()
    print(json.dumps(run(a.stage, a.arm_b), indent=1, default=str))
