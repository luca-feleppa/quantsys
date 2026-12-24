# NULL2: does the real path of WF22 (FeatureBuilder, base_frame, the tree recipe) gain on candles where it should not?
# Simulated OHLCV: the next variance is the HAR-C recursion of NULL1, a function of past returns alone. Ranges, volume,
# trades and taker flow depend on the return and variance of their own hour plus noise, so a misplaced hour would show.
# HAR-C is exact one hour ahead, not thirty: other functions of past returns can beat it honestly. So two questions:
#   foresight  exact null. The oracle, the mean variance given all past returns, comes from the recursion run forward.
#              For two forecasts f and c known at t, (RV - oracle) * (1/f - 1/c), the part of their loss gap due to the
#              surprise, has mean zero whatever they know of the past. Below zero, f knows more of the future than c
#   against_har  the loss ratio full/wls, to be read next to oracle/wls, which says how beatable HAR-C is
#   full    every input of base_frame
#   levels  the 12 variance levels only: the c of foresight, close to full and so with little noise. A leak common to
#           both would cancel: it is looked for in levels against HAR-C, with more noise, and by the tests on the inputs.
#           The plain ratio full/levels is descriptive: the other inputs hold the path of returns, which is legitimate
#   ahead   full, with the rows moved two hours so that label t sees bar t+1, the first bar of its target. Positive
#           control, read on foresight: against full it would also be paid for bar t, which HAR-C sees honestly
# Not covered: the added inputs of the B arms, funding (drawn on its own), errors in how real data are collected.
#   time | run | report      --workers 1 or 2
import argparse
import importlib.util
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np                                                      # noqa: E402
import pandas as pd                                                     # noqa: E402

_s = importlib.util.spec_from_file_location("null1_size", Path(__file__).with_name("null1_size.py"))
N1 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(N1)
W, P, C1, TB, F3 = N1.W, N1.P, N1.C1, N1.TB, N1.F3

HOME = Path("data/null2")
ARMS = ("full", "levels", "ahead")
ORIGINS = [pd.Timestamp(x) for x in ("2022-01-01", "2023-01-01", "2024-01-01")]     # each refit serves twelve months, not three, to keep it light
SEEDS = 2
# About 400 s a replication. Standard deviation of foresight assumed 2.1%: 1.4% on the trees of NULL1 with and without 12
# noise columns, times 1.5 because full differs more from levels. Then P(clear) without any leak is 83% with 50.
REPS = 50                                                               # set on 2026-12-24 before any count, see data/null2/plan.txt
# Decided before any count. Alarm: mean below zero at 1% over replications, and at least 1% of loss gained.
# Clear: the 99% lower bound is above 0.99. Anything else: no conclusion.
LEVEL, GAIN = 0.01, 0.99
PATHS = 100                                                             # of the oracle; their noise does not bias foresight


# Hourly bars around the simulated closes. High and low are extremes of a Brownian bridge with the volatility of that
# hour. Volume follows the size of the return and the taker share its sign, with a daily cycle and slow swings.
def candles(sim: dict, g: np.random.Generator) -> tuple[pd.DataFrame, pd.DataFrame]:
    r, sd, n = sim["r"], sim["sd"], len(sim["r"])
    t = pd.date_range(N1.START, periods=n, freq="h", tz="UTC").as_unit("ms")
    c = 1e4 * np.exp(np.cumsum(r))
    o = np.r_[1e4, c[:-1]]
    top, low = ((r + k * np.sqrt(r ** 2 - 2 * sd ** 2 * np.log(g.uniform(size=n)))) / 2 for k in (1, -1))
    cycle = 0.4 * np.sin(2 * np.pi * (np.arange(n) % 24) / 24)
    vol = np.exp(7 + cycle + 0.6 * N1.ar1(g, n, 0.5 ** (1 / 48)) + 0.4 * g.normal(size=n) + 0.5 * np.log(0.1 + np.abs(r) / sd.mean()))
    share = np.clip(0.5 + 0.05 * np.tanh(r / sd) + 0.03 * N1.ar1(g, n, 0.5 ** (1 / 6)) + 0.03 * g.normal(size=n), 0.05, 0.95)
    mean = np.sqrt(o * c) * np.exp(1e-4 * g.normal(size=n))
    raw = pd.DataFrame({"open_time": t, "close_time": t + pd.Timedelta(milliseconds=3_599_999), "open": o, "high": o * np.exp(top), "low": o * np.exp(low),
                        "close": c, "volume": vol, "quote_vol": vol * mean, "trades": np.ceil(vol * np.exp(3 + 0.2 * g.normal(size=n))).astype(np.int64),
                        "taker_buy_vol": vol * share, "taker_buy_quote_vol": vol * share * mean})
    at = t[::8]
    return raw, pd.DataFrame({"open_time": at, "funding_rate": 1e-4 * (1 + N1.ar1(g, len(at), 0.9))})


