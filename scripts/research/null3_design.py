# NULL3: two design rules for future variance gates, from simulated data only (plan in data/null3/plan.txt).
#   Study B  how many cosine transforms the test can use at each sample length. Null: the swap one of NULL1, two forecasts
#            that are HAR-C plus independent AR(1) errors of the same law. One path serves every length (nested prefixes)
#            and every number of transforms; exchanging the two forecasts flips t, so both tails count.
#            Power: the loss gap shifted by a constant, so its dependence stays the one of the null.
#   Study C  how many years of hourly data the trees need to reach the gain planted by NULL1 (steady), and what estimation
#            costs when there is nothing to find (flat). Nested training sets that end at the same hour, one long scored
#            period after it, and the same number of rows spread over 8 independent series of the same law.
#   time-b | b | b-report | confirm | time-c | c | c-report      with --workers 1 or 2
# Stored chunks and replications are skipped, so every stage can be stopped and restarted.
import argparse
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
_s = importlib.util.spec_from_file_location("null1_size", Path(__file__).with_name("null1_size.py"))
N = importlib.util.module_from_spec(_s)
_s.loader.exec_module(N)
W, P, TB, F3 = N.W, N.P, N.TB, N.F3

HOME = Path("data/null3")
YEAR_H = 8766
# Study B
LENGTHS = (2200, 4400, 6500, 8760, 13000, 17500, 26000, 35000)
NUS = (4, 6, 8, 12, 16, 24, 32, 50, 80, 120)
HALF_LIVES, RULE_HL = (24, 120, 720), (24, 120)                         # the 720 h column is reported, it does not set the rule
FIT_H = 26_304                                                          # HAR-C is fitted once on three years, as in NULL1
PATHS, DRAWS, CHUNK = 3000, 4, 100
SIZE_MAX, LEVELS, RATIOS = 0.065, N.LEVELS, (0.97, 0.95, 0.90)
ORACLE = 1.6449 + 0.8416                                                # shift, in true standard errors, that a known variance detects 80% of the time
CONFIRM_PATHS, CONFIRM_LENGTHS = 2000, (*LENGTHS, 3000, 5400, 10500, 15000, 21000, 30000)
CAP = 24
# Study C
YEARS, POOLED, SERIES = (1.5, 3, 6, 12, 24), (12, 24), 8                # POOLED: total years of rows over SERIES series
EVAL_Y, C_REPS = 10, 24
ORIGIN = pd.Timestamp("2010-01-01")
C_ARM = {"flat": "base", "steady": "sig"}
SHARES, BOOT = (0.5, 0.8), 4000


# ---- study B: the test alone ------------------------------------------------------------------------

# Standard error of the mean of each row for several numbers of transforms: `cosine_test` with one transform for all.
def cosine_se(gap: np.ndarray, nus) -> np.ndarray:
    from scipy import fft                                               # noqa: PLC0415
    n = gap.shape[-1]
    c2 = (fft.dct(gap, axis=-1)[..., 1:max(nus) + 1] / 2) ** 2 * 2 / n
    return np.sqrt(np.cumsum(c2, axis=-1)[..., np.array(nus) - 1] / np.array(nus) / n)


# Realized variance of the next 30 bars and the log forecast of a HAR-C (levels, WLS) fitted once on the first hours.
def har_path(g: np.random.Generator, n: int, par: dict) -> tuple[np.ndarray, np.ndarray]:
    m = FIT_H + n + F3.H + 1
    raw = pd.DataFrame({"open_time": pd.date_range(N.START, periods=m, freq="h", tz="UTC"), "close": np.exp(np.cumsum(N.simulate(par, m, g)["r"]))})
    har = F3.build_har_cj_frame(raw, F3.H, 24)
    y, vx = har["y"].values, np.column_stack([np.ones(len(har)), np.exp(har[F3.HAR_C_COLS].values)])
    at = har.index.get_indexer([pd.Timestamp(N.START) + pd.Timedelta(hours=FIT_H)])[0]
    a, b, low = slice(0, at - N.C1.REALIZED_H), slice(at, at + n), np.exp(y[:at - N.C1.REALIZED_H]).min()
    k = 1 / (vx[a] @ np.linalg.lstsq(vx[a], np.exp(y[a]), rcond=None)[0]).clip(low)
    h = np.maximum(vx[b] @ np.linalg.lstsq(vx[a] * k[:, None], np.exp(y[a]) * k, rcond=None)[0], low)
    if len(h) != n:
        raise SystemExit(f"{len(h)} evaluated hours instead of {n}")
    return np.exp(y[b]), np.log(h)


