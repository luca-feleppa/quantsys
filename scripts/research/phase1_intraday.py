# PHASE1, intraday lane: 5-minute bars, phases of 1-4 hours, trades held 5 to 60 minutes. Same design as phase1_judge.py.
# Decision at the close of bar t, fill at the open of t+1. A session gap is never held and never enters a target.
#   check  invented prices: random walk (D near zero, losses near the costs), planted continuation, future does not move the past
#   dev    up to 2022: D for each past move / horizon against the costs, random search with and without the phase chosen on one
#          half and read on the other, entry rule of the pre-registration; writes data/phase1/frozen_intraday_<group>.json
#   nets   development, off gate: small network trained on the net return, fitted on the first half and read on the second
#   val, test   2023 as a filter, then 2024-01-01 / 2026-10-21, one reading each. Alpha, filter and digests are those of phase1_judge
import argparse
import json
import os
import sys
import time
import warnings
from pathlib import Path

for _k in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS"):
    os.environ.setdefault(_k, "4")
import numba as nb                                                      # noqa: E402
import numpy as np                                                      # noqa: E402
import pandas as pd                                                     # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
import phase1_engine as E                                               # noqa: E402
import phase1_judge as J                                                # noqa: E402
import phase1_lib as L                                                  # noqa: E402
import phase1_verdict as V                                              # noqa: E402

DEV, VAL, TEST = "2023-01-01", "2024-01-01", "2026-10-22"
M5 = {"forex": "AUDUSD EURGBP EURJPY EURUSD GBPJPY GBPUSD NZDUSD USDCAD USDCHF USDJPY".split(),
      "commodity": "BCOUSD XAGUSD XAUUSD".split(), "index": "JPXJPY NSXUSD SPXUSD".split()}  # quoted around the clock
# Left out before any result, more than 5% of the weekdays 2018 - 2026-10-21 without bars: WTIUSD (none from December 2023) and
# GRXEUR (June 2020 - December 2023 is another index in the source). All the others miss less.
GROUPS = {"crypto": "BTCUSDT ETHUSDT SOLUSDT XRPUSDT".split(), "etf5": "EEM FXE GLD IWM QQQ SLV SPY TLT USO XLE".split()} | M5
ROOT = {"crypto": Path("data/dir1m"), "etf5": Path("data/phase1/etf_m1")} | {k: Path("data/phase1/m5") for k in M5}
SLOTS = {k: 78 if k == "etf5" else 288 for k in ROOT}
OPENING = {k: 6 if k == "etf5" else 12 for k in ROOT}
YEAR = {k: 365 if k == "crypto" else 252 for k in ROOT}
WINDOWS, MOVES, AHEADS = (12, 24, 48, 96), (12, 24, 48), (1, 3, 6, 12)
PAIRS = [(m, h) for m in MOVES for h in AHEADS]
PRIMARY = (24, 12)                                                      # the only pair that decides; the others are reported
TWIN = {"trend_phase": "trend_open", "range_phase": "range_open"}
BAR, EMBARGO, WARM_DAYS, FIRST_FIT_DAYS = pd.Timedelta(minutes=5), pd.Timedelta(days=5), 30, 180
STRIDES, MAX_ROWS = (5, 7, 11, 17, 23, 31, 41), 250_000                # coprime with both session lengths: every slot is sampled
SHARES, CONFIGS, KEEP, SHIFT_DAYS = (1 / 3, .1, .03, .01), 3000, 30, 20
SIG = [f"{a}_{w}" for a in ("z", "pos", "ser", "slope_t") for w in WINDOWS] + ["vwap", "sess_move", "prev_pos", "open_pos"]
OUT, FROZEN = Path("results/vols"), Path("data/phase1")


def cost(kind: str, name: str) -> float:
    """Per side: fee, half spread, slippage."""
    if kind == "crypto":
        return 7e-4
    if kind == "etf5":
        return 1e-4 if name in ("SPY", "QQQ", "IWM", "GLD") else 1.5e-4 if name in ("TLT", "EEM", "SLV", "USO", "XLE") else 2.5e-4
    return 1e-4 if kind == "index" or name == "XAUUSD" else 1.5e-4


def names(kind: str) -> list:
    return GROUPS[kind]                                                 # a missing file is an error, not a smaller group


def clock(ts: pd.DatetimeIndex, kind: str):
    """Session date and 5-minute slot inside it: UTC day, New York session, or New York day starting at 17:00."""
    t = ts if kind == "crypto" else ts.tz_convert("America/New_York").tz_localize(None) + pd.Timedelta(hours=7 * (kind in M5))
    return t.normalize().tz_localize(None), (t.hour * 60 + t.minute).values // 5 - 114 * (kind == "etf5")