# The shocks of N1.simulate.
def shocks(par: dict, g: np.random.Generator, size: tuple) -> np.ndarray:
    nu, k = par["nu"], N1.NOISE_SD
    return g.standard_t(nu, size) * np.sqrt((nu - 2) / nu) * np.exp(k * g.normal(size=size) / 2 - k ** 2 / 4)


# Expected variance of the `steps` hours after each position, given all returns up to it: the recursion of N1.simulate
# run forward, adding variances and not squared returns.
def oracle(par: dict, r: np.ndarray, at: np.ndarray, g: np.random.Generator, paths: int = PATHS, steps: int = F3.H) -> np.ndarray:
    a = np.abs(r)
    q, ab, cap = r ** 2, a * np.r_[0.0, a[:-1]], N1.CAP * par["mean_r2"]
    cq, cab, out = np.r_[0.0, np.cumsum(q)], np.r_[0.0, np.cumsum(ab)], []
    for i in np.array_split(at, max(1, len(at) // 500)):
        size, last = (len(i), paths), a[i][:, None]
        sums = [[(c[i + 1] - c[i + 1 - w])[:, None] for c in (cq, cab)] for w in N1.WINDOWS]
        total = np.zeros(size)
        for j in range(1, steps + 1):
            v = sum(b * np.minimum(x, y * N1.BV) / w for b, (x, y), w in zip(par["b"][1:], sums, N1.WINDOWS)) + par["b"][0] / F3.H
            v = np.minimum(v, cap)
            total += v
            x = np.abs(np.sqrt(v) * shocks(par, g, size))
            sums = [[u + x * x - q[i + j - w][:, None], y + x * last - ab[i + j - w][:, None]] for (u, y), w in zip(sums, N1.WINDOWS)]
            last = x
        out.append(total.mean(axis=1))
    return np.concatenate(out)


def layout() -> dict:
    return json.loads((C1.FROZEN / "layout.json").read_text(encoding="utf-8"))


def arm_inputs(d: pd.DataFrame, arm: str) -> pd.DataFrame:
    x = d[W.input_cols(d)]
    if arm == "levels":
        return x[[f"lrv_{k}" for k in TB.RV_H] + F3.HAR_C_COLS]
    return x if arm == "full" else x.shift(freq="-2h").reindex(d.index)


def replicate(seed: int) -> dict:
    path = HOME / "reps" / f"{seed:04d}.parquet"
    if path.exists():
        return {"seconds": 0.0}
    t0, g = time.time(), np.random.default_rng([77, seed])
    n = len(pd.date_range(N1.START, W.SPAN[1], freq="h", inclusive="left")) + F3.H + 1
    par = N1.params()
    sim = N1.simulate(par, n, g)
    d = W.base_frame(*candles(sim, g), layout())
    t1, out = time.time(), []
    keep, TB.SEEDS = TB.SEEDS, SEEDS
    try:
        for o in ORIGINS:
            a, b = W.train_rows(d, o), d.index[d.index.year == o.year]
            f = d.loc[b, ["y", "wls", "wls_lag"]].copy()
            f["oracle"] = np.log(oracle(par, sim["r"], ((b - pd.Timestamp(N1.START)) // pd.Timedelta(hours=1)).values, np.random.default_rng([78, seed, o.year])))
            for arm in ARMS:
                x = arm_inputs(d, arm)
                u = a[a <= a.max() - pd.Timedelta(hours=2)]              # the rows moved ahead stay inside the training period
                p, _ = P.trees(x.loc[u].values, np.exp(d.loc[u, "y"] - d.loc[u, "wls_lag"]).values, u, {"o": x.loc[b].values})
                f = f.join(pd.DataFrame(p["o"].T + d.loc[b, "wls_lag"].values[:, None], index=b, columns=[f"{arm}_{i}" for i in range(SEEDS)]))
            out.append(f)
    finally:
        TB.SEEDS = keep
    path.parent.mkdir(parents=True, exist_ok=True)
    pd.concat(out).to_parquet(path.with_suffix(".tmp"))
    path.with_suffix(".tmp").replace(path)
    return {"seconds": round(time.time() - t0, 1), "inputs_seconds": round(t1 - t0, 1), "inputs": len(W.input_cols(d)), "rows": len(d)}


# One number per replication, a log loss ratio or a share of loss, then Student over replications: they are independent, no long-run variance needed.
def verdict(x: np.ndarray) -> dict:
    from scipy import stats                                             # noqa: PLC0415
    m, se = float(x.mean()), float(x.std(ddof=1) / np.sqrt(len(x)))
    k = float(stats.t.ppf(1 - LEVEL, len(x) - 1))
    alarm, clear = m + k * se < 0 and np.exp(m) <= GAIN, np.exp(m - k * se) > GAIN
    return {"ratio": float(np.exp(m)), "low99": float(np.exp(m - k * se)), "high99": float(np.exp(m + k * se)), "sd": float(x.std(ddof=1)),
            "outcome": "ALARM" if alarm else "CLEAR" if clear else "NO_CONCLUSION"}


# The part of the loss gap a - b that comes from the surprise: zero in the mean for forecasts known at the label.
def foresight(f: pd.DataFrame, a: str, b: str) -> float:
    return float(((np.exp(f["y"]) - np.exp(f["oracle"])) * (np.exp(-P.point(f, a)) - np.exp(-P.point(f, b)))).mean())


def summary() -> dict:
    loss, seen = [], []
    for i in range(REPS):
        f = pd.read_parquet(HOME / "reps" / f"{i:04d}.parquet")
        if not np.isfinite(f.values).all():
            raise SystemExit(f"replication {i}: missing forecasts")
        loss.append({k: float(F3.qlike_series(np.exp(f["y"].values), np.exp(P.point(f, k))).mean()) for k in ("oracle", "wls", "wls_lag", *ARMS)})
        seen.append({f"{a}/{b}": foresight(f, a, b) for a, b in (("full", "levels"), ("ahead", "levels"), ("levels", "wls"), ("full", "wls"))})
    loss, seen = pd.DataFrame(loss), pd.DataFrame(seen)
    q, seen = np.log(loss), seen / loss["wls"].mean()                    # foresight in units of the loss of HAR-C
    seen = {k: verdict(seen[k].values) for k in seen}
    pairs = (("full", "wls"), ("oracle", "wls"), ("full", "levels"), ("full", "wls_lag"), ("levels", "wls"), ("ahead", "wls"))
    ratios = {f"{a}/{b}": verdict((q[a] - q[b]).values) for a, b in pairs}
    har = ratios["full/wls"]["outcome"]
    ratios = {k: {x: y for x, y in v.items() if x != "outcome"} for k, v in ratios.items()}     # the others are descriptive
    ok = seen["ahead/levels"]["outcome"] == "ALARM"
    return {"reps": REPS, "control_detected": ok, "verdict": seen["full/levels"]["outcome"] if ok else "NO_CONCLUSION",
            "against_har": har, "foresight": seen, "ratios": ratios}


def main() -> int:
    ap = argparse.ArgumentParser(description="NULL2: the real tree pipeline on candles without information")
    ap.add_argument("stage", choices=("time", "run", "report"))
    ap.add_argument("--workers", type=int, choices=(1, 2), default=2)
    a = ap.parse_args()
    HOME.mkdir(parents=True, exist_ok=True)
    if a.stage == "report" and (HOME / "report.json").exists():
        raise SystemExit("already reported: the counts are read once")
    if a.stage == "run":
        with ProcessPoolExecutor(a.workers) as ex:
            for i, r in enumerate(ex.map(replicate, range(REPS))):
                print(f"{i + 1}/{REPS} {r}", flush=True)
        return 0
    res = replicate(9999) if a.stage == "time" else summary()           # a seed outside the counts, and no result shown
    if a.stage == "report":
        (HOME / "report.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    for _st in (sys.stdout, sys.stderr):
        _st.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