# One path: mean gap, mean loss and standard errors, shape (half-life, draw, length, 2 + transforms).
def b_task(job: tuple) -> np.ndarray:
    seed, stream, lengths, nus = job
    g = np.random.default_rng([stream, seed])
    rv, h = har_path(g, max(lengths), N.params())
    out = np.zeros((len(HALF_LIVES), DRAWS, len(lengths), 2 + len(nus[0])))
    for i, hl in enumerate(HALF_LIVES):
        e = np.stack([N.ar1(g, len(h), 0.5 ** (1 / hl)) for _ in range(2 * DRAWS)]) * N.SWAP_SD + h
        q = F3.qlike_series(rv, np.exp(e))
        la, lb = q[:DRAWS], q[DRAWS:]
        for j, n in enumerate(lengths):
            d = la[:, :n] - lb[:, :n]
            out[i, :, j] = np.column_stack([d.mean(axis=1), (la[:, :n] + lb[:, :n]).mean(axis=1) / 2, cosine_se(d, nus[j])])
    return out


def b_run(name: str, paths: int, stream: int, lengths, nus, workers: int):
    (HOME / name).mkdir(parents=True, exist_ok=True)
    todo = [c for c in range(0, paths, CHUNK) if not (HOME / name / f"{c:05d}.npy").exists()]
    with ProcessPoolExecutor(workers, initializer=lower_priority) as ex:
        for c in todo:
            t0 = time.time()
            x = np.stack(list(ex.map(b_task, [(s, stream, lengths, nus) for s in range(c, c + CHUNK)])))
            tmp = HOME / name / f"{c:05d}.tmp.npy"
            np.save(tmp, x)
            tmp.replace(HOME / name / f"{c:05d}.npy")
            print(f"{name} {c + CHUNK}/{paths} {time.time() - t0:.0f} s", flush=True)


def b_load(name: str, paths: int) -> np.ndarray:
    files = [HOME / name / f"{c:05d}.npy" for c in range(0, paths, CHUNK)]
    if missing := [f for f in files if not f.exists()]:
        raise SystemExit(f"{len(missing)} chunks missing")
    return np.concatenate([np.load(f) for f in files])


# Frequency of an event with draws and tails averaged inside a path; the path is the unit of the standard error.
def freq(hit: np.ndarray) -> list:
    m = hit.reshape(len(hit), -1).mean(axis=1)
    return [float(m.mean()), float(m.std(ddof=1) / np.sqrt(len(m)))]


# x: (path, half-life, draw, length, 2 + transforms). Both tails: the null is symmetric by construction.
def b_cell(x: np.ndarray, nu: int, col: int) -> dict:
    from scipy import stats                                             # noqa: PLC0415
    gap, se = x[..., 0], x[..., 2 + col]
    both = np.stack([gap, -gap], axis=-1)
    t, s = both / se[..., None], se[..., None]
    out = {"size": {str(q): freq(t < stats.t.ppf(q, nu)) for q in LEVELS}, "power": {}, "power_adj": {}}
    crit, own = stats.t.ppf(0.05, nu), np.quantile(t, 0.05)             # own: critical value that gives 5% exactly
    shift = {str(r): (1 - r) * float(x[..., 1].mean()) for r in RATIOS} | {"oracle80": ORACLE * float(np.sqrt((gap ** 2).mean()))}
    for k, v in shift.items():
        out["power"][k], out["power_adj"][k] = freq((both - v) / s < crit), freq((both - v) / s < own)
    return out | {"true_sd_of_ratio": float(np.sqrt((gap ** 2).mean()) / x[..., 1].mean())}


