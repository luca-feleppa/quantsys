# NULL1: how often does the WF22 protocol pass when there is nothing to find, and how often when there is.
# Simulated hourly BTC-like candles over 2019-2024. The variance of the next hour is a HAR-C recursion in levels,
# estimated on 2019-2021 candles only, times iid noise, with Student returns. Each replication goes through the
# refits of WF22 (daily WLS HAR-C, quarterly trees); the forecasts are stored, then the judge reads them all at once.
# Three significance tests side by side: Diebold-Mariano with HAC 30, with HAC 120, and the cosine one of WF22.
#   flat   no seasonality: HAR-C is the reference, no input adds anything
#   week   hour-of-week variance factors, which no input reveals directly
#   plant  flat plus a persistent observed input that moves variance; calibrated on a long sample to a loss ratio of 0.92
#   steady the same input scales the returns without feeding the recursion. Added after the first reading: in plant the
#          input made the recursion explode (28 runs of 30 reached the variance ceiling), so its power is not credible.
#          Calibrated to 0.885 on a long sample, because in plant the refits on real sample sizes lost about 0.035
# Reduced inputs, to keep it fast: the 12 variance levels, plus noise columns (half iid, half with a 5 day half-life).
#   base = levels + 8 noise | more = base + 12 noise (B-type) | sig = base + the planted input
#   swap   two forecasts that are HAR-C plus independent errors of the same law: the loss gap has mean zero exactly, so
#          this measures the Diebold-Mariano test alone, for errors of different persistence, without trees
#   estimate | truth | time | run | swap | report      with --scenario for run, --workers up to 3
import argparse
import hashlib
import importlib.util
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")                           # before numpy: one thread per process
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np                                                      # noqa: E402
import pandas as pd                                                     # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
JUDGE = ROOT / "scripts" / "vol" / "wf22_judge.py"
_s = importlib.util.spec_from_file_location("wf22_judge", JUDGE)
W = importlib.util.module_from_spec(_s)
_s.loader.exec_module(W)
P, C1, TB, F3 = W.P, W.C1, W.TB, W.F3

HOME = Path("data/null1")
START, FIT_END = "2019-01-01", "2022-01-01"
BURN, NOISE_SD, CAP = 3000, 0.3, 200.0                                  # CAP: ceiling on variance, in units of its mean
HALF_LIFE, N_BASE, N_MORE = 120, 8, 12
SCENARIOS = ("flat", "week", "plant", "steady")
PAIRS = {"flat": {"A": {"A1": ("base", "wls")}, "B": {"B1": ("more", "base")}},
         "week": {"A": {"A1": ("base", "wls")}, "B": {"B1": ("more", "base")}},
         "plant": {"A": {"A1": ("sig", "wls")}, "B": {"B1": ("sig", "base")}},
         "steady": {"A": {"A1": ("sig", "wls")}, "B": {"B1": ("sig", "base")}}}
REPS = {"flat": 45, "week": 20, "plant": 30, "steady": 30}              # set from the timing of one replication, before any count
SWAP_REPS, SWAP_HALF_LIVES, SWAP_SD = 1000, (24, 120, 720), 0.25
TESTS, LEVELS = ("hac_30", "hac_120", "ewc"), (0.05, 0.0167, 0.005)     # hac_30 closed the gates up to 2026-12-23, ewc is WF22
TRUTH_H, TARGET_RATIO, STEADY_RATIO = 400_000, 0.92, 0.885
WINDOWS = (F3.H, 168, 720)
BV = np.pi / 2


# ---- generator --------------------------------------------------------------------------------------