def load(kind: str, name: str, end: str) -> pd.DataFrame:
    cut = pd.Timestamp(end, tz="UTC")
    if cut > L.RESERVED:
        raise ValueError(f"{end} enters the reserved sample")
    cols = ["open", "high", "low", "close", "volume"] + ["taker_buy_vol"] * (kind == "crypto") + ["n_min"] * (kind in M5)
    d = pd.read_parquet(ROOT[kind] / f"{name}.parquet", columns=cols + ["open_time" if kind == "crypto" else "ts"])
    if kind != "crypto":
        d = d.set_index("ts")
    d.index = pd.DatetimeIndex(d.index).tz_localize("UTC") if d.index.tz is None else d.index.tz_convert("UTC")
    d.index = d.index.as_unit("ns")
    d = d[~d.index.duplicated()].sort_index()
    d = d[d.index < cut].astype(float)
    if kind in M5:
        return d.drop(columns="volume").rename(columns={"n_min": "volume"}).assign(imb=np.nan)  # no volume here: minutes with a quote
    if kind == "etf5":
        slot = clock(d.index, kind)[1]
        d = d[(slot >= 0) & (slot < 78) & ~L.after_early_close(d.index.to_series())]
    how = {"open": "first", "high": "max", "low": "min", "close": "last"} | {c: "sum" for c in cols[4:]}
    d = d.groupby(d.index.floor(BAR)).agg(how)
    if kind == "crypto":
        d["imb"] = 2 * d.pop("taker_buy_vol") / d["volume"].replace(0, np.nan) - 1
        return d
    # Full session grid: a bar without trades repeats the last price. Half days end at 13:00.
    day, slot = clock(d.index, kind)
    last = pd.Series(slot, index=day).groupby(level=0).max()
    grid = pd.DatetimeIndex(np.concatenate([pd.date_range(x + pd.Timedelta(minutes=570), periods=78 if s >= 43 else 42, freq=BAR).values for x, s in last.items()]))
    d = d.reindex(grid.tz_localize("America/New_York").tz_convert("UTC"))
    d["close"] = d["close"].ffill()
    for c in ("open", "high", "low"):
        d[c] = d[c].fillna(d["close"])
    d["volume"] = d["volume"].fillna(0.)
    return d.dropna(subset=["close"]).assign(imb=np.nan)


def breaks(ts, day_i, slot, kind):
    """Gaps longer than 15 minutes before each bar: scheduled ones, and holes nobody could foresee. Scheduled = every closure of
    the exchange session, the hour around the 17:00 roll, or a gap that began at this slot in half of the last 20 sessions."""
    gap = np.r_[False, np.diff(ts.values) > np.timedelta64(15, "m")]
    if kind not in M5:
        return gap, np.zeros(len(gap), bool)
    at = np.flatnonzero(gap)
    M = np.zeros((day_i[-1] + 1, 288))
    M[day_i[at - 1], slot[at - 1]] = 1
    usual = pd.DataFrame(M).rolling(20).sum().shift(1).values >= 10
    s = slot[at - 1]
    known = np.zeros(len(gap), bool)
    known[at] = (s >= 276) | (s < 12) | usual[day_i[at - 1], s]
    return known, gap & ~known


def reach(c: str) -> int:
    """Bars of history behind a windowed measure; 0 = not windowed."""
    k, _, n = c.rpartition("_")
    if c.startswith("lvol_") or c == "volume_fast":
        return WINDOWS[-1]
    if not n.isdigit():
        return 0
    n = int(n)
    return {"adx": 3 * n, "age": 4 * n, "cross": 2 * n, "ac1": n + 1, "vr4": n + 4, "vr12": n + 12}.get(k, n)


