# WKND (pre-reg in STATUS.md): do trees beat HAR-C on weekend labels, as CROSS22 showed off gate, on pairs
# nobody has scored and earlier years? Twelve BTC-quoted pairs, labels of 2020-2021, quarterly walk-forward, one reading.
#   H1  trees against the daily WLS HAR-C, Saturday and Sunday labels
#   H2  trees against each of three simple weekend corrections of HAR-C: all of them must lose. Always printed, it counts
#       only if H1 passes
#   H3  HAR-C with its own coefficients on Saturday and on Sunday against HAR-C: a better baseline, no trees
# Error 5% over the three (rule in `decide`): half to H1, which hands it to H2, half to H3. H3 does not wait for H1: in
# the rehearsal the trees hardly learn a pure change of slope. One loss gap per weekend, averaged over pairs and hours, so
# the 30-hour overlap stays inside an observation; long-run variance from NU cosine transforms of the weekly series.
#   download | screen | prepare | size | rehearse | fit | read
# `size` simulates gaps, `rehearse` runs fit and judge on INVENTED targets: neither sees an outcome.
import argparse
import importlib.util
import io
import json
import os
import sys
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
_s = importlib.util.spec_from_file_location("cross22_judge", Path(__file__).with_name("cross22_judge.py"))
C = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C)
W, P, C1, TB, F3 = C.W, C.P, C.C1, C.TB, C.F3

# BTC pairs listed before 2018 whose base was never scored by any gate, in any quotation: the thirty most traded in
# 2019 by median daily volume (the median ignores single pump days). The screen below picks from these.
CANDIDATES = ("EOSBTC", "XMRBTC", "NEOBTC", "WAVESBTC", "XLMBTC", "BATBTC", "ZECBTC", "ICXBTC", "MTLBTC", "DASHBTC", "IOTABTC", "WTCBTC",
              "ENJBTC", "ZRXBTC", "QTUMBTC", "XVGBTC", "VIBBTC", "ARNBTC", "MDABTC", "OMGBTC", "AIONBTC", "ELFBTC", "FUELBTC", "WABIBTC",
              "EVXBTC", "BQXBTC", "KMDBTC", "CMTBTC", "STRATBTC", "TNTBTC")
PAIRS = ("EOSBTC", "XMRBTC", "BATBTC", "ZECBTC", "ICXBTC", "MTLBTC", "DASHBTC", "IOTABTC", "WTCBTC", "ZRXBTC", "QTUMBTC", "ARNBTC")
SPAN = ("2020-01-01", "2022-01-01")
HOME, OUT = Path("data/wknd"), Path("results/vols")
MONTHS = [str(m) for m in pd.period_range("2017-07", "2022-01", freq="M")]
END = pd.Timestamp("2022-01-03", tz="UTC")                              # the last label needs 30 more bars
ARCHIVE = "https://data.binance.vision/data/spot/monthly/klines/{s}/1h/{s}-1h-{m}.zip"

# The functions of CROSS22 with the constants of this gate. Each load of the module is a private copy.
C.HOME, C.PAIRS, C.TOKENS, C.END = HOME, PAIRS, (), END
C.SCREEN, C.LISTED, C.MAX_TICK, C.N_PAIRS = ("2019-01-01", "2020-01-01"), "2018-01-01", 0.05, 12
W.SPAN, W.ORIGINS = SPAN, pd.date_range(*SPAN, freq="QS", inclusive="left")
C.GROUPS = {"H1": (PAIRS, SPAN, 11, 11)}

SIMPLE = ("cal", "hw", "hwp")                                           # hour-of-week error, own weekend slopes, common weekend slopes
MATERIAL, ALPHA, NU = {"H1": 0.95, "H2": 0.97, "H3": 0.97}, 0.05, 8
# Halts of the exchange take 12% of the weekends, known before the reading. MAX_FLOOR: share of the judged pair-hours.
MIN_PAIRS, MIN_HOURS, MIN_COVERAGE, HAR_WINS, MAX_FLOOR = 11, 40, 0.85, 11, 0.001
DATA = {}                                                               # inputs of each pair, real or invented, read by C.fit_task
C.load = lambda s, fake=False: DATA[s]