# One-step recursion: 30 r2(t+1) on the three HAR-C levels, non-negative, weighted as the daily WLS of the claim.
def estimate(raw: pd.DataFrame) -> dict:
    from scipy import optimize, stats                                   # noqa: PLC0415
    raw = raw[raw["open_time"] < pd.Timestamp(FIT_END, tz="UTC")].reset_index(drop=True)
    har = F3.build_har_cj_frame(raw, F3.H, 24)
    r = pd.Series(np.log(raw["close"] / raw["close"].shift(1)).values, index=pd.DatetimeIndex(raw["open_time"]).tz_localize(None))
    nxt = (r ** 2).shift(-1).reindex(har.index)
    ok = nxt.notna()
    har, nxt = har[ok], nxt[ok]
    week = pd.Series(nxt.values, index=how(har.index + pd.Timedelta(hours=1))).groupby(level=0).mean()
    week = (week / week.mean()).reindex(range(168)).values
    lx = np.column_stack([np.ones(len(har)), har[F3.HAR_C_COLS]])
    k = np.exp(-(lx @ np.linalg.lstsq(lx, har["y"].values, rcond=None)[0]))
    vx = np.column_stack([np.ones(len(har)), np.exp(har[F3.HAR_C_COLS].values)])
    unit = vx[:, 1:].mean()                                             # the constant in the units of the others
    b, _ = optimize.nnls(np.column_stack([vx[:, 0] * unit, vx[:, 1:]]) * k[:, None], F3.H * nxt.values * k)
    b[0] *= unit
    kept = float(vx[:, 1:].mean(axis=0) @ b[1:] / (vx @ b).mean())      # share of the mean variance that comes from the past
    e = r.shift(-1).reindex(har.index).values / np.sqrt(vx @ b / F3.H * week[how(har.index + pd.Timedelta(hours=1))])
    nu = float(stats.t.fit(e, floc=0)[0])
    par = {"b": b.tolist(), "nu": max(nu, 2.5), "nu_fitted": nu, "week": week.tolist(), "mean_r2": float(nxt.mean()), "rows": len(har)}
    return par | {"b_real": b.tolist(), "past_share": kept, **match(par, kept)}


# With iid shocks bipower variance keeps less of the variance than in the data, where bursts last hours. The slopes are
# scaled together until the past explains the same share of the mean variance, given what each window keeps when the
# variance is constant; the constant then gives back the same mean.
def match(par: dict, share: float) -> dict:
    b = np.array(par["b"])
    s = simulate({**par, "b": [F3.H * par["mean_r2"], 0.0, 0.0, 0.0]}, 1_000_000, np.random.default_rng(7))
    a, r2 = pd.Series(np.abs(s["r"])), pd.Series(s["r"] ** 2)
    keep = np.array([np.minimum(r2.rolling(w).mean(), (a * a.shift(1)).rolling(w).mean() * BV).mean() for w in WINDOWS]) / par["mean_r2"]
    b[1:] *= share / float(b[1:] @ keep)
    b[0] = (1 - share) * F3.H * par["mean_r2"]
    return {"b": b.tolist(), "bipower_keeps": keep.tolist()}


def how(t: pd.DatetimeIndex) -> np.ndarray:
    return np.asarray(t.dayofweek * 24 + t.hour)


# Continuous variance over each window as in the judge: the smaller of realized and bipower variance.
def simulate(par: dict, n: int, g: np.random.Generator, week=None, load: float = 0.0, feed: bool = True) -> dict:
    m, nu = n + BURN, par["nu"]
    e = g.standard_t(nu, m) * np.sqrt((nu - 2) / nu) * np.exp(NOISE_SD * g.normal(size=m) / 2 - NOISE_SD ** 2 / 4)
    phi = 0.5 ** (1 / HALF_LIFE)
    z = ar1(g, m, phi)
    s = np.ones(m) if week is None else np.asarray(week)[(np.arange(m) - BURN) % 168]
    tilt = np.ones(m)
    tilt[1:] = np.exp(load * z[:-1] - load ** 2 / 2)                    # known one hour before the return it scales
    shock, b = (e * np.sqrt(s * (tilt if feed else 1.0))).tolist(), par["b"]
    mu, cap = par["mean_r2"], CAP * par["mean_r2"]
    q, ab, r, sd, hits = [mu] * m, [mu / BV] * m, [0.0] * m, [0.0] * m, 0
    sums = [[w * mu, w * mu / BV, w] for w in WINDOWS]
    last = mu ** 0.5
    for i in range(m):
        v = b[0]
        for c, (rv, bv, w) in zip(b[1:], sums):
            v += c * min(rv, bv * BV) * F3.H / w
        v /= F3.H
        if v > cap:
            v, hits = cap, hits + 1
        sd[i] = v ** 0.5
        x = sd[i] * shock[i]
        r[i], q[i], ab[i] = x, x * x, abs(x) * last
        last = abs(x)
        for u in sums:
            j = i - u[2]
            u[0] += q[i] - (q[j] if j >= 0 else mu)
            u[1] += ab[i] - (ab[j] if j >= 0 else mu / BV)
    r = np.asarray(r) * (1.0 if feed else np.sqrt(tilt))
    return {"r": r[BURN:], "z": z[BURN:], "sd": np.asarray(sd[BURN:]), "cap_hits": hits}


