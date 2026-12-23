# CROSS22 (pre-reg in STATUS.md): does the tree recipe beat the daily WLS HAR-C on assets whose variance is
# not the common crypto shock? Quarterly walk-forward, labels of 2022-2024, one reading, one hypothesis.
#   H1      one tree model over eight coins quoted in BTC, against each pair's own HAR-C
#   tokens  a euro and a gold token, trees of their own: described, never judged. Their period was cut after
#           looking at their largest moves, and a gain there may be the weekly calendar alone
# Statistic: gap of QLIKE averaged over the assets hour by hour, long-run variance from 50 cosine transforms
# as in wf22_judge.py, seed variance added. Bartlett weights at lag 30 and 120 are reported, they decide nothing.
#   download | screen | prepare | rehearse | fit | read
# `rehearse` runs fit and judge on the real inputs with INVENTED targets: it measures time and never sees an outcome.
import argparse
import importlib.util
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
_s = importlib.util.spec_from_file_location("wf22_judge", Path(__file__).with_name("wf22_judge.py"))
W = importlib.util.module_from_spec(_s)
_s.loader.exec_module(W)
P, C1, TB, F3 = W.P, W.C1, W.TB, W.F3

# The sixteen BTC-quoted pairs most traded in 2021, in order of quote volume; base neither stable nor wrapped BTC.
CANDIDATES = ("ETHBTC", "BNBBTC", "DOGEBTC", "ADABTC", "XRPBTC", "DOTBTC", "LTCBTC", "SOLBTC", "LINKBTC", "MATICBTC", "LUNABTC",
              "VETBTC", "BCHBTC", "CHZBTC", "EOSBTC", "XLMBTC")
# Rules on 2021 only. A price step below 3% of the hourly volatility stays below 20% if the price then falls
# threefold and volatility halves, i.e. rounding stays under 1% of the variance (step^2 / 6).
SCREEN, LISTED, MAX_TICK, MAX_IDLE, MAX_HOLE_H, N_PAIRS = ("2021-01-01", "2022-01-01"), "2020-10-01", 0.03, 0.001, 48, 8
PAIRS = ("ETHBTC", "BNBBTC", "ADABTC", "DOTBTC", "LTCBTC", "SOLBTC", "LINKBTC", "MATICBTC")
TOKENS = ("EURUSDT", "PAXGUSDT")
END = pd.Timestamp("2025-01-03", tz="UTC")                              # the last label needs bars up to 2025-01-02 05:00
SATOSHI = 1e8                                                           # the feature code adds 1e-9 to price ranges: too much for a price in BTC
DROPPED = ("funding_rate", "momentum_x_funding", "round_level_dist")    # no funding here, and the round levels are BTC's in dollars
CALENDAR = ("hour_", "dow_", "month_", "session_asia", "session_london", "session_ny", "session_overlap")
MIN_FIT_D = 90                                                          # rows before the 12 months that count the trees
# From the first quarter in which both tokens satisfy it to the last before 2024, when two dislocations of the tokens
# (euro 3.8% and 3.6% on 2024-03-05, gold 18% and 15% on 2024-04-13, in one hour) would outweigh every other label.
TOKEN_SPAN = ("2022-07-01", "2024-01-01")
# group: assets, period, assets needed in an hour, assets on which HAR-C must beat the last day's variance
GROUPS = {"H1": (PAIRS, W.SPAN, 7, 7), "tokens": (TOKENS, TOKEN_SPAN, 2, 2)}
MATERIAL, ALPHA, MIN_COVERAGE, MAX_FLOOR = 0.95, 0.05, 0.90, 0.001
PROCS = 1                                                               # each refit takes 4 threads and up to 2.5 GB
HOME, OUT = Path("data/wf22/cross"), Path("results/vols")


def report(stage: str) -> Path:
    return OUT / f"cross22_{stage}.json"


# ---- data -------------------------------------------------------------------------------------------

def fetch(sym: str) -> str:
    from quantsys import data as qd                                     # noqa: PLC0415
    p = HOME / f"{sym}_candles.parquet"
    if not p.exists():
        raw = qd._sanitize(qd._raw_to_df(P.pages(f"{qd.BINANCE_REST}/klines", sym, lambda x: x[0], {"interval": "1h"})), "1h")
        raw[raw["open_time"] < END].to_parquet(p.with_suffix(".tmp"), index=False)
        os.replace(p.with_suffix(".tmp"), p)
    a = pd.read_parquet(p, columns=["open_time"])["open_time"]
    return f"{len(a)} candles {a.min()} -> {a.max()}, longest hole {a.diff().max()}"