def report(stage: str) -> Path:
    return OUT / f"wknd_{stage}.json"


# ---- data -------------------------------------------------------------------------------------------

def month(sym: str, m: str) -> pd.DataFrame | None:
    import requests                                                     # noqa: PLC0415
    for k in range(6):
        r = requests.get(ARCHIVE.format(s=sym, m=m), timeout=60)
        if r.status_code == 404:
            return None
        if r.ok:
            z = zipfile.ZipFile(io.BytesIO(r.content))
            return pd.read_csv(z.open(z.namelist()[0]), header=None)
        time.sleep(2 ** k)
    r.raise_for_status()


def fetch(sym: str) -> str:
    from quantsys import data as qd                                     # noqa: PLC0415
    p = HOME / f"{sym}_candles.parquet"
    if not p.exists():
        parts = [x for x in (month(sym, m) for m in MONTHS) if x is not None]
        raw = qd._sanitize(qd._raw_to_df(pd.concat(parts).values.tolist()), "1h")
        raw["open_time"] = raw["open_time"].dt.floor("h")               # after the halt of February 2018, 43 bars open at 28 past
        if not raw["open_time"].is_unique:
            raise SystemExit(f"{sym}: two bars in the same hour")
        raw[raw["open_time"] < END].to_parquet(p.with_suffix(".tmp"), index=False)
        os.replace(p.with_suffix(".tmp"), p)
    a = pd.read_parquet(p, columns=["open_time"])["open_time"]
    return f"{len(a)} candles {a.min()} -> {a.max()}, longest hole {a.diff().max()}"


def download() -> dict:
    HOME.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        return dict(zip(CANDIDATES, ex.map(fetch, CANDIDATES)))


# Everything on 2019 only: median daily volume for the order, CROSS22's rules for the rest.
def screen() -> dict:
    res = {}
    for s in CANDIDATES:
        raw = C1.read_candles(HOME / f"{s}_candles.parquet")
        y = raw[(raw["open_time"] >= pd.Timestamp(C.SCREEN[0], tz="UTC")) & (raw["open_time"] < pd.Timestamp(C.SCREEN[1], tz="UTC"))]
        res[s] = {"median_daily_btc": float(y.groupby(y["open_time"].dt.floor("D"))["quote_vol"].sum().median())} | C.screen_one(raw)
    kept = tuple(s for s in sorted(res, key=lambda s: -res[s]["median_daily_btc"]) if res[s]["kept"])[:C.N_PAIRS]
    return {"verdict": "SCREENED" if kept == PAIRS else f"the rule returns {kept}", "pairs": kept, "by_pair": res}
# One pair: the inputs of CROSS22 (C.frame) and the HAR-C terms of every bar, which the simple corrections refit.
def prepare() -> dict:
    lay, out = json.loads((C1.FROZEN / "layout.json").read_text(encoding="utf-8")), {}
    for s in PAIRS:
        raw = C1.read_candles(HOME / f"{s}_candles.parquet")
        d = C.frame(raw, True, lay)
        d.to_parquet(HOME / f"{s}_inputs.parquet")
        F3.build_har_cj_frame(raw, F3.H, 24)[["y", *F3.HAR_C_COLS]].to_parquet(HOME / f"{s}_har.parquet")
        e, full = d.loc[SPAN[0]:], len(pd.date_range(*SPAN, freq="h", inclusive="left"))
        out[s] = {"first": str(d.index[0]), "last": str(d.index[-1]), "labels": len(d), "inputs": len(C.inputs_of(d)), "coverage": len(e) / full,
                  "on_floor_train": int(d.loc[: SPAN[0], "on_floor"].sum()), "on_floor_eval": float(e["on_floor"].mean()),
                  "labels_under_10_moves": int((e["moves"] < 10).sum())}
    return out


# ---- simple corrections -----------------------------------------------------------------------------

def day_groups(t: pd.DatetimeIndex) -> tuple:
    return t.dayofweek == 5, t.dayofweek == 6