def measures(d: pd.DataFrame, kind: str, funding=0.) -> pd.DataFrame:
    """Everything known at the close of t, plus targets and fills (columns y_*, bp_*, ret, flat)."""
    n_slot, k0 = SLOTS[kind], OPENING[kind]
    day, slot = clock(d.index, kind)
    ts, w = d.index, np.arange(len(d))
    u, di = np.unique(day.values, return_inverse=True)
    known, hole = breaks(ts, di, slot, kind)
    gap, raw = known | hole, d
    gap[0] = True
    # Overnight and weekend jumps leave the series: they cannot be traded here. Forward factor, so the past never changes.
    f = np.ones(len(d))
    f[1:] = np.where(gap[1:], d["close"].values[:-1] / d["open"].values[1:], 1.)
    d = d.copy()
    d[["open", "high", "low", "close"]] = d[["open", "high", "low", "close"]].mul(np.cumprod(f), axis=0)
    X = L.features(d, WINDOWS).copy()
    p, o = np.log(d["close"].values), np.log(d["open"].values)
    r = np.diff(p, prepend=o[0])

    def profile(x):                                                     # mean of the previous 20 sessions at the same slot
        M = np.full((len(u), n_slot), np.nan)
        M[di, slot] = x
        return pd.DataFrame(M).rolling(20, min_periods=8).mean().shift(1).values

    V, Q = profile(r * r), profile(d["volume"].values)
    V = np.fmax(V, np.nanmean(V, 1, keepdims=True) * .05)               # a slot never quoted gets the floor, not a gap in the sum
    v, q = V[di, slot], Q[di, slot]
    level = pd.Series(r * r / v).rolling(96, min_periods=48).mean().values
    ahead = np.cumsum(np.c_[V, V[:, :13]], 1)                           # the profile of the next slots is known in advance
    sig = {h: np.sqrt(level * (ahead[di, slot + h] - ahead[di, slot])) for h in AHEADS}
    G = pd.DataFrame(dict(v=v, q=q, r2=r * r, vol=d["volume"].values, pv=(d["high"] + d["low"] + d["close"]).values / 3 * d["volume"].values,
                          hi=raw["high"].values, lo=raw["low"].values))
    C, B = G.groupby(di)[["v", "q", "r2", "vol", "pv"]].cumsum(), G.groupby(di)
    first = np.r_[0, np.flatnonzero(np.diff(di)) + 1]
    X["vwap"] = (p - np.log(C["pv"].values / np.maximum(C["vol"].values, 1e-9))) / np.sqrt(level * C["v"].values)
    X["sess_move"] = (p - o[first][di]) / np.sqrt(level * C["v"].values)
    X["day_vol"] = np.log((C["r2"].values + 1e-12) / C["v"].values)
    X["day_volume"] = np.log((C["vol"].values + 1e-9) / (C["q"].values + 1e-9))
    for n in (6, 24):
        s = G[["v", "q", "r2", "vol"]].rolling(n).sum()
        X[f"rvol_{n}"], X[f"rvolume_{n}"] = np.log((s["r2"].values + 1e-12) / s["v"].values), np.log((s["vol"].values + 1e-9) / (s["q"].values + 1e-9))
    hi, lo = B["hi"].max().shift(1).values[di], B["lo"].min().shift(1).values[di]
    X["prev_pos"] = (raw["close"].values - (hi + lo) / 2) / np.where(hi > lo, hi - lo, np.nan)
    e = slot < k0
    hi, lo = (G["hi"].where(e).groupby(di).max().values[di], G["lo"].where(e).groupby(di).min().values[di])
    X["open_pos"] = np.where(e, np.nan, (raw["close"].values - (hi + lo) / 2) / np.where(hi > lo, hi - lo, np.nan))
    if kind != "crypto":
        c = raw["close"].values
        g = np.where(gap, raw["open"].values / np.r_[np.nan, c[:-1]], np.nan)
        X["gap"] = np.log(pd.Series(g).ffill().values) / np.sqrt(level * np.nanmean(V, 1)[di] * n_slot)
        X = X.drop(columns=[x for x in X if x.startswith("imb")])
    for k in (1, 2, 3):
        X[f"tod_s{k}"], X[f"tod_c{k}"] = np.sin(2 * np.pi * k * slot / n_slot), np.cos(2 * np.pi * k * slot / n_slot)
    X["slot"] = slot
    X = X.clip(-50, 300).replace([np.inf, -np.inf], np.nan)
    F = list(X)
    # A hole ends every measure that looks across it: windows until they are full again, session measures until the next session.
    since, broken = L._age(hole), pd.Series(hole).groupby(di).cumsum().values > 0
    torn = np.zeros(len(u), bool)
    torn[di[hole]] = torn[di[np.flatnonzero(hole) - 1]] = True
    for c in F:
        if reach(c):
            X.loc[since < reach(c), c] = np.nan
    X.loc[broken, ["vwap", "sess_move", "day_vol", "day_volume", "open_pos"] + ["gap"] * ("gap" in X)] = np.nan
    X.loc[(di > 0) & torn[np.maximum(di - 1, 0)], "prev_pos"] = np.nan
    # Bid prices only: around the 17:00 New York roll the spread opens and the bid dips and comes back. Nobody could trade that.
    roll = (slot >= 282) | (slot < 12) if kind in M5 else np.zeros(len(d), bool)
    nr = np.r_[0, np.cumsum(roll)]
    # From the fill (open of t+1) to the exit (open of t+1+h), only inside one uninterrupted session.
    t = ts.values
    for h in AHEADS:
        k = w[:max(len(d) - 1 - h, 0)]
        m = np.full(len(d), np.nan)
        m[k] = np.where((nr[k + 2 + h] == nr[k + 1]) & (t[k + 1 + h] - t[k] == np.timedelta64(5 * (h + 1), "m")), o[k + 1 + h] - o[k + 1], np.nan)
        X[f"bp_{h}"], X[f"y_{h}"] = m * 1e4, np.clip(m / sig[h], -4, 4)
    # A scheduled closure is never held. A hole is: the position takes the true return up to the first bar after it, and is closed
    # one bar later, because its signal is missing by then.
    ret, flat, o = np.zeros(len(d)), np.ones(len(d), bool), raw["open"].values
    ret[:-2] = o[2:] / o[1:-1] - 1 - (funding[2:] if kind == "crypto" and np.ndim(funding) else 0.)
    flat[:-2] = known[1:-1] | known[2:]                                 # the position decided at t would be held over the closure
    if kind in M5:
        flat |= (slot >= 280) | (slot < 11)                             # by the clock alone: the fills would fall around the roll
    X["ret"], X["vol"], X["flat"] = np.where(flat, 0., ret), sig[1], flat
    X["day"], X["i"] = day.values, w
    X.attrs["F"] = F
    return X[di >= WARM_DAYS]


def panel(kind: str, end: str, source=None) -> tuple[pd.DataFrame, np.ndarray, list]:
    """D: signals, targets, fills. A: every measure, one float32 matrix, same rows."""
    out, big = [], []
    for n in (source or names(kind)):
        d = source[n] if source else load(kind, n, end)
        x = measures(d, kind, L.funding(n, d.index) if kind == "crypto" and not source else 0.)
        F = x.attrs.pop("F")
        big.append(x[F].values.astype(np.float32))
        x = x[[c for c in x if c not in F or c in SIG or c == "slot"]]
        out.append(x.astype({c: np.float32 for c in x if x[c].dtype == np.float64 and c != "ret"}).assign(sym=n))
    D = pd.concat(out)
    del out
    D["sym"] = D["sym"].astype("category")
    A = np.empty((len(D), len(F)), np.float32)
    k = 0
    while big:
        x = big.pop(0)
        A[k:k + len(x)] = x
        k += len(x)
    return D, A, F