def ar1(g: np.random.Generator, n: int, phi: float) -> np.ndarray:
    from scipy.signal import lfilter                                    # noqa: PLC0415
    return lfilter([np.sqrt(1 - phi ** 2)], [1, -phi], g.normal(size=n), zi=[phi * g.normal()])[0]


# ---- one replication --------------------------------------------------------------------------------

# Same rows, lags and refits as base_frame of the judge, without the market features.
def frame(sim: dict, g: np.random.Generator) -> pd.DataFrame:
    n = len(sim["r"])
    raw = pd.DataFrame({"open_time": pd.date_range(START, periods=n, freq="h", tz="UTC"), "close": 1e4 * np.exp(np.cumsum(sim["r"]))})
    har = F3.build_har_cj_frame(raw, F3.H, 24)
    at = pd.DatetimeIndex(raw["open_time"]).tz_localize(None)
    x = TB.rv_features(pd.Series(raw["close"].values, index=at)).join(har[F3.HAR_C_COLS])
    phi = 0.5 ** (1 / HALF_LIFE)
    for i in range(N_BASE + N_MORE):
        x[f"{'n' if i < N_BASE else 'm'}{i}"] = g.normal(size=n) if i % 2 else ar1(g, n, phi)
    x["z"] = sim["z"]
    x = x.shift(1)
    lag = C1.lagged(har)
    t = har.index[(har.index >= har.index[0] + pd.Timedelta(days=W.WARMUP_D)) & (har.index < W.SPAN[1])]
    d = x.loc[t].astype(np.float32).assign(y=har.loc[t, "y"], wls=np.nan, wls_lag=W.refit(lag, t, F3.HAR_C_COLS))
    ev = t[t >= W.SPAN[0]]
    d.loc[ev, "wls"] = W.refit(har, ev, F3.HAR_C_COLS)
    d["on_floor"] = d["wls_lag"] <= P.har_floor(lag, t) + 1e-9
    return d


def arm_cols(d: pd.DataFrame, arm: str) -> list:
    level = [f"lrv_{k}" for k in TB.RV_H] + F3.HAR_C_COLS
    n, m = [c for c in d if c[0] == "n" and c[1:].isdigit()], [c for c in d if c[0] == "m" and c[1:].isdigit()]
    return level + n + {"base": [], "more": m, "sig": ["z"]}[arm]


def forecasts(d: pd.DataFrame, arms) -> pd.DataFrame:
    parts = {a: [] for a in arms}
    for o in W.ORIGINS:
        a, b = W.train_rows(d, o), W.eval_rows(d, o)
        r = np.exp(d.loc[a, "y"] - d.loc[a, "wls_lag"]).values
        for k in arms:
            c = arm_cols(d, k)
            p, _ = P.trees(d.loc[a, c].values, r, a, {"out": d.loc[b, c].values})
            parts[k].append(pd.DataFrame(p["out"].T + d.loc[b, "wls_lag"].values[:, None], index=b, columns=[f"{k}_{i}" for i in range(TB.SEEDS)]))
    t = d.index[d.index >= W.SPAN[0]]
    f = d.loc[t, ["y", "wls", "wls_lag"]].join([pd.concat(v) for v in parts.values()])
    return f.assign(naive=d.loc[t, "lrv_24"] + np.log(F3.H))


def replicate(job: tuple) -> dict:
    scenario, seed = job
    path = HOME / "reps" / f"{scenario}_{seed:04d}.parquet"
    if path.exists():
        return {"seconds": 0.0}
    t0, par = time.time(), params()
    g = np.random.default_rng([SCENARIOS.index(scenario), seed])
    n = len(pd.date_range(START, W.SPAN[1], freq="h", inclusive="left")) + F3.H + 1
    load = {"plant": "load", "steady": "load_steady"}.get(scenario)
    sim = simulate(par, n, g, par["week"] if scenario == "week" else None, par[load] if load else 0.0, scenario != "steady")
    arms = sorted({k for fam in PAIRS[scenario].values() for p in fam.values() for k in p if k != "wls"})
    f = forecasts(frame(sim, g), arms).assign(cap_hits=sim["cap_hits"])
    path.parent.mkdir(parents=True, exist_ok=True)
    f.to_parquet(path.with_suffix(".tmp"))
    path.with_suffix(".tmp").replace(path)
    return {"seconds": round(time.time() - t0, 1)}