# A forecast of the daily WLS at the floor of its own refit, the smallest variance of the estimation window. One below it
# means that the floor is not the one of that refit.
def on_floor(f: pd.Series, low: pd.Series) -> pd.Series:
    if (f < low - 1e-9).any():
        raise SystemExit("a forecast below its own floor")
    return f <= low + 1e-9


# HAR-C fully interacted with the day of the label: separate daily WLS on Saturday and on Sunday labels, HAR-C elsewhere.
# A forecast on the floor of its window is a failed fit: HAR-C takes its place, which helps the competitor of the trees.
def own_slopes(har: pd.DataFrame, wls: pd.Series) -> pd.Series:
    out = wls.copy()
    for g, i in zip(day_groups(har.index), day_groups(wls.index)):
        if i.any():
            sub, t = har[g], wls.index[i]
            f = F3.refit_har(sub, t)["wls"]
            out.loc[t] = f.where(f > P.har_floor(sub, t) + 1e-9, wls.loc[t])
    return out


# The same with slopes common to all pairs, learned from the errors HAR-C made in real time: RV / HAR on a constant and the
# three terms over HAR, one regression per day of the weekend, all realized labels, re-estimated daily. Hours in which
# HAR-C sat on its floor (`low`) are left out of the estimate, as the trees leave out those of the lagged HAR-C.
def common_slopes(hars: dict, wls: dict, low: dict) -> dict:
    rows = []
    for s, f in wls.items():
        h = hars[s].loc[f.index]
        x = np.column_stack([np.ones(len(f)), np.exp(h[F3.HAR_C_COLS].values - f.values[:, None])])
        rows.append(pd.DataFrame(x, index=f.index).assign(r=np.exp(h["y"] - f), pair=s, use=~on_floor(f, low[s])))
    a, out = pd.concat(rows).sort_index(kind="stable"), {s: f.copy() for s, f in wls.items()}
    for g in day_groups(a.index):
        b = a[g]
        X, r, days = b[[0, 1, 2, 3]].values, b["r"].values, b.index.floor("D")
        use = b["use"].values
        Z = X * use[:, None]
        xx, xy, least = np.cumsum(Z[:, :, None] * Z[:, None, :], axis=0), np.cumsum(Z * r[:, None], axis=0), np.minimum.accumulate(np.where(use, r, np.inf))
        for day in days.unique():
            n = b.index.searchsorted(day - pd.Timedelta(hours=F3.EMBARGO_H), "right")
            i = np.flatnonzero(days == day)
            if n < 2000 or day < pd.Timestamp(SPAN[0]):
                continue
            k = X[i] @ np.linalg.lstsq(xx[n - 1], xy[n - 1], rcond=None)[0]
            k = np.where(k > least[n - 1], k, 1.0)
            for s in wls:
                j = b["pair"].values[i] == s
                out[s].loc[b.index[i[j]]] += np.log(k[j])
    return out


# ---- forecasts --------------------------------------------------------------------------------------

# Invented worlds on the real inputs. "null": HAR-C plus noise. "slopes": at weekends the last 30 hours count less and
# the week more. "shape": at weekends variance depends on the distance between short and long variance, in either direction.
def invent(world: str) -> tuple[dict, dict]:
    hars, ds, g0 = {}, {}, np.random.default_rng(1)
    ref = pd.date_range("2017-07-01", END.tz_localize(None), freq="h")
    noise = lambda g, n: np.convolve(g.normal(0, F3.H ** 0.5, n + F3.H - 1), np.ones(F3.H) / F3.H, "valid")    # noqa: E731
    shared = pd.Series(noise(g0, len(ref)), index=ref)
    for s in PAIRS:
        h, d = pd.read_parquet(HOME / f"{s}_har.parquet"), pd.read_parquet(HOME / f"{s}_inputs.parquet")
        x, we = np.exp(h[F3.HAR_C_COLS].values), h.index.dayofweek >= 5
        b = np.where(we[:, None] & (world == "slopes"), (0.05, 0.75, 0.10), (0.45, 0.30, 0.20))
        f = np.log((x * b).sum(axis=1) + 0.05 * x[:, 2].mean())
        if world == "shape":
            f = f + np.where(we, 0.9 * (np.abs(h["xc_h"] - h["xc_m"]) > 0.6) - 0.45, 0.0)
        e = 0.55 * (0.6 * shared.reindex(h.index).values + 0.8 * noise(np.random.default_rng(sum(map(ord, s))), len(h)))
        h["y"] = f + e
        lag = C1.lagged(h)
        d["y"], d["wls"], d["wls_lag"] = h["y"].reindex(d.index), W.refit(h, d.index, F3.HAR_C_COLS), W.refit(lag, d.index, F3.HAR_C_COLS)
        d["on_floor"] = d["wls_lag"] <= P.har_floor(lag, d.index) + 1e-9
        hars[s], ds[s] = h, d
    return hars, ds