# Largest number of transforms such that it, and every smaller one, keeps the size at every half-life of the rule.
def limits(cells: dict) -> dict:
    out = {}
    for n in LENGTHS:
        ok = [max(cells[hl, n, nu]["size"]["0.05"][0] for hl in RULE_HL) <= SIZE_MAX for nu in NUS]
        first_bad = ok.index(False) if False in ok else len(NUS)
        out[n] = NUS[first_bad - 1] if first_bad else 0
    return out


# Two forms, the largest constant each can take without passing a limit, then the one that uses more transforms on average.
def fit_rule(lim: dict) -> dict:
    use = {n: v for n, v in lim.items() if v}
    forms = {}
    for name, power in (("linear", 1.0), ("two_thirds", 2 / 3)):
        c = min((v + 1) / n ** power for n, v in use.items() if v < NUS[-1]) * (1 - 1e-9) if any(v < NUS[-1] for v in use.values()) else NUS[-1] / min(use) ** power
        forms[name] = {"c": float(c), "power": power, "nu": {str(n): rule(n, c, power) for n in LENGTHS}}
        forms[name]["mean_log"] = float(np.mean([np.log(forms[name]["nu"][str(n)]) for n in use]))
    return {"form": max(forms, key=lambda k: forms[k]["mean_log"]), "forms": forms}


def rule(n: int, c: float, power: float) -> int:
    return int(np.clip(int(c * n ** power), NUS[0], NUS[-1]))


def b_report() -> dict:
    x = b_load("b", PATHS)
    cells = {(hl, n, nu): b_cell(x[:, i:i + 1, :, j], nu, k) for i, hl in enumerate(HALF_LIVES) for j, n in enumerate(LENGTHS) for k, nu in enumerate(NUS)}
    lim = limits(cells)
    return {"paths": len(x), "draws": DRAWS, "limit": lim, "rule": fit_rule(lim), "mean_loss": float(x[..., 1].mean()),
            "cells": {f"{a}|{b}|{c}": v for (a, b, c), v in cells.items()}}


def chosen() -> dict:
    r = json.loads((HOME / "b_report.json").read_text(encoding="utf-8"))["rule"]
    return r["forms"][r["form"]]


# The chosen function on new paths, at the lengths of the grid and at lengths it has never seen. Next to it the same function
# with a ceiling of CAP transforms, added after reading study B and before these paths existed.
def confirm(workers: int) -> dict:
    f = chosen()
    nus = [(k, min(k, CAP)) for n in CONFIRM_LENGTHS for k in [rule(n, f["c"], f["power"])]]
    b_run("confirm", CONFIRM_PATHS, 52, CONFIRM_LENGTHS, nus, workers)
    x = b_load("confirm", CONFIRM_PATHS)
    return {name: {f"{hl}|{n}": {"nu": nus[j][k], **b_cell(x[:, i:i + 1, :, j], nus[j][k], k)} for i, hl in enumerate(HALF_LIVES) for j, n in enumerate(CONFIRM_LENGTHS)}
            for k, name in enumerate(("rule", "capped"))}


# ---- study C: years of history ----------------------------------------------------------------------

# The frame of NULL1 on its own calendar: training rows before ORIGIN, scored rows after it.
def series(par: dict, scenario: str, g: np.random.Generator, before_h: int, after_h: int) -> pd.DataFrame:
    N.START = str(ORIGIN - pd.Timedelta(hours=before_h))
    W.SPAN = (str(ORIGIN), str(ORIGIN + pd.Timedelta(hours=after_h)))
    s = N.simulate(par, before_h + after_h + F3.H + 1, g, None, par["load_steady"] if scenario == "steady" else 0.0, scenario != "steady")
    return N.frame(s, g).assign(cap_hits=s["cap_hits"])


# Last `years` of training rows before the origin, as the judge would keep them.
def last_rows(d: pd.DataFrame, years: float) -> pd.DatetimeIndex:
    t = W.train_rows(d, ORIGIN)
    return t[t > ORIGIN - pd.Timedelta(hours=int(years * YEAR_H))]