# The judge on one stored replication. One-sided p of each test, plus the outcome the judge itself declares.
def judged(job: tuple) -> dict:
    from scipy import stats                                             # noqa: PLC0415
    scenario, seed = job
    f = pd.read_parquet(HOME / "reps" / f"{scenario}_{seed:04d}.parquet")
    try:
        j = W.judge(f.drop(columns="cap_hits"), PAIRS[scenario])
    except F3.NoConclusion as e:
        return {"no_conclusion": str(e)}
    out = {"cap_hits": int(f["cap_hits"].iloc[0])}
    for h, v in (j["A"] | j["B"]).items():
        t = {"hac_30": v["t_hac_30"], "hac_120": v["t_hac_120"], "ewc": v["t"]}
        out[h] = {"ratio": v["ratio"], "qlike_a": v["qlike_a"], "qlike_b": v["qlike_b"], "outcome": v["outcome"], "t": t,
                  "p": {k: float(stats.t.cdf(x, df=W.COSINES if k == "ewc" else v["n"] - 1)) for k, x in t.items()}}
    return out


def params() -> dict:
    return json.loads((HOME / "params.json").read_text(encoding="utf-8"))


# ---- truth on a long sample -------------------------------------------------------------------------

# Loss ratio against HAR-C with nearly unlimited data: what the trees could reach in each scenario. Half the sample
# fits both models once, the other half scores them. HAR-C sees one bar more than the trees, as in the judge.
def long_ratio(par: dict, scenario: str, load: float, seed: int = 0) -> dict:
    from sklearn.ensemble import HistGradientBoostingRegressor          # noqa: PLC0415
    g = np.random.default_rng([99, seed])
    s = simulate(par, TRUTH_H, g, par["week"] if scenario == "week" else None, load, scenario != "steady")
    raw = pd.DataFrame({"open_time": pd.date_range("1980-01-01", periods=TRUTH_H, freq="h", tz="UTC"), "close": np.exp(np.cumsum(s["r"]))})
    har = F3.build_har_cj_frame(raw, F3.H, 24)
    x = TB.rv_features(pd.Series(raw["close"].values, index=pd.DatetimeIndex(raw["open_time"]).tz_localize(None))).join(har[F3.HAR_C_COLS])
    x["z"] = s["z"]
    x = x.shift(1).reindex(har.index)
    ok = x.notna().all(axis=1)
    x, har = x[ok], har[ok]
    a, b = np.arange(len(x)) < len(x) // 2, np.arange(len(x)) >= len(x) // 2 + 800
    lx, y = np.column_stack([np.ones(len(har)), har[F3.HAR_C_COLS]]), har["y"].values
    vx, k = np.exp(lx), np.exp(-(lx @ np.linalg.lstsq(lx[a], y[a], rcond=None)[0]))
    vx[:, 0] = 1.0
    h = np.log(np.maximum(vx @ np.linalg.lstsq(vx[a] * k[a, None], np.exp(y[a]) * k[a], rcond=None)[0], np.exp(y[a]).min()))
    out = {}
    for name, cols in (("levels", [c for c in x if c != "z"]), ("levels_z", list(x))):
        m = HistGradientBoostingRegressor(**{**TB.KW, "loss": "gamma"}, max_iter=TB.MAX_ITER, random_state=0).fit(x.loc[a, cols].values, np.exp(y[a] - h[a]))
        out[name] = float(F3.qlike_series(np.exp(y[b]), np.exp(h[b]) * m.predict(x.loc[b, cols].values)).mean() / F3.qlike_series(np.exp(y[b]), np.exp(h[b])).mean())
        if load == 0.0:
            break
    return out | {"har_qlike": float(F3.qlike_series(np.exp(y[b]), np.exp(h[b])).mean()), "cap_hits": s["cap_hits"]}


# Loading that gives the wanted mean ratio, by interpolation. A target outside the grid stops the run.
def loading(target: float, got: dict) -> float:
    v = sorted(got, reverse=True)
    m = [float(np.mean(got[k])) for k in v]
    if not m[0] <= target <= m[-1] or np.any(np.diff(m) <= 0):
        raise SystemExit(f"target {target} not bracketed: {dict(zip(v, m))}")
    return round(float(np.interp(target, m, v)), 3)