def follow(D, m, h, what="y"):
    """Forward return in the direction of the past move: positive = the move goes on."""
    return np.sign(D[f"ser_{m}"].values) * D[f"{what}_{h}"].values


def phase(D, A, end, pairs=PAIRS) -> dict:
    """Trees and ridge on the continuation of the past move, refitted every six months on the past.
    The score is a rank among the training forecasts, so 'top third' is a threshold known in advance."""
    from sklearn.ensemble import HistGradientBoostingRegressor          # noqa: PLC0415
    from sklearn.linear_model import Ridge                              # noqa: PLC0415
    idx, pos = D.index, D["i"].values
    out = {p: np.full(len(D), np.nan, np.float32) for p in pairs}
    a, stop, cuts = (idx.min() + pd.Timedelta(days=FIRST_FIT_DAYS)).normalize(), pd.Timestamp(end, tz="UTC"), []
    while a < stop:
        cuts.append(a)
        a += pd.DateOffset(months=6)
    for a, b in zip(cuts, cuts[1:] + [stop]):
        tr, te = np.asarray(idx < a - EMBARGO), np.asarray((idx >= a) & (idx < b))
        tr &= pos % next(k for k in STRIDES if tr.sum() / k <= MAX_ROWS or k == STRIDES[-1]) == 0
        m, s = np.nanmedian(A[tr], 0), np.nanstd(A[tr], 0) + 1e-9
        Z = lambda k: np.nan_to_num(np.clip((A[k] - m) / s, -4, 4))     # noqa: E731
        Ztr, Zte = Z(tr), Z(te)
        for (mv, h), col in out.items():
            y = follow(D, mv, h)[tr]
            k = np.isfinite(y)
            rank_tr, rank_te = 0., 0.
            for f in (HistGradientBoostingRegressor(max_iter=80, learning_rate=.05, max_leaf_nodes=15, min_samples_leaf=600,
                                                    l2_regularization=10, max_features=.5, early_stopping=False, random_state=0), Ridge(alpha=3e4)):
                f.fit(Ztr[k], y[k])
                g = f.predict(Ztr[k])
                ref = np.sort(g)
                rank_tr, rank_te = rank_tr + np.searchsorted(ref, g), rank_te + np.searchsorted(ref, f.predict(Zte))
            col[te] = np.where(np.isfinite(D[f"ser_{mv}"].values[te]), np.searchsorted(np.sort(rank_tr), rank_te) / k.sum(), np.nan)
    return out