def run(world: str | None = None) -> tuple[dict, dict]:
    os.environ["OMP_NUM_THREADS"] = "4"                                 # read when the trees are first imported
    if world:
        hars, ds = invent(world)
    else:
        hars = {s: pd.read_parquet(HOME / f"{s}_har.parquet") for s in PAIRS}
        ds = {s: pd.read_parquet(HOME / f"{s}_inputs.parquet") for s in PAIRS}
    DATA.update(ds)
    low = {s: P.har_floor(hars[s], d.index) for s, d in ds.items()}
    for s, d in ds.items():                                             # stops before the trees if a floor is not the refit's own
        on_floor(d["wls"], low[s])
        if not on_floor(d["wls_lag"], P.har_floor(C1.lagged(hars[s]), d.index)).equals(d["on_floor"]):
            raise SystemExit(f"{s}: the floor of the lagged HAR-C has changed")
    parts, info = {}, {}
    for o in W.ORIGINS:
        _, f, n, rows, sec = C.fit_task(("pool", o, False))
        info[f"{o:%Y-%m}"] = {"trees": n, "rows": rows, "seconds": round(sec)}
        for s, v in f.items():
            parts.setdefault(s, []).append(v)
    common, frames = common_slopes(hars, {s: d["wls"] for s, d in ds.items()}, low), {}
    for s, d in ds.items():
        v = pd.concat(parts[s]).sort_index()
        frames[s] = d.loc[v.index, ["y", "wls", "on_floor", "moves"]].assign(
            low=low[s].loc[v.index], naive=d.loc[v.index, "lrv_24"] + np.log(F3.H), hw=own_slopes(hars[s], d.loc[v.index, "wls"]), hwp=common[s].loc[v.index]).join(v)
    return frames, info


def fit() -> dict:
    fr, info = run()
    pd.concat(fr, names=["asset", "t"]).to_parquet(HOME / "forecasts.parquet")
    used = [C1.FROZEN / "layout.json", *(HOME / f"{s}_{k}.parquet" for s in PAIRS for k in ("candles", "har", "inputs"))]
    return {"verdict": "FITTED", "sha256": C1.sha(HOME / "forecasts.parquet"), "inputs": {p.name: C1.sha(p) for p in used}, "refits": info}


# A world with a known answer: nothing ("null"), a better baseline ("slopes"), trees ("shape").
def rehearse(world: str) -> dict:
    a = time.monotonic()
    fr, info = run(world)
    r = judge(fr)
    return {"verdict": "REHEARSED_ON_INVENTED_TARGETS", "world": world, "seconds": round(time.monotonic() - a), "judge": r, "refits": info}


# ---- judge ------------------------------------------------------------------------------------------

# Hours of Saturday and Sunday labels with enough pairs, and the Saturday that names each weekend. A weekend with fewer
# than MIN_HOURS of its 48 hours is dropped.
def weekend_hours(fr: dict) -> tuple[pd.DatetimeIndex, pd.DatetimeIndex, int]:
    full = pd.date_range(*SPAN, freq="h", inclusive="left")
    full = full[full.dayofweek >= 5]
    sat = full.floor("D") - pd.to_timedelta(full.dayofweek - 5, unit="D")
    present = sum(pd.Series(1, index=f.index).reindex(full, fill_value=0) for f in fr.values()).values >= MIN_PAIRS
    hours = pd.Series(present, index=sat).groupby(level=0).sum()
    ok = present & np.isin(sat, hours.index[hours >= MIN_HOURS])
    return full[ok], sat[ok], len(hours)