# Mean ratio of three long samples for each loading. Simulated data only.
def truth() -> dict:
    par, grid = params(), (0.15, 0.25, 0.35)
    wide = (0.6, 0.9, 1.2, 1.6)                                         # HAR-C absorbs most of a slow input: stronger loadings
    jobs = [("flat", 0.0, i) for i in range(3)] + [("week", 0.0, i) for i in range(3)] + [("plant", v, i) for v in grid for i in range(3)]
    jobs += [("steady", v, i) for v in wide for i in range(3)]
    with ProcessPoolExecutor(3) as ex:
        out = list(ex.map(long_ratio, [par] * len(jobs), *zip(*jobs)))
    pick = lambda k, v, c: [round(r[c], 4) for j, r in zip(jobs, out) if j[:2] == (k, v)]      # noqa: E731
    got = {v: pick("plant", v, "levels_z") for v in grid}
    par["load"] = loading(TARGET_RATIO, got)
    more = {v: pick("steady", v, "levels_z") for v in wide}
    par["load_steady"] = loading(STEADY_RATIO, more)
    (HOME / "params.json").write_text(json.dumps(par), encoding="utf-8")
    return {"steady": more, "load_steady": par["load_steady"], "flat": pick("flat", 0.0, "levels"), "week": pick("week", 0.0, "levels"), "plant": got, "load": par["load"],
            "har_qlike_flat": pick("flat", 0.0, "har_qlike")}


# ---- the test alone ---------------------------------------------------------------------------------

# HAR-C fitted once before the evaluated span, then two independent errors with the same law added to its log.
def swap_task(seed: int) -> dict:
    par, g = params(), np.random.default_rng([50, seed])
    n = len(pd.date_range(START, W.SPAN[1], freq="h", inclusive="left")) + F3.H + 1
    raw = pd.DataFrame({"open_time": pd.date_range(START, periods=n, freq="h", tz="UTC"), "close": np.exp(np.cumsum(simulate(par, n, g)["r"]))})
    har = F3.build_har_cj_frame(raw, F3.H, 24)
    y, vx = har["y"].values, np.column_stack([np.ones(len(har)), np.exp(har[F3.HAR_C_COLS].values)])
    a, b = har.index < pd.Timestamp(W.SPAN[0]) - pd.Timedelta(hours=C1.REALIZED_H), np.asarray((har.index >= W.SPAN[0]) & (har.index < W.SPAN[1]))
    k = 1 / (vx[a] @ np.linalg.lstsq(vx[a], np.exp(y[a]), rcond=None)[0]).clip(np.exp(y[a]).min())
    h = np.log(np.maximum(vx[b] @ np.linalg.lstsq(vx[a] * k[:, None], np.exp(y[a]) * k, rcond=None)[0], np.exp(y[a]).min()))
    out = {}
    for hl in SWAP_HALF_LIVES:
        e = [h + SWAP_SD * ar1(g, len(h), 0.5 ** (1 / hl)) for _ in range(2)]
        la, lb = (F3.qlike_series(np.exp(y[b]), np.exp(v)) for v in e)
        t = {f"hac_{q}": F3.diebold_mariano(la, lb, h=F3.H, lag=q)["dm_hln"] for q in (30, 120)}
        f = pd.DataFrame({"y": y[b], "a": e[0], "b": e[1]}, index=har.index[b])
        out[str(hl)] = t | {"ewc": W.compare(f, "a", "b", f.index)["t"]}
    return out


def swap(workers: int) -> dict:
    with ProcessPoolExecutor(workers) as ex:
        rows = list(ex.map(swap_task, range(SWAP_REPS), chunksize=10))
    t = {(hl, k): np.array([r[str(hl)][k] for r in rows]) for hl in SWAP_HALF_LIVES for k in TESTS}
    return {f"half_life_{hl}": {k: {str(q): rate(t[hl, k] < critical(k, q)) for q in LEVELS} | {"sd_of_t": float(t[hl, k].std(ddof=1))} for k in TESTS}
            for hl in SWAP_HALF_LIVES}


# ---- counts -----------------------------------------------------------------------------------------

def interval(k: int, n: int) -> list:
    from scipy import stats                                             # noqa: PLC0415
    return [float(stats.beta.ppf(.025, k, n - k + 1)) if k else 0.0, float(stats.beta.ppf(.975, k + 1, n - k)) if k < n else 1.0]


def rate(x) -> dict:
    x = np.asarray(x, dtype=bool)
    return {"k": int(x.sum()), "n": len(x), "rate": float(x.mean()), "ci95": interval(int(x.sum()), len(x))}