def separation(D, score, m, h, cost_bp, draws=2000) -> dict:
    """D in units of forecast volatility, gross bp of following the top and fading the bottom; weeks are resampled whole.
    Rises and falls are averaged apart and weigh the same: a drift alone cannot look like a phase."""
    y, bp = follow(D, m, h), follow(D, m, h, "bp")
    k = np.isfinite(y) & np.isfinite(score)
    y, bp, s, up, year = y[k], bp[k], score[k], D[f"ser_{m}"].values[k] > 0, D.index.year.values[k]
    week = pd.factorize((D["day"].values[k].astype("datetime64[D]").astype(int) + 3) // 7)[0]
    sets = {"hi33": s >= 2 / 3, "lo33": s <= 1 / 3, "hi05": s >= .95, "lo05": s <= .05, "hi01": s >= .99, "lo01": s <= .01}
    cells = [(week * 2 + up)[v] for v in sets.values()]
    n = 2 * (week.max() + 1)
    g = np.stack([np.stack([np.bincount(c, w[v], n) for w in (y, bp, np.ones(len(y)))], 1) for c, v in zip(cells, sets.values())], 1)
    g = g.reshape(-1, 2, len(sets), 3)                                  # week, direction of the past move, set, sums
    S = g[np.random.default_rng(0).integers(0, len(g), (draws, len(g)))].sum(1)
    f = lambda x: (x[..., :2] / np.where(x[..., 2:] > 0, x[..., 2:], np.nan)).mean(-3)  # noqa: E731
    P, B = f(g.sum(0)), f(S)
    P[g.sum(0)[..., 2].min(0) < J.CELL] = np.nan                        # an empty cell is not a zero: no measure, nothing passes
    d, se = P[0, 0] - P[1, 0], np.nanstd(B[:, 0, 0] - B[:, 1, 0])
    r = {"D": d, "se": se, "t": d / se}
    for j, (c, sign) in enumerate(zip(sets, (1, -1) * 3)):
        r[f"bp_{c}"], r[f"t_{c}"] = sign * P[j, 1], sign * P[j, 1] / np.nanstd(B[:, j, 1])
        r[f"share_{c}"] = sets[c].mean()
    for z in np.unique(year):
        j = year == z
        r[f"D_{z}"] = np.mean([y[j & sets["hi33"] & u].mean() - y[j & sets["lo33"] & u].mean() for u in (up, ~up)])
    return {a: round(float(b), 4) for a, b in r.items()} | {"round_trip_bp": round(2e4 * cost_bp, 2), "weeks": len(g)}


def shifted(D, score):
    """The same phase read 20 sessions late at the same time of day: keeps persistence, share and clock, loses the information."""
    out = np.full(len(D), np.nan, np.float32)
    for _, i in D.groupby("sym", observed=True).indices.items():
        day = np.unique(D["day"].values[i], return_inverse=True)[1]
        slot = D["slot"].values[i].astype(int)
        M = np.full((day.max() + 1, 288), np.nan, np.float32)
        M[day, slot] = score[i]
        seen = np.flatnonzero(np.isfinite(M).any(1))
        M[seen] = np.roll(M[seen], SHIFT_DAYS, axis=0)
        out[i] = M[day, slot]
    return out


def configs(D, half, seed=1):
    g = np.random.default_rng(seed)
    qs = {s: np.nanquantile(np.abs(D[s].values[half][::7]), (0, .6, .8, .9, .95, .98, .995)) for s in SIG}
    ci, cf = np.zeros((CONFIGS, 6), np.int64), np.zeros((CONFIGS, 3))
    for c in range(CONFIGS):
        s, mode, h = g.integers(len(SIG)), 1 if c % 2 else -1, g.integers(len(AHEADS))
        pair = g.integers(len(MOVES)) * len(AHEADS) + h                 # the phase looks as far ahead as the trade lasts
        k = qs[SIG[s]][g.integers(7)]
        ci[c] = s, 1 + 2 * pair + (mode < 0), g.integers(len(SHARES)), mode, AHEADS[h], g.integers(2)
        cf[c] = k, k * g.choice((0, .3, .6)) if mode > 0 else -k * g.choice((0, .3, .6)), g.choice((1., 2., 99.))
    return ci, cf


def rules(D, scores, ci, cf, kind):
    """Daily gross return, cost and turnover of each configuration, and always long, averaged over the instruments quoted that day."""
    days = np.unique(D["day"].values)
    G, C, T, live, long = np.zeros((len(ci), len(days))), 0., 0., np.zeros(len(days)), np.zeros(len(days))
    for n, i in D.groupby("sym", observed=True, sort=True).indices.items():
        x = D.iloc[i]
        S = x[SIG].values.T.astype(float)
        S[:, x["flat"].values] = np.nan                                 # a missing signal closes the position before the closure
        M = np.ones((1 + 2 * len(PAIRS), len(SHARES), len(x)), np.bool_)
        for j, p in enumerate(PAIRS):
            for q, a in enumerate(SHARES):
                s = scores[p][i]
                M[1 + 2 * j, q], M[2 + 2 * j, q] = s >= 1 - a, s <= a
        day = np.searchsorted(days, x["day"].values).astype(np.int64)
        arg = (S, M, x["vol"].values.astype(float), x["ret"].values, day, np.array([0, len(x)]), ci, cf)
        per = .10 / np.sqrt(YEAR[kind] * SLOTS[kind])
        g = E.run(*arg, 0., 0., per, len(days))[0]
        t = g - E.run(*arg, 1., 0., per, len(days))[0]                  # the path does not depend on the cost, so this is the turnover
        G, C, T = G + g, C + cost(kind, n) * t, T + t
        live[np.unique(day)] += 1
        size = np.minimum(E.CAP, per / np.where(x["vol"].values > 0, x["vol"].values, np.inf))
        long += np.bincount(day, size * x["ret"].values, len(days))     # always long, same sizing, no cost: the stricter benchmark
    return days, G / live, C / live, T / live, long / live


def card(g, c, t, year) -> dict:
    g, c, t = (np.asarray(x, float) for x in (g, c, t))
    n = g - c
    sr = lambda x: float(E.sharpe(x, year))                             # noqa: E731
    return {"net_sharpe": round(sr(n), 4), "gross_sharpe": round(sr(g), 2), "net_yearly": round(float(n.mean() * year), 4),
            "t_net": round(sr(n) * (len(n) / year) ** .5, 2), "break_even_bp": round(1e4 * g.sum() / max(t.sum(), 1e-9), 2),
            "cost_bp": round(1e4 * c.sum() / max(t.sum(), 1e-9), 2), "turnover_day": round(float(t.mean()), 2)}


def families(ci):
    up = ci[:, 3] > 0
    return {"trend": up, "range": ~up}


def ungated(ci):
    return np.where(np.arange(6) == 1, 0, ci)


def distinct(key, k):
    """The best KEEP of the set; drawings that coincide without the gate count once."""
    j = np.flatnonzero(k)[np.argsort(-key[k], kind="stable")]
    return j[np.sort(np.unique(np.round(key[j], 9), return_index=True)[1])[:KEEP]]


def search(D, scores, kind) -> tuple[dict, dict]:
    """Chosen on the first half (net Sharpe at the real cost, or gross bp per trade), read on both."""
    k = np.asarray(D.index >= D.index[np.isfinite(next(iter(scores.values())))].min())  # whole series: a bar without score stays
    D, scores = D[k], {p: s[k] for p, s in scores.items()}
    days = np.unique(D["day"].values)
    mid = days[len(days) // 2]
    ci, cf = configs(D, D["day"].values < mid)
    late = {p: shifted(D, s) for p, s in scores.items()}
    runs = {"open": rules(D, scores, ungated(ci), cf, kind), "phase": rules(D, scores, ci, cf, kind), "late": rules(D, late, ci, cf, kind)}
    A, y, res, frozen = days < mid, YEAR[kind], {}, {}
    for fam, f in families(ci).items():
        for v, (_, g, c, t, _) in runs.items():
            be = 1e4 * g[:, A].sum(1) / np.maximum(t[:, A].sum(1), 1e-9)
            busy = f & (t[:, A].mean(1) > .02) & ((t[:, A] > 0).sum(1) > 40)
            allb = 1e4 * g[busy].sum(1) / t[busy].sum(1)
            r = {"configs": int(busy.sum()), "median_break_even_bp": round(float(np.median(allb)), 2),
                 "share_net_positive": round(float(((g - c)[busy].sum(1) > 0).mean()), 3)}
            for how, key in (("by_net", E.sharpe((g - c)[:, A], y)), ("by_bp", be)):
                i = distinct(key, busy)
                r[how] = {z: card(g[i][:, h].mean(0), c[i][:, h].mean(0), t[i][:, h].mean(0), y) for z, h in (("chosen", A), ("read", ~A))}
            res[f"{fam}_{v}"] = r
            full = distinct(E.sharpe(g - c, y), busy)
            if v != "late":
                frozen[f"{fam}_{v}"] = {"ci": (ci if v == "phase" else ungated(ci))[full].tolist(), "cf": cf[full].tolist()}
    return res, frozen


def nets(D, A, F, kind) -> dict:
    """Decision every bar, position sized on forecast volatility, zero before a closure. Fitted on the first half, read on the second."""
    import torch                                                        # noqa: PLC0415
    import phase1_nets as N                                             # noqa: PLC0415
    torch.manual_seed(0)
    torch.set_num_threads(4)
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    syms = list(D["sym"].cat.categories)
    T = D.index.unique().sort_values()
    wide = lambda c, fill: np.stack([D.loc[D["sym"].values == s, c].reindex(T).fillna(fill).values for s in syms], 1)  # noqa: E731
    live = np.stack([T.isin(D.index[D["sym"].values == s]) for s in syms], 1)
    v, flat = wide("vol", np.nan), wide("flat", True).astype(bool)
    size = np.nan_to_num(np.minimum(E.CAP, .10 / np.sqrt(YEAR[kind] * SLOTS[kind]) / v)) * live * ~flat
    n = int(len(T) * .5)
    lim = np.nanpercentile(A[::11][np.asarray(D.index[::11] < T[n])], [25, 50, 75], axis=0)
    X = np.zeros((len(T), len(syms), len(F)), np.float32)
    for j, s in enumerate(syms):
        z = (A[D["sym"].values == s] - lim[1]) / np.where(lim[2] > lim[0], lim[2] - lim[0], 1)
        X[T.get_indexer(D.index[D["sym"].values == s]), j] = np.nan_to_num(np.clip(z, -4, 4))
    ten = lambda a: torch.from_numpy(np.asarray(a, np.float32)).to(dev)  # noqa: E731
    X_, r_, l_, s_ = ten(X), ten(wide("ret", 0.)), ten(live), ten(size)
    c = ten([cost(kind, s) for s in syms])
    day, sig = clock(T, kind)[0], [F.index(x) for x in ("ser_12", "ser_24", "ser_48", "z_12", "z_48", "vwap", "sess_move")]
    out = {}
    for shape in ("mlp", "mix"):
        for lab, k in (("cost", 1.), ("half_cost", .5), ("tenth_cost", .1)):
            m = N.fit(shape, *(z[:n - 300] for z in (X_, s_, r_, l_)), sig, c * k, valid=n // 5, steps=300, block=512, batch=4)
            w = N.predict(m, X_) * s_
            w[l_ == 0] = 0
            t = torch.cat([w[:1].abs(), (w[1:] - w[:-1]).abs()])
            a = l_.sum(1).clamp(min=1)
            P = pd.DataFrame(dict(g=((w * r_).sum(1) / a).cpu().numpy(), c=((t * c).sum(1) / a).cpu().numpy(), t=(t.sum(1) / a).cpu().numpy())).groupby(day.values).sum()
            old = P.index < day[n]
            out[f"{shape}_{lab}"] = {z: card(*P[h].values.T, YEAR[kind]) for z, h in (("fitted", old), ("read", ~old))}
    return out


def fake(kind: str, plant: float = 0., n_days: int = 500, syms: int = 4, seed: int = 0) -> dict:
    """Clustered and clock-driven volatility, no memory in the sign. With `plant`, the last 24 bars go on when volume is high
    and revert when it is low, in spells of about three hours."""
    g, out, ns = np.random.default_rng(seed), {}, SLOTS[kind]
    days = pd.date_range("2020-01-01", periods=n_days, freq="D" if kind == "crypto" else "B")
    base = np.concatenate([pd.date_range(x + pd.Timedelta(minutes=570 * (kind == "etf5")), periods=ns, freq=BAR).values for x in days])
    ts = pd.DatetimeIndex(base).tz_localize("UTC" if kind == "crypto" else "America/New_York").tz_convert("UTC")
    tod = np.tile(1 + .6 * np.cos(2 * np.pi * np.arange(ns) / ns), n_days)

    @nb.njit
    def path(e, tod, st, s0, a):
        r, p, h = np.zeros(len(e)), np.zeros(len(e) + 1), 1.
        for t in range(len(e)):
            m = np.sign(p[t] - p[t - 24]) if t >= 24 else 0.
            r[t] = s0 * tod[t] * (np.sqrt(h) * e[t] + a * st[t] * m)
            h = .02 + .9 * h + .08 * h * e[t] ** 2
            p[t + 1] = p[t] + r[t]
        return p
    for j in range(syms):
        e = g.standard_t(5, len(ts)) / np.sqrt(5 / 3)
        st = np.where(np.cumsum(g.random(len(ts)) < 1 / 36) % 2, 1., -1.)
        p = 100 * np.exp(path(e, tod, st, 1e-3, plant))
        o, c = p[:-1], p[1:]
        w = np.abs(g.normal(0, 5e-4, (2, len(ts))))
        v = np.exp(g.normal(0, .5, len(ts)) + (.5 * st if plant else 0)) * tod
        out[f"F{j}"] = pd.DataFrame(dict(open=o, high=np.maximum(o, c) * (1 + w[0]), low=np.minimum(o, c) * (1 - w[1]), close=c,
                                         volume=v, imb=g.normal(0, .1, len(ts)) if kind == "crypto" else np.nan), index=ts)
    return out


def check(kind: str) -> dict:
    res, few = {}, [(24, 3), (24, 12)]
    for lab, a in (("random_walk", 0.), ("planted", .15)):
        src = fake(kind, a)
        D, A, _ = panel(kind, TEST, src)
        full = phase(D, A, str(D.index.max().date()), few)
        res[lab] = {str(p): {k: v for k, v in separation(D, s, *p, cost(kind, "F")).items() if "share" not in k} for p, s in full.items()}
        S = {p: full[(24, 3) if p[1] <= 3 else (24, 12)] for p in PAIRS}
        r, _ = search(D, S, kind)
        res[lab]["rules"] = {k: {"median_break_even_bp": v["median_break_even_bp"], "read_net": v["by_net"]["read"], "read_bp": v["by_bp"]["read"]["break_even_bp"]} for k, v in r.items()}
    # Changing every bar after t must leave each measure at or before t as it was.
    d = src["F0"]
    cut, e = len(d) * 2 // 3 + 17, d.copy()
    e.iloc[cut:, :5] *= np.random.default_rng(3).uniform(.5, 1.5, (len(d) - cut, 1))
    a, b = measures(d, kind), measures(e, kind)
    past = a["i"].values < cut
    # Rolling sums leave rounding noise, hence the tolerance: one ten-thousandth of the spread of the measure.
    same = lambda c, m: bool(np.allclose(a.loc[m, c].values.astype(float), b.loc[m, c].values.astype(float), rtol=0, equal_nan=True,  # noqa: E731
                                         atol=1e-4 * np.nanstd(a.loc[m, c].values.astype(float)) + 1e-12))
    res["moved_by_the_future"] = [c for c in a.attrs["F"] + ["vol"] if not same(c, past)]
    res["targets_do_move"] = not same("y_12", past)
    # A target must stop where the measures of its own bar have already stopped.
    res["targets_older_than_13_bars_fixed"] = same("y_12", a["i"].values < cut - 13)
    return res


def cached(kind, end, folder):
    D, A, _ = panel(kind, end)
    tag = " ".join(f"{n}:{(D['sym'].values == n).sum()}" for n in D["sym"].cat.categories)
    path = Path(folder) / f"scores_{kind}_{end}.npz" if folder else None
    if path and path.exists():
        z = np.load(path)
        if "tag" in z and str(z["tag"]) == tag:
            return D, {p: z[f"{p[0]}_{p[1]}"] for p in PAIRS}
    S = phase(D, A, end)
    if path:
        np.savez(path, tag=tag, **{f"{m}_{h}": s for (m, h), s in S.items()})
    return D, S


def pair(p):
    return f"{p[0]}/{p[1]}"


def entry(sep: dict, second_half: dict) -> dict:
    """The rule of the pre-registration: the primary measure, then one phase family that earns on the half it was not chosen on."""
    m = bool(sep["D"] > 0 and sep["t"] >= J.ENTRY)
    return {"model": m, "strategies": m and max(second_half.values()) > 0}


def dev(kind, folder) -> tuple[dict, dict]:
    D, S = cached(kind, DEV, folder)
    c = np.mean([cost(kind, n) for n in names(kind)])
    table = {pair(p): separation(D, s, *p, c) for p, s in S.items()}
    res, fr = search(D, S, kind)
    half = {f: res[f]["by_net"]["read"]["net_sharpe"] for f in TWIN}
    main_ = table[pair(PRIMARY)]
    return ({"D": main_["D"], "t": main_["t"], "net_sharpe_second_half": half, "enters": entry(main_, half), "separation": table, "families": res},
            {"names": names(kind), "families": fr})


def read(fr, kind, start, end, inn) -> tuple[dict, pd.DataFrame]:
    if fr["names"] != names(kind):
        raise SystemExit("the list of instruments changed after the freeze")
    D, A, _ = panel(kind, end)
    S = phase(D, A, end)
    k = np.asarray(D["day"].values >= np.datetime64(start)) & np.asarray(D.index >= pd.Timestamp(start, tz="UTC"))
    D, S, y = D[k], {p: s[k] for p, s in S.items()}, YEAR[kind]
    c = np.mean([cost(kind, n) for n in fr["names"]])
    out, R, free = {"separation": {pair(p): separation(D, s, *p, c) for p, s in S.items()}, "strategies": {}}, {}, {}
    if inn["strategies"]:
        for f, z in fr["families"].items():
            days, g, c, t, R["long"] = rules(D, S, np.array(z["ci"], np.int64), np.array(z["cf"], float), kind)
            g, c, t = g.mean(0), c.mean(0), t.mean(0)
            R[f], free[f] = g - c, g
            out["strategies"][f] = card(g, c, t, y) | {"sharpe": float(E.sharpe(g - c, y)), "t": float(J.t_hac(g - c))}
        for f, w in TWIN.items():
            a, t = J.alpha(R[f], np.c_[free[w], R["long"]])             # against free trading: selling a twin that only pays fees is not skill
            out["strategies"][f] |= {"against": [w, "long"], "alpha_yearly": a * y, "t_alpha": t}
        out["strategies"] |= {"long": {"sharpe": float(E.sharpe(R["long"], y)), "t": float(J.t_hac(R["long"]))}, "days": len(days),
                              "months": len(np.unique(days.astype("datetime64[M]")))}
        R = {f: pd.Series(v, index=days) for f, v in R.items()}
    return out, pd.DataFrame(R)


def claims(res, inn) -> dict:
    """Same format as phase1_judge.claims; names not admitted do not appear."""
    d, s = res["separation"][pair(PRIMARY)], res["strategies"]
    out = {"model": {"family": "phase", "D": d["D"], "t": d["t"], "df": d["weeks"] - 1}} if inn["model"] else {}
    return out | {f: {"family": "strategy", "sharpe": s[f]["sharpe"], "t": s[f]["t"], "t_alpha": s[f]["t_alpha"], "df": s["months"] - 1, "phase": True}
                  for f in (TWIN if inn["strategies"] else ())}


def code() -> str:
    return J.digest(*(Path(__file__).parent / f"phase1_{n}.py" for n in ("intraday", "judge", "lib", "engine", "verdict")))


def reading(stage: str, kind: str, reader=read) -> dict:
    """One reading of 2023 or of the test, with every refusal of phase1_judge.main."""
    name, frozen = (lambda x: OUT / f"phase1_intraday_{x}_{kind}.json"), FROZEN / f"frozen_intraday_{kind}.json"
    load_, sha = (lambda p: json.loads(p.read_text(encoding="utf-8"))), code()
    d = load_(name("dev"))
    inn = d["enters"]
    if not any(inn.values()):
        raise SystemExit("this group did not enter: closed on development")
    V.admitted()                                                        # every group has its development before the first reading
    if d["frozen_sha256"] != J.digest(frozen):
        raise SystemExit("the frozen rules are not the published ones")
    if stage == "test":
        v = load_(name("val"))
        if f"intraday_{kind}" not in load_(OUT / "phase1_family.json")["groups"]:
            raise SystemExit("not in the family frozen by phase1_verdict.py")
        if v["code_sha256"] != sha:
            raise SystemExit("the code changed after the validation")
        go = {n for n, c in v["claims"].items() if J.passed(c)}
    with open(name(stage).with_suffix(".lock"), "x", encoding="utf-8") as f:  # before any number: an interrupted reading is a reading
        f.write(sha)
    res, R = reader(load_(frozen), kind, *((DEV, VAL) if stage == "val" else (VAL, TEST)), inn)
    res |= {"frozen_sha256": J.digest(frozen), "code_sha256": sha, "claims": claims(res, inn)}
    if stage == "test":                                                 # only what passed 2023 is shown
        keep = {x for f in go & set(TWIN) for x in (f, TWIN[f])} | {"long", "days", "months"}
        res["claims"] = {n: c for n, c in res["claims"].items() if n in go}
        res["separation"] = {pair(PRIMARY): res["separation"][pair(PRIMARY)]} if "model" in go else None
        res["strategies"] = {f: x for f, x in res["strategies"].items() if f in keep}
        R = R[[f for f in R if f in keep]]
    R.to_parquet(FROZEN / f"returns_{stage}_intraday_{kind}.parquet")
    name(stage).write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    return res


def main() -> int:
    ap = argparse.ArgumentParser(description="PHASE1 intraday: phases of one to four hours, trades of 5 to 60 minutes")
    ap.add_argument("stage", choices=["check", "dev", "nets", "val", "test"])
    ap.add_argument("kind", choices=list(GROUPS))
    ap.add_argument("--cache", default="", help="folder for the phase scores of the development sample")
    a = ap.parse_args()
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    warnings.filterwarnings("ignore", "Mean of empty slice|divide by zero|invalid value")  # first sessions, bars without trades
    nb.set_num_threads(min(4, nb.get_num_threads()))
    t0 = time.time()
    if a.stage in ("val", "test"):
        res = reading(a.stage, a.kind)
    else:
        if a.stage != "check" and list(OUT.glob("phase1_*val_*")):
            raise SystemExit("a validation was read: no group can be chosen again")
        if a.stage == "check":
            res = check(a.kind)
        elif a.stage == "nets":
            res = nets(*panel(a.kind, DEV), a.kind)
        else:
            res, fr = dev(a.kind, a.cache)
            frozen = FROZEN / f"frozen_intraday_{a.kind}.json"
            frozen.write_text(json.dumps(fr), encoding="utf-8")
            res["frozen_sha256"] = J.digest(frozen)
        (OUT / f"phase1_intraday_{a.stage}_{a.kind}.json").write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(res, indent=1), "seconds", round(time.time() - t0, 1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