# One gap per weekend: losses averaged over the pairs, then over the hours. Seeds by jackknife on the gap, as in W.compare.
def compare(fr: dict, a: str, b: str, t: pd.DatetimeIndex, sat: pd.DatetimeIndex) -> dict:
    from quantsys.model.vol_metrics import cosine_test                  # noqa: PLC0415
    week = lambda k, i=None: pd.Series(P.panel_loss(fr, k, t, i)).groupby(sat).mean().values    # noqa: E731
    la, lb = week(a), week(b)
    m = max(len(P.member_cols(next(iter(fr.values())), k)) for k in (a, b))
    seeds = np.array([(week(a, i) - week(b, i)).mean() for i in range(m)] or [0.0])
    r = cosine_test(la - lb, (len(seeds) - 1) / len(seeds) * float(((seeds - seeds.mean()) ** 2).sum()), NU)
    return {"qlike_a": float(la.mean()), "qlike_b": float(lb.mean()), "ratio": float(la.mean() / lb.mean()), **r}


# HAR-C on its floor is a failed fit whose loss can explode and hand a PASS to its opponent (amendment 1 of WF22). Counted
# in pair-hours on the series that enters the comparison. None: nothing changes. Up to MAX_FLOOR of the judged ones: the
# larger p and the larger ratio, with and without them, enter the gate. More: no conclusion. It can only withdraw a PASS.
def guarded(fr: dict, a: str, b: str, t: pd.DatetimeIndex, sat: pd.DatetimeIndex) -> dict:
    hit = {s: (f["on_floor"].astype(bool) if b == "cal" else on_floor(f["wls"], f["low"])) & f.index.isin(t) for s, f in fr.items()}
    n, judged = sum(int(h.sum()) for h in hit.values()), sum(int(f.index.isin(t).sum()) for f in fr.values())
    r = compare(fr, a, b, t, sat)
    r |= {"p_gate": r["p_one_sided"], "ratio_gate": r["ratio"], "floor_pair_hours": n, "judged_pair_hours": judged, "no_conclusion": n > MAX_FLOOR * judged}
    if r["no_conclusion"]:
        r["p_gate"] = 1.0
    elif n:
        q = compare({s: f[~hit[s]] for s, f in fr.items()}, a, b, t, sat)
        r |= {"p_gate": max(r["p_gate"], q["p_one_sided"]), "ratio_gate": max(r["ratio_gate"], q["ratio"]), "without_floor": q}
    return r


# Sequentially rejective graph at 5% overall. H1 and H3 start with half each. H1, once passed, gives its half to H2, and
# H2 to H3; H3, once passed, gives its half to H1. A pass also needs the ratio, which can only remove rejections.
def decide(ok) -> dict:
    h3 = ok("H3", ALPHA / 2)
    level = ALPHA if h3 else ALPHA / 2
    h1 = ok("H1", level)
    h2 = h1 and ok("H2", level)
    return {"H1": h1, "H2": h2, "H3": h3 or (h2 and ok("H3", ALPHA))}


# The one sentence the outcome allows.
def reading(p: dict) -> str:
    return "TREES_BEYOND_SLOPES" if p["H2"] else "BETTER_BASELINE" if p["H3"] else "CAUSE_UNDECIDED" if p["H1"] else "NOT_SHOWN"