def critical(test: str, level: float) -> float:
    from scipy import stats                                             # noqa: PLC0415
    return float(stats.t.ppf(level, df=W.COSINES if test == "ewc" else 26_000))


# Rejections of a loss gap whose mean is exactly zero: each gap is centred on the mean of the other replications.
def centred(gap: np.ndarray, se: np.ndarray, test: str) -> dict:
    n = len(gap)
    z = (gap - (gap.sum() - gap) / (n - 1)) / (se * np.sqrt(n / (n - 1)))
    return {str(q): rate(z < critical(test, q)) for q in LEVELS} | {"sd_of_t": float(z.std(ddof=1))}


def count(rows: list, h: str) -> dict:
    v = [r[h] for r in rows]
    a = {k: np.array([x[k] for x in v]) for k in ("ratio", "qlike_a", "qlike_b")}
    gap, ok, out = a["qlike_a"] - a["qlike_b"], a["ratio"] <= W.MATERIAL[h], {}
    for k in TESTS:
        p, t = np.array([x["p"][k] for x in v]), np.array([x["t"][k] for x in v])
        out[k] = {"pass": {str(q): rate((p <= q) & ok) for q in LEVELS}, "p_only": {str(q): rate(p <= q) for q in LEVELS}, "centred": centred(gap, gap / t, k)}
    return {"ratio_mean": float(a["ratio"].mean()), "ratio_q05_q50_q95": np.quantile(a["ratio"], (.05, .5, .95)).round(4).tolist(),
            "ratio_of_means": float(a["qlike_a"].mean() / a["qlike_b"].mean()), "material": rate(ok), "judge_outcome": rate([x["outcome"] == "PASS" for x in v]), **out}


def summary(workers: int) -> dict:
    jobs = [(s, i) for s in SCENARIOS for i in range(REPS[s])]
    if missing := [j for j in jobs if not (HOME / "reps" / f"{j[0]}_{j[1]:04d}.parquet").exists()]:
        raise SystemExit(f"{len(missing)} replications missing")
    with ProcessPoolExecutor(workers) as ex:
        res = dict(zip(jobs, ex.map(judged, jobs)))
    good = {s: [r for (k, _), r in res.items() if k == s and "A1" in r] for s in SCENARIOS}
    out = {"judge_sha256": hashlib.sha256(JUDGE.read_bytes()).hexdigest(), "material": {h: W.MATERIAL[h] for h in ("A1", "B1")}, "reps": REPS,
           "control_failed": {s: REPS[s] - len(v) for s, v in good.items()}, "runs_at_cap": {s: sum(r["cap_hits"] > 0 for r in v) for s, v in good.items()}}
    good["null_pooled"] = good["flat"] + good["week"]                    # pooling decided before any count
    return out | {s: {h: count(v, h) for h in ("A1", "B1")} for s, v in good.items()}


def main() -> int:
    ap = argparse.ArgumentParser(description="NULL1: size and power of the WF22 protocol on simulated data")
    ap.add_argument("stage", choices=("estimate", "truth", "time", "run", "swap", "report"))
    ap.add_argument("--scenario", choices=SCENARIOS)
    ap.add_argument("--workers", type=int, choices=(1, 2, 3), default=3)
    a = ap.parse_args()
    HOME.mkdir(parents=True, exist_ok=True)
    if a.stage == "estimate":
        res = estimate(C1.read_candles("data/raw_candles.parquet"))
        (HOME / "params.json").write_text(json.dumps(res), encoding="utf-8")
        res = {k: v for k, v in res.items() if k != "week"}
    elif a.stage == "truth":
        res = truth()
        (HOME / "truth.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    elif a.stage == "swap":
        res = swap(a.workers)
        (HOME / "swap.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    elif a.stage == "time":                                             # a seed outside the counts, and no result shown
        res = {"seconds": replicate((a.scenario or "flat", 9999))["seconds"]}
    elif a.stage == "run":
        jobs = [(s, i) for i in range(max(REPS.values())) for s in ([a.scenario] if a.scenario else SCENARIOS) if i < REPS[s]]
        with ProcessPoolExecutor(a.workers) as ex:
            for i, r in enumerate(ex.map(replicate, jobs)):
                print(f"{i + 1}/{len(jobs)} {jobs[i][0]} {r['seconds']} s", flush=True)
        return 0
    else:
        res = summary(a.workers)
        (HOME / "report.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    for _st in (sys.stdout, sys.stderr):
        _st.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