def download() -> dict:
    HOME.mkdir(parents=True, exist_ok=True)
    P.RESERVED = END                                                    # nothing later is even requested
    with ThreadPoolExecutor(4) as ex:
        return dict(zip((*CANDIDATES, *TOKENS), ex.map(fetch, (*CANDIDATES, *TOKENS))))


# Price step in force in the last month: the greatest common divisor of its prices.
def tick(raw: pd.DataFrame) -> float:
    last = raw[raw["open_time"] >= raw["open_time"].max() - pd.Timedelta(days=30)]
    return float(np.gcd.reduce(np.rint(last[["open", "high", "low", "close"]].values.astype(float) * SATOSHI).astype(np.int64).ravel())) / SATOSHI


def screen_one(raw: pd.DataFrame) -> dict:
    y = raw[(raw["open_time"] >= pd.Timestamp(SCREEN[0], tz="UTC")) & (raw["open_time"] < pd.Timestamp(SCREEN[1], tz="UTC"))]
    r = np.log(y["close"] / y["close"].shift(1))
    out = {"first": str(raw["open_time"].iloc[0]), "tick_over_vol": tick(y) / float(y["close"].median() * np.sqrt((r ** 2).mean())),
           "hours_without_trades": float((y["trades"] == 0).mean()), "zero_returns": float((r == 0).mean()),
           "longest_hole_h": float(y["open_time"].diff().max() / pd.Timedelta(hours=1))}
    ok = raw["open_time"].iloc[0] < pd.Timestamp(LISTED, tz="UTC") and out["tick_over_vol"] <= MAX_TICK
    return out | {"kept": bool(ok and out["hours_without_trades"] <= MAX_IDLE and out["longest_hole_h"] <= MAX_HOLE_H)}


def screen() -> dict:
    res = {s: screen_one(C1.read_candles(HOME / f"{s}_candles.parquet")) for s in CANDIDATES}
    kept = tuple(s for s in CANDIDATES if res[s]["kept"])[:N_PAIRS]
    if kept != PAIRS:
        raise SystemExit(f"the rule returns {kept}")
    return {"verdict": "SCREENED", "pairs": kept, "by_pair": res}


def frame(raw: pd.DataFrame, btc_quoted: bool, lay: dict) -> pd.DataFrame:
    if raw["open_time"].diff().max() > pd.Timedelta(hours=MAX_HOLE_H):  # another asset may hide behind the same ticker
        raise SystemExit("a hole longer than 48 hours")
    if btc_quoted:
        raw = raw.assign(**{c: raw[c].astype(float) * SATOSHI for c in ("open", "high", "low", "close", "quote_vol", "taker_buy_quote_vol")})
    none = pd.DataFrame({"open_time": pd.to_datetime(["2018-01-01"], utc=True), "funding_rate": [0.0]})
    d = W.base_frame(raw, none, lay)
    r = np.log(raw["close"].astype(float) / raw["close"].astype(float).shift(1)).set_axis(raw["open_time"].dt.tz_localize(None))
    if d[W.input_cols(d)].isna().any(axis=None):                        # an input missing in some years would tell the trees the date
        raise SystemExit("missing inputs")
    if ((r ** 2).rolling(F3.H).sum() == 0).any():                       # its log would distort HAR-C, trees and QLIKE alike
        raise SystemExit("a 30-hour window without a single price change")
    d["moves"] = (r != 0).rolling(F3.H).sum().shift(-F3.H).reindex(d.index).astype(np.float32)     # reported, never an input
    return d.drop(columns=[c for c in d if c.startswith(DROPPED)])


def inputs_of(d: pd.DataFrame) -> list:
    return [c for c in W.input_cols(d) if c != "moves"]


def prepare_one(sym: str) -> dict:
    lay = json.loads((C1.FROZEN / "layout.json").read_text(encoding="utf-8"))
    d = frame(C1.read_candles(HOME / f"{sym}_candles.parquet"), sym in PAIRS, lay)
    d.to_parquet(HOME / f"{sym}_inputs.parquet")
    span = GROUPS["H1" if sym in PAIRS else "tokens"][1]
    e, full = d[(d.index >= span[0]) & (d.index < span[1])], len(pd.date_range(*span, freq="h", inclusive="left"))
    return {"first": str(d.index[0]), "labels": len(d), "inputs": len(inputs_of(d)), "coverage": len(e) / full,
            "coverage_by_year": {str(y): float((d.index.year == y).sum() / (8784 if y % 4 == 0 else 8760)) for y in range(2020, 2025)},
            "on_floor_train": int(d.loc[: span[0], "on_floor"].sum()), "on_floor_eval": float(e["on_floor"].mean()),
            "labels_under_10_moves": int((e["moves"] < 10).sum())}