def judge(fr: dict) -> dict:
    fr = {s: f[(f.index >= SPAN[0]) & (f.index < SPAN[1])] for s, f in fr.items()}
    t, sat, weekends = weekend_hours(fr)
    out = {"weekends": int(sat.nunique()), "of": weekends}
    stop = lambda why: out | {"verdict": "NO_CONCLUSION", "failed_control": why}    # noqa: E731
    if not all(np.isfinite(f.drop(columns=["on_floor", "moves"]).values).all() for f in fr.values()):
        return stop("missing forecasts")
    if out["weekends"] < MIN_COVERAGE * weekends:
        return stop("coverage")
    out["har_vs_naive"] = {s: C.compare({s: f}, "wls", "naive", t.intersection(f.index))["ratio"] for s, f in fr.items()}
    out["control"] = compare(fr, "wls", "naive", t, sat)
    if sum(v < 1 for v in out["har_vs_naive"].values()) < HAR_WINS or out["control"]["p_one_sided"] > ALPHA:
        return stop("HAR-C does not beat the last day's variance")
    simple = {k: guarded(fr, "ml", k, t, sat) for k in SIMPLE}          # H2 is as strong as its weakest comparison
    tests = {"H1": guarded(fr, "ml", "wls", t, sat), "H3": guarded(fr, "hw", "wls", t, sat),
             "H2": {k: max(r[k] for r in simple.values()) for k in ("ratio_gate", "p_gate", "no_conclusion")} | {"against": simple}}
    passed = decide(lambda h, level: tests[h]["p_gate"] <= level and tests[h]["ratio_gate"] <= MATERIAL[h])
    for h, ok in passed.items():
        tests[h]["outcome"] = ("PASS" if ok else "NOT_TESTED" if h == "H2" and not passed["H1"] else
                               "NO_CONCLUSION" if tests[h]["no_conclusion"] else "NOT_SHOWN")
    out |= {"tests": tests, "verdict": "NO_CONCLUSION" if tests["H1"]["no_conclusion"] else reading(passed)}    # H1 and H3 share their floor
    out["off_gate"] = off_gate(fr, t, sat)
    return out


def off_gate(fr: dict, t: pd.DatetimeIndex, sat: pd.DatetimeIndex) -> dict:
    short = lambda r: {k: r[k] for k in ("ratio", "t", "n")}            # noqa: E731
    full = pd.date_range(*SPAN, freq="h", inclusive="left")
    present = sum(pd.Series(1, index=f.index).reindex(full, fill_value=0) for f in fr.values())
    week = full[(present >= MIN_PAIRS).values & (full.dayofweek < 5)]
    gap = pd.Series(P.panel_loss(fr, "ml", t) - P.panel_loss(fr, "wls", t)).groupby(sat).mean()
    return {"simple_vs_har": {k: short(compare(fr, k, "wls", t, sat)) for k in SIMPLE},
            "weekday_labels": short(C.compare(fr, "ml", "wls", week)),
            "saturday": short(compare(fr, "ml", "wls", t[t.dayofweek == 5], sat[t.dayofweek == 5])),
            "sunday": short(compare(fr, "ml", "wls", t[t.dayofweek == 6], sat[t.dayofweek == 6])),
            "by_year": {y: short(compare(fr, "ml", "wls", t[t.year == y], sat[t.year == y])) for y in sorted(set(t.year))},
            "by_pair": {s: short(compare({s: f}, "ml", "wls", u, sat[t.isin(u)])) for s, f in fr.items() for u in [t.intersection(f.index)]},
            "largest_weekends": {str(k.date()): float(v) for k, v in gap[gap.abs().sort_values(ascending=False).index[:5]].items()}}


# ---- size and power ---------------------------------------------------------------------------------

# Weekly gaps of a true null, simulated from hourly ones: errors that overlap for 30 hours plus a component that lasts
# weeks, times a slow volatility, with Student shocks; only weekends are kept. Then the same with a shifted mean: the
# relative error of one weekend is the one implied by CROSS22's published figures (t -5.17 at 0.886 on 156 weekends).
WEEKLY_SD = (1 - 0.8858) / 5.166 * 156 ** 0.5
SIZE_REPS = 4000


def simulated_gaps(g: np.random.Generator, n: int, half_life_h: float, tail: float) -> np.ndarray:
    from scipy.signal import lfilter                                    # noqa: PLC0415
    hours = n * 168
    fast = np.convolve(g.standard_t(tail, hours + 29), np.ones(30) / 30 ** 0.5, "valid")
    a = 0.5 ** (1 / half_life_h)
    slow = lfilter([(1 - a * a) ** 0.5], [1, -a], g.normal(size=hours + 5000))[5000:]
    calm = lfilter([(1 - 0.999 ** 2) ** 0.5], [1, -0.999], g.normal(size=hours + 5000))[5000:]
    x = (fast / fast.std() + 0.5 * slow) * np.exp(0.5 * calm)
    return x.reshape(n, 168)[:, 120:].mean(axis=1)