def c_replicate(job: tuple) -> dict:
    scenario, seed, years, pooled, eval_y = job
    path = HOME / "c" / f"{scenario}_{seed:04d}.json"
    if path.exists():
        return {"seconds": 0.0}
    t0, par, g = time.time(), N.params(), np.random.default_rng([70 + list(C_ARM).index(scenario), seed])
    warm = 24 * W.WARMUP_D + 200                                        # rows before it have no frame
    d = series(par, scenario, g, int(max(years) * YEAR_H) + warm, int(eval_y * YEAR_H))
    cols, ev = N.arm_cols(d, C_ARM[scenario]), d.index[d.index >= ORIGIN]
    rv, base, X = np.exp(d.loc[ev, "y"].values), d.loc[ev, "wls_lag"].values, d.loc[ev, cols].values
    out = {"wls": float(F3.qlike_series(rv, np.exp(d.loc[ev, "wls"].values)).mean()), "wls_lag": float(F3.qlike_series(rv, np.exp(base)).mean()),
           "cap_hits": int(d["cap_hits"].iloc[0]), "eval_hours": len(ev), "seconds_frame": round(time.time() - t0, 1)}

    def score(parts: list, name: str):
        a = time.time()
        r = np.concatenate([np.exp(q.loc[t, "y"] - q.loc[t, "wls_lag"]).values for q, t in parts])
        p, trees = P.trees(np.concatenate([q.loc[t, cols].values for q, t in parts]), r, pd.DatetimeIndex(np.concatenate([t.values for _, t in parts])), {"out": X})
        out[name] = {"qlike": float(F3.qlike_series(rv, np.exp(p["out"].mean(axis=0) + base)).mean()), "trees": trees, "rows": len(r), "seconds": round(time.time() - a, 1)}

    for y in years:
        score([(d, last_rows(d, y))], f"own_{y:g}")
    if pooled:
        each = max(pooled) / SERIES                                     # every extra series also has a full HAR-C window behind it
        more = [series(par, scenario, g, int(each * YEAR_H) + 24 * F3.WINDOW_D + 200, 48) for _ in range(SERIES - 1)]
        for y in pooled:
            score([(q, last_rows(q, y / SERIES)) for q in (d, *more)], f"pool_{y:g}")
    path.parent.mkdir(parents=True, exist_ok=True)
    out["seconds"] = round(time.time() - t0, 1)
    path.with_suffix(".tmp").write_text(json.dumps(out), encoding="utf-8")
    path.with_suffix(".tmp").replace(path)
    return out


def mean_ci(v: np.ndarray) -> list:
    from scipy import stats                                             # noqa: PLC0415
    h = float(stats.t.ppf(.975, len(v) - 1) * v.std(ddof=1) / np.sqrt(len(v)))
    return [float(v.mean()), float(v.mean()) - h, float(v.mean()) + h]


# Years at which the mean log ratio first reaches `share` of the log gain `full`, linear in log years. nan: not reached.
def years_for(lr: np.ndarray, share: float, full: float) -> float:
    s, x = lr.mean(axis=0) / full, np.log(YEARS)
    if s[0] >= share:
        return float(YEARS[0])
    for i in range(1, len(s)):
        if s[i] >= share:
            return float(np.exp(x[i - 1] + (share - s[i - 1]) / (s[i] - s[i - 1]) * (x[i] - x[i - 1])))
    return float("nan")