def prepare() -> dict:
    with ProcessPoolExecutor(2) as ex:
        return dict(zip((*PAIRS, *TOKENS), ex.map(prepare_one, (*PAIRS, *TOKENS))))


# ---- forecasts --------------------------------------------------------------------------------------

# With `fake` the target is invented (HAR-C, a function of two inputs, noise overlapping for 30 hours) before anything can use it.
def load(sym: str, fake: bool = False) -> pd.DataFrame:
    d = pd.read_parquet(HOME / f"{sym}_inputs.parquet")
    if fake:
        e = np.random.default_rng(sum(map(ord, sym))).normal(0, 0.6 * F3.H ** 0.5, len(d) + F3.H - 1)
        d["y"] = d["wls_lag"] + 0.3 * np.tanh(d["lrv_24"] - d["lrv_720"]) + np.convolve(e, np.ones(F3.H) / F3.H, "valid")
    return d


# One scale for all pairs, learned before the refit: logs of variance lose their median, the other inputs also
# their interquartile range. Calendar columns are already common.
def align(d: pd.DataFrame, train: pd.DatetimeIndex) -> np.ndarray:
    cols = inputs_of(d)
    q1, med, q3 = np.percentile(d.loc[train, cols].values, [25, 50, 75], axis=0)
    level = np.array([c.startswith(("lrv_", "xc_")) for c in cols])
    fixed = np.array([c.startswith(CALENDAR) for c in cols])
    scale = np.where(level | fixed | (q3 <= q1), 1.0, q3 - q1)
    return ((d[cols].values - np.where(fixed, 0.0, med)) / scale).astype(np.float32)


# HAR-C, with the information of the trees, times the mean error of each hour of the week, from the same training rows: says how much of a gain is
# only the calendar, which matters for assets whose main market closes at the weekend.
def calendar_har(d: pd.DataFrame, a: pd.DatetimeIndex, b: pd.DatetimeIndex) -> np.ndarray:
    cell = lambda t: t.dayofweek * 24 + t.hour                           # noqa: E731
    m = np.exp(d.loc[a, "y"] - d.loc[a, "wls_lag"]).groupby(cell(a)).mean()
    return d.loc[b, "wls_lag"].values + np.log(m.reindex(cell(b)).values)


def enough(a: pd.DatetimeIndex, origin: pd.Timestamp) -> bool:
    return len(a) > 0 and a[0] + pd.Timedelta(days=MIN_FIT_D, hours=TB.EMBARGO_H) <= origin - pd.DateOffset(months=TB.HOLD_M)


# One refit: the common model on all pairs ("pool") or a token on its own rows.
def fit_task(job: tuple) -> tuple[tuple, dict, int, int, float]:
    who, origin, fake = job
    X, r, t, outs, base = [], [], [], {}, {}
    for s in PAIRS if who == "pool" else (who,):
        d = load(s, fake)
        a, b = W.train_rows(d, origin), W.eval_rows(d, origin)
        x = align(d, a) if who == "pool" else d[inputs_of(d)].values.astype(np.float32)
        X.append(x[d.index.get_indexer(a)]), r.append(np.exp(d.loc[a, "y"] - d.loc[a, "wls_lag"]).values), t.append(a.values)
        if len(b):
            outs[s], base[s] = x[d.index.get_indexer(b)], d.loc[b, ["wls_lag"]].assign(cal=calendar_har(d, a, b))
    t0, X = time.monotonic(), np.concatenate(X)                         # one copy: a pooled refit needs about 2 GB
    p, n = P.trees(X, np.concatenate(r), pd.DatetimeIndex(np.concatenate(t)), outs)
    f = {s: base[s][["cal"]].join(pd.DataFrame(v.T + base[s][["wls_lag"]].values, index=base[s].index, columns=[f"ml_{i}" for i in range(TB.SEEDS)])) for s, v in p.items()}
    print(f"{who} {origin:%Y-%m}: {sum(map(len, r))} rows, {n} trees, {time.monotonic() - t0:.0f} s", file=sys.stderr, flush=True)
    return job, f, n, sum(map(len, r)), time.monotonic() - t0