def size() -> dict:
    from scipy import fft, stats                                        # noqa: PLC0415
    every = pd.date_range(*SPAN, freq="W-SAT", inclusive="left")
    fr = {s: pd.read_parquet(HOME / f"{s}_inputs.parquet", columns=["on_floor"]) for s in PAIRS}
    keep = every.isin(weekend_hours(fr)[1])                             # the weekends lost to exchange halts are lost here too
    n, out = int(keep.sum()), {}
    for half in (24, 120, 720):
        for tail in (3.0, 30.0):
            g = np.random.default_rng(int(half * 10 + tail))
            x = np.stack([simulated_gaps(g, len(every), half, tail)[keep] for _ in range(SIZE_REPS)])
            c = fft.dct(x, axis=1)[:, 1:] / 2 * np.sqrt(2 / n)
            out[f"half-life {half} h, t{tail:.0f}"] = {str(nu): float(((x.mean(axis=1) / np.sqrt((c[:, :nu] ** 2).mean(axis=1) / n)) < stats.t.ppf(ALPHA, nu)).mean())
                                                        for nu in (NU, 12, 16, 24)}
    skew = {}                                                           # rare large losses of the trees, true mean zero
    for sigma in (0.8, 1.2):
        x = np.exp(sigma * np.random.default_rng(int(10 * sigma)).normal(size=(50_000, n))) - np.exp(sigma ** 2 / 2)
        t = x.mean(axis=1) / np.sqrt(((fft.dct(x, axis=1)[:, 1:NU + 1] / 2 * np.sqrt(2 / n)) ** 2).mean(axis=1) / n)
        skew[f"lognormal {sigma}"] = {str(level): float((t < stats.t.ppf(level, NU)).mean()) for level in (ALPHA / 2, ALPHA)}
    power = {}
    for wide in (1.0, 1.25, 1.5):
        g, se = np.random.default_rng(0), WEEKLY_SD * wide / n ** 0.5
        for true in (1.0, 0.95, 0.93, 0.90, 0.886):
            ratio = true + se * g.normal(size=200_000)
            t = (ratio - 1) / (se * np.sqrt(g.chisquare(NU, 200_000) / NU))
            power[f"error x{wide}, true {true}"] = {f"{h} at {level}": float(((t < stats.t.ppf(level, NU)) & (ratio <= m)).mean())
                                                     for h, m in (("H1", MATERIAL["H1"]), ("H2 or H3", MATERIAL["H3"])) for level in (ALPHA / 2, ALPHA)}
    return {"verdict": "SIMULATED", "weekends": n, "of": len(every), "relative_error_of_the_ratio": WEEKLY_SD / n ** 0.5, "size_by_transforms": out, "size_with_skewed_gaps": skew, "power": power}


def read() -> dict:
    if C1.sha(HOME / "forecasts.parquet") != json.loads(report("fit").read_text(encoding="utf-8"))["sha256"]:
        raise SystemExit("the forecasts are not the ones written by fit")
    x = pd.read_parquet(HOME / "forecasts.parquet")
    return judge({s: x.loc[s] for s in PAIRS})


STAGES = {"download": download, "screen": screen, "prepare": prepare, "size": size, "rehearse": rehearse, "fit": fit, "read": read}


def main() -> int:
    ap = argparse.ArgumentParser(description="WKND: trees against HAR-C on weekend labels, twelve BTC pairs never scored, 2020-2021")
    ap.add_argument("stage", choices=list(STAGES))
    ap.add_argument("--world", choices=("null", "slopes", "shape"), default="null", help="invented world of `rehearse`")
    arg = ap.parse_args()
    stage = arg.stage
    if stage in ("fit", "read") and report(stage).exists():
        raise SystemExit(f"{report(stage)} already exists: the stage is run once")
    res = rehearse(arg.world) if stage == "rehearse" else STAGES[stage]()
    path = report(stage) if stage in ("fit", "read") else HOME / (f"rehearse_{arg.world}.json" if stage == "rehearse" else f"{stage}.json")
    path.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    for _st in (sys.stdout, sys.stderr):
        _st.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