def c_report() -> dict:
    out, g = {}, np.random.default_rng(3)
    names = [f"own_{y:g}" for y in YEARS] + [f"pool_{y:g}" for y in POOLED]
    for s in C_ARM:
        files = [HOME / "c" / f"{s}_{i:04d}.json" for i in range(C_REPS)]
        if missing := [f for f in files if not f.exists()]:
            raise SystemExit(f"{s}: {len(missing)} replications missing")
        rows = [json.loads(f.read_text(encoding="utf-8")) for f in files]
        lr = np.array([[np.log(r[k]["qlike"] / r["wls"]) for k in names] for r in rows])
        res = {k: {"ratio": mean_ci(np.exp(lr[:, i])), "trees": float(np.mean([r[k]["trees"] for r in rows])), "rows": rows[0][k]["rows"]} for i, k in enumerate(names)}
        res |= {"wls_qlike": mean_ci(np.array([r["wls"] for r in rows])), "lag_ratio": mean_ci(np.array([r["wls_lag"] / r["wls"] for r in rows])),
                "runs_at_cap": sum(r["cap_hits"] > 0 for r in rows)}
        i = names.index
        res["pool_minus_own"] = {k: mean_ci(np.exp(lr[:, i(a)] - lr[:, i(b)])) for k, a, b in
                                 (("same_rows_12", "pool_12", "own_12"), ("same_rows_24", "pool_24", "own_24"), ("same_years_1.5", "pool_12", "own_1.5"), ("same_years_3", "pool_24", "own_3"))}
        if s == "steady":
            own = lr[:, :len(YEARS)]
            pick = [g.integers(0, len(own), len(own)) for _ in range(BOOT)]
            for name, full in (("planted", lambda v: np.log(N.STEADY_RATIO)), ("own_24y", lambda v: v[:, -1].mean())):
                res[f"years_{name}"] = {str(q): {"years": years_for(own, q, full(own)), "not_reached": float(np.mean(np.isnan(b))), "ci95": np.quantile(np.nan_to_num(b, nan=np.inf), (.025, .975), method="nearest").tolist()}
                                        for q in SHARES for b in [np.array([years_for(own[p], q, full(own[p])) for p in pick])]}
                res[f"share_{name}"] = {k: float(lr[:, j].mean() / full(own)) for j, k in enumerate(names)}
        out[s] = res
    return out


# ---- stages -----------------------------------------------------------------------------------------

def lower_priority():
    if os.name == "nt":
        import ctypes                                                   # noqa: PLC0415
        k = ctypes.windll.kernel32
        k.GetCurrentProcess.restype = ctypes.c_void_p
        k.SetPriorityClass(ctypes.c_void_p(k.GetCurrentProcess()), 0x4000)      # below normal


def main() -> int:
    ap = argparse.ArgumentParser(description="NULL3: transforms by sample length, years of history for the trees")
    ap.add_argument("stage", choices=("time-b", "b", "b-report", "confirm", "time-c", "c", "c-report"))
    ap.add_argument("--workers", type=int, choices=(1, 2), default=1)
    a = ap.parse_args()
    HOME.mkdir(parents=True, exist_ok=True)
    lower_priority()
    if a.stage.startswith("time"):                                      # a seed outside the counts, and no result shown
        t0 = time.time()
        if a.stage == "time-b":
            b_task((99999, 59, LENGTHS, [NUS] * len(LENGTHS)))
            res = {"seconds": round(time.time() - t0, 2)}
        else:
            r = c_replicate(("steady", 9999, YEARS, POOLED, EVAL_Y))
            res = {"frame": r["seconds_frame"], "all": r["seconds"], **{k: v["seconds"] for k, v in r.items() if isinstance(v, dict)}}
            (HOME / "c" / "steady_9999.json").unlink()
    elif a.stage == "b":
        b_run("b", PATHS, 51, LENGTHS, [NUS] * len(LENGTHS), a.workers)
        return 0
    elif a.stage == "c":
        jobs = [(s, i, YEARS, POOLED, EVAL_Y) for i in range(C_REPS) for s in C_ARM]
        with ProcessPoolExecutor(a.workers, initializer=lower_priority) as ex:
            for j, r in zip(jobs, ex.map(c_replicate, jobs)):
                print(f"{j[0]} {j[1]} {r['seconds']} s", flush=True)
        return 0
    else:
        res = {"b-report": b_report, "confirm": lambda: confirm(a.workers), "c-report": c_report}[a.stage]()
        (HOME / f"{a.stage.replace('-', '_')}.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    for _st in (sys.stdout, sys.stderr):
        _st.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