def run(fake: bool = False) -> tuple[pd.DataFrame, dict]:
    jobs = [(s, o, fake) for s in TOKENS for o in W.ORIGINS if o >= pd.Timestamp(TOKEN_SPAN[0])]
    if not all(enough(W.train_rows(load(s, fake), o), o) for s, o, _ in jobs):
        raise SystemExit("a token has too little history at its first refit")
    os.environ["OMP_NUM_THREADS"] = "4"                                 # read by the children when they start
    parts, info = {}, {}
    with ProcessPoolExecutor(PROCS) as ex:                              # longest refits first
        for (who, o, _), f, n, rows, sec in ex.map(fit_task, [("pool", o, fake) for o in W.ORIGINS[::-1]] + jobs):
            info[f"{who} {o:%Y-%m}"] = {"trees": n, "rows": rows, "seconds": round(sec)}
            for s, v in f.items():
                parts.setdefault(s, []).append(v)
    frames = {}
    for s in (*PAIRS, *TOKENS):
        d, v = load(s, fake), pd.concat(parts[s]).sort_index()
        frames[s] = d.loc[v.index, ["y", "wls", "on_floor", "moves"]].assign(naive=d.loc[v.index, "lrv_24"] + np.log(F3.H)).join(v)
    return pd.concat(frames, names=["asset", "t"]), info


def fit() -> dict:
    f, info = run()
    f.to_parquet(HOME / "forecasts.parquet")
    return {"verdict": "FITTED", "sha256": C1.sha(HOME / "forecasts.parquet"), "refits": info}


def rehearse() -> dict:
    a = time.monotonic()
    f, info = run(fake=True)
    b = time.monotonic()
    res = judge({s: f.loc[s] for s in (*PAIRS, *TOKENS)})
    return {"verdict": "REHEARSED_ON_INVENTED_TARGETS", "outcome": res["verdict"], "coverage": {h: res[h]["coverage"] for h in GROUPS},
            "fit_seconds": round(b - a), "judge_seconds": round(time.monotonic() - b), "refits": info}


# ---- judge ------------------------------------------------------------------------------------------

# Squared standard error of the mean of an autocorrelated series: first COSINES cosine transforms (W.compare).
def long_run(d: np.ndarray) -> float:
    from scipy import fft                                               # noqa: PLC0415
    return float(((fft.dct(d)[1:W.COSINES + 1] / 2) ** 2).mean() * 2 / len(d) ** 2)


# W.compare on the panel: the assets are averaged hour by hour first, so their correlation is inside the error.
def compare(fr: dict, a: str, b: str, t: pd.DatetimeIndex) -> dict:
    from scipy import stats                                             # noqa: PLC0415
    la, lb = P.panel_loss(fr, a, t), P.panel_loss(fr, b, t)
    m = max(len(P.member_cols(next(iter(fr.values())), k)) for k in (a, b))
    seeds = np.array([(P.panel_loss(fr, a, t, i) - P.panel_loss(fr, b, t, i)).mean() for i in range(m)] or [0.0])
    se = float(np.sqrt(long_run(la - lb) + (len(seeds) - 1) / len(seeds) * ((seeds - seeds.mean()) ** 2).sum()))
    z = float((la - lb).mean()) / se if se > 0 else 0.0
    return {"qlike_a": float(la.mean()), "qlike_b": float(lb.mean()), "ratio": float(la.mean() / lb.mean()), "se": se, "t": z,
            "p_one_sided": float(stats.t.cdf(z, df=W.COSINES)), "n": len(t)}


# A failed control says nothing about the hypothesis. The calendar HAR-C tells how to word a PASS: the recipe, or
# only the hour of the week that HAR-C does not know.
def hypothesis(fr: dict, h: str) -> dict:
    assets, span, need, har_wins = GROUPS[h]
    full, every = pd.date_range(*span, freq="h", inclusive="left"), {s: fr[s] for s in assets}
    fr = {s: fr[s][(fr[s].index >= full[0]) & (fr[s].index <= full[-1])] for s in assets}
    present = sum(pd.Series(1, index=f.index).reindex(full, fill_value=0) for f in fr.values())
    t = full[(present >= need).values]
    floor = {s: float(f["on_floor"].mean()) for s, f in fr.items()}
    out = {"coverage": len(t) / len(full), "hours_with_all": int((present == len(assets)).sum()), "floor": floor, "p_one_sided": 1.0}
    if not all(np.isfinite(f.drop(columns=["on_floor", "moves"]).values).all() for f in fr.values()):
        return out | {"failed_control": "missing forecasts"}
    if out["coverage"] < MIN_COVERAGE:
        return out | {"failed_control": "coverage"}
    one = {s: t.intersection(f.index) for s, f in fr.items()}
    out["har_vs_naive"] = {s: compare({s: f}, "wls", "naive", one[s])["ratio"] for s, f in fr.items()}
    if max(floor.values()) > MAX_FLOOR:
        return out | {"failed_control": "HAR-C on its floor"}
    if sum(v < 1 for v in out["har_vs_naive"].values()) < har_wins:
        return out | {"failed_control": "HAR-C does not beat the last day's variance"}
    ratio = lambda a, b, u: {k: compare(fr, a, b, u)[k] for k in ("ratio", "t", "n")}   # noqa: E731
    out |= compare(fr, "ml", "wls", t) | {f"t_hac_{k}": P.compare(fr, "ml", "wls", t, k)["t"] for k in (30, 120)}
    weekend = t.dayofweek >= 5
    logs = pd.DataFrame({s: f["y"] for s, f in fr.items()}).reindex(t)
    c = logs.corr().values
    out["off_gate"] = {"by_asset": {s: {k: compare({s: f}, "ml", "wls", one[s])[k] for k in ("ratio", "t")} for s, f in fr.items()},
                       "calendar_har_vs_har": ratio("cal", "wls", t), "trees_vs_calendar_har": ratio("ml", "cal", t),
                       "by_year": {str(y): ratio("ml", "wls", t[t.year == y]) for y in sorted(set(t.year))},
                       "weekend_labels": ratio("ml", "wls", t[weekend]), "weekday_labels": ratio("ml", "wls", t[~weekend]),
                       "largest_hours": {k: [str(u) for u in t[np.argsort(-P.panel_loss(fr, k, t))[:5]]] for k in ("ml", "wls")},
                       "labels_under_10_moves": {s: int((f["moves"] < 10).sum()) for s, f in fr.items()},
                       "mean_correlation_of_targets": float(c[np.triu_indices(len(c), 1)].mean())}
    after = pd.DatetimeIndex(sorted(set.intersection(*(set(f.index[f.index > full[-1]]) for f in every.values()))))
    if len(after):                                                      # the tokens in 2024, dislocations included
        out["off_gate"]["after_the_period"] = {k: compare(every, "ml", "wls", after)[k] for k in ("ratio", "t", "n")}
    return out


def judge(fr: dict) -> dict:
    res = {h: hypothesis(fr, h) for h in GROUPS}
    r = res["H1"]
    r["outcome"] = "NO_CONCLUSION" if "failed_control" in r else "PASS" if r["p_one_sided"] <= ALPHA and r["ratio"] <= MATERIAL else "NOT_SHOWN"
    if "failed_control" not in r:
        r["beyond_the_calendar"] = r["off_gate"]["trees_vs_calendar_har"]["ratio"] <= MATERIAL
    res["tokens"]["outcome"] = "OFF_GATE"
    return {"verdict": r["outcome"], **res}


# Is the premise true? Same correlation between each pair's target and that of BTC in dollars, off gate.
def with_btc(fr: dict) -> dict:
    y = W.load_base("btc")["y"]
    return {s: float(np.corrcoef(*np.array(f[["y"]].join(y.rename("btc"), how="inner")).T)[0, 1]) for s, f in fr.items()}


def read() -> dict:
    if C1.sha(HOME / "forecasts.parquet") != json.loads(report("fit").read_text(encoding="utf-8"))["sha256"]:
        raise SystemExit("the forecasts are not the ones written by fit")
    x = pd.read_parquet(HOME / "forecasts.parquet")
    fr = {s: x.loc[s] for s in (*PAIRS, *TOKENS)}
    return judge(fr) | {"correlation_of_target_with_btc": with_btc(fr)}


STAGES = {"download": download, "screen": screen, "prepare": prepare, "rehearse": rehearse, "fit": fit, "read": read}


def main() -> int:
    ap = argparse.ArgumentParser(description="CROSS22: the tree recipe on pairs quoted in BTC, a euro and a gold token")
    ap.add_argument("stage", choices=list(STAGES))
    stage = ap.parse_args().stage
    if stage in ("fit", "read") and report(stage).exists():
        raise SystemExit(f"{report(stage)} already exists: the stage is run once")
    res = STAGES[stage]()
    path = report(stage) if stage in ("fit", "read") else HOME / f"{stage}.json"
    path.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    for _st in (sys.stdout, sys.stderr):
        _st.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
