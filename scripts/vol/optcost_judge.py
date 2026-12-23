# OPTCOST (pre-reg in STATUS.md): who earns the spread on Deribit BTC options, and what do takers really pay?
#   H1  the average maker keeps a positive margin one hour after the trade, net of the fee
#   H2  the average taker pays less than the 7.0% of premium that STRAT1 assumed
# Primary cell: options 12-48h from expiry, |log(K/F)|/sqrt(T in years) <= 0.2, block trades excluded.
#   count | val | test      count prints counts and coverage only; test needs an open val; val and test run once
# Units: BTC per BTC of notional. With V the mark and s = +1 when the taker buys:
#   maker net = s*(price - V(t+h) + hedge) - fee,   hedge = K*N(d2)*(1/F0 - 1/F1)  (inverse contract, fixed at t)
# The mark at t+h is NEVER looked up among later trades of the same option: whether an option trades again depends on
# what its price did. It is rebuilt for every trade alike from the smile of all trades of that expiry around t+h.
import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
from scipy import stats
from scipy.special import ndtr

ROOT = Path(__file__).resolve().parents[2]
SRC, OUT = ROOT / "data" / "deribit_trades_hist", ROOT / "results" / "vols"
SPLITS = {"val": ("2024-11-21", "2025-10-08"), "test": ("2025-10-21", "2026-10-21")}   # both ends included
CRASH = ("2025-10-09", "2025-10-20")                                    # in neither split, reported off gate
RESERVED_FROM = "20261022"
TENORS = {"12-48h": (12, 48), "2-9d": (48, 216), "9-45d": (216, 1080)}
PRIMARY, HORIZON, NEAR = "12-48h", "1h", 0.2
HORIZONS = {"5m": (300, 150), "1h": (3600, 900), "8h": (28800, 1800)}   # seconds after the trade, half-width of the smile window
FEE, FEE_CAP, PERP_TAKER = 0.0003, 0.125, 0.0005
ASSUMED_COST, MAX_COST, MIN_MARGIN = 0.070, 0.056, 0.02                 # shares of premium
ALPHA, HAC_LAG = 0.05, 5
MIN_TRADES, MIN_DAYS, MIN_COVERAGE = 50, {"val": 300, "test": 340}, 0.90
CONTROL_T, MAX_BIAS = 3.0, 0.005
Z_FIT, Z_SCALE, BEND, RIDGE, SHAPE_W, MIN_WEIGHT = 1.5, 0.5, 0.2, 0.02, 7200, 1.0
YEAR, BIG, MAX_INDEX_GAP = 365 * 86400.0, 10 ** 11, 120_000             # BIG in ms: longer than the whole archive
EPOCH = int(pd.Timestamp("2024-11-01").timestamp() * 1000)
PROCS = 2


class NoConclusion(Exception):
    pass


def require(ok, msg: str) -> None:
    if not ok:
        raise NoConclusion(msg)


def ms(x) -> int:
    return int(pd.Timestamp(x).timestamp() * 1000) - EPOCH


# ---- Black-76 in BTC ---------------------------------------------------------
def black(F, K, T, sig, call):
    sd = sig * np.sqrt(T)
    d2 = np.log(F / K) / sd - sd / 2
    c = ndtr(d2 + sd) - K / F * ndtr(d2)
    return np.where(call, c, c - 1 + K / F)


def bisect(f, lo: float, hi: float, n: int, steps: int = 40) -> np.ndarray:
    a, b = np.full(n, lo), np.full(n, hi)
    fa, fb = f(a), f(b)
    sign = np.sign(fb)
    for _ in range(steps):
        m = (a + b) / 2
        up = f(m) * sign > 0
        a, b = np.where(up, a, m), np.where(up, m, b)
    return np.where(fa * fb < 0, (a + b) / 2, np.nan)


# ---- one day of trades: forward, mark vol, moneyness ---------------------------
# The archive has the index but not the forward. `iv` is the vol of the TRADED price, so (price, iv) returns the
# forward; the median by expiry and hour gives the basis over the index.
def prepare_day(d: pd.DataFrame) -> pd.DataFrame:
    s = d["instrument_name"].str.extract(r"^BTC-(\d{1,2}[A-Z]{3}\d{2})-(\d+)-([CP])$")
    exp = pd.to_datetime(s[0], format="%d%b%y", utc=True) + pd.Timedelta(hours=8)

    def milli(x):
        return x.astype("datetime64[ms, UTC]").astype("int64") - EPOCH
    o = pd.DataFrame({"ts": milli(d["timestamp"]), "exp": milli(exp), "K": s[1].astype(float), "call": s[2] == "C",
                      "idx": d["index_price"], "p": d["price"], "mark": d["mark_price"], "iv": d["iv"] / 100, "a": d["amount"],
                      "s": np.where(d["direction"] == "buy", 1.0, -1.0), "block": d["block_trade_id"].notna()})
    o["T"] = (o["exp"] - o["ts"]) / 1000 / YEAR
    o = o[(o["T"] * 8760 >= 2) & (o["T"] * 8760 < TENORS["9-45d"][1])].reset_index(drop=True)
    q = o[(np.log(o["K"] / o["idx"]).abs() / np.sqrt(o["T"]) <= 0.5) & (o["iv"] > 0.01)]
    g = pd.Series(bisect(lambda x: black(q["idx"].values * np.exp(x), q["K"].values, q["T"].values, q["iv"].values, q["call"].values)
                         - q["p"].values, -0.05, 0.05, len(q)), index=q.index)
    o["solved"] = g.notna().astype(float)                               # NaN where no solution was asked for
    hour, ok = o["ts"] // 3_600_000, g.dropna().index
    by_hour = g[ok].groupby([o["exp"][ok], hour[ok]]).agg(["median", "count"])
    b = pd.Series(by_hour["median"].where(by_hour["count"] >= 5).reindex(pd.MultiIndex.from_arrays([o["exp"], hour])).values, o.index)
    b = b.fillna(o["exp"].map(g[ok].groupby(o["exp"][ok]).median())).fillna((g / o["T"]).median() * o["T"]).fillna(0.0)
    o["basis"] = b
    o["F"] = o["idx"] * np.exp(b)
    o["z"] = np.log(o["K"] / o["F"]) / np.sqrt(o["T"])
    w = (o["z"].abs() <= Z_FIT).values
    x = o[w]
    o["sig"] = np.nan
    o.loc[w, "sig"] = bisect(lambda v: black(x["F"].values, x["K"].values, x["T"].values, v, x["call"].values) - x["mark"].values,
                             0.01, 5.0, len(x))
    return o


def load_file(path) -> pd.DataFrame:
    return prepare_day(pd.read_parquet(path))


def files(a: str, b: str) -> list:                                      # one extra day: marks after the last trades
    days = pd.date_range(a, pd.Timestamp(b) + pd.Timedelta(days=1)).strftime("%Y%m%d")
    return [SRC / f"option_trades_{d}.parquet" for d in days if d < RESERVED_FROM]


def load(a: str, b: str) -> pd.DataFrame:
    with ProcessPoolExecutor(PROCS) as ex:
        return pd.concat(list(ex.map(load_file, files(a, b), chunksize=10)), ignore_index=True)


# ---- the smile around any instant ---------------------------------------------
# sigma(z) = level + b*z + c*(sqrt(z^2 + BEND^2) - BEND), weighted towards the money. Slopes come from +-2h, the level
# from the narrow window: a symmetric window has no lag, so the rebuilt mark is not biased by a drifting vol.
class Smile:
    def __init__(self, d: pd.DataFrame, group: np.ndarray):
        m = np.isfinite(d["sig"].values)
        key, z, y = group[m].astype("int64") * BIG + d["ts"].values[m], d["z"].values[m], d["sig"].values[m]
        o = np.argsort(key, kind="stable")
        z, y = z[o], y[o]
        q, w = self.bend(z), np.exp(-z ** 2 / (2 * Z_SCALE ** 2))
        self.key = key[o]
        cols = [w, w * z, w * q, w * z * z, w * z * q, w * q * q, w * y, w * z * y, w * q * y]
        self.sums = np.vstack([np.zeros(9), np.cumsum(np.column_stack(cols), axis=0)])

    @staticmethod
    def bend(z):
        return np.sqrt(z ** 2 + BEND ** 2) - BEND

    def window(self, group, t, half_s: float) -> np.ndarray:
        k, h = group.astype("int64") * BIG + t, int(half_s * 1000)
        return self.sums[np.searchsorted(self.key, k + h, "right")] - self.sums[np.searchsorted(self.key, k - h, "left")]

    def slopes(self, group, t):
        w, z, q, zz, zq, qq, y, zy, qy = self.window(group, t, SHAPE_W).T
        w = np.maximum(w, 1e-9)
        a, b, c = zz - z * z / w + RIDGE, zq - z * q / w, qq - q * q / w + RIDGE
        u, v = zy - z * y / w, qy - q * y / w
        det = a * c - b * b
        return (c * u - b * v) / det, (a * v - b * u) / det

    @classmethod
    def value(cls, sums, slopes, z):
        w, sz, sq, y = sums[:, 0], sums[:, 1], sums[:, 2], sums[:, 6]
        ok, (b, c) = w >= MIN_WEIGHT, slopes
        w = np.where(ok, w, 1.0)
        return np.where(ok, np.maximum((y - b * sz - c * sq) / w + b * z + c * cls.bend(z), 0.01), np.nan)


class Tape:
    def __init__(self, d: pd.DataFrame):
        self.d = d = d.sort_values("ts", kind="stable").reset_index(drop=True)
        self.exp = pd.factorize(d["exp"])[0]
        self.opt = pd.factorize(pd.MultiIndex.from_arrays([d["exp"], d["K"], d["call"]]))[0]
        self.smile, self.own = Smile(d, self.exp), Smile(d, self.opt)
        self.opt_key = self.opt.astype("int64") * BIG + d["ts"].values
        self.by_opt = np.argsort(self.opt_key, kind="stable")

    # Market at t+h for the trades `i`: forward, vol at the strike, time left. No price of the trade enters here.
    def later(self, i: np.ndarray, h: str) -> dict:
        d, (lag, half) = self.d, HORIZONS[h]
        ts, x, g = d["ts"].values, d.iloc[i], self.exp[i]
        t = x["ts"].values + lag * 1000
        j = np.searchsorted(ts, t, "left")
        a, b = np.maximum(j - 1, 0), np.minimum(j, len(ts) - 1)
        near = (np.minimum(t - ts[a], np.abs(ts[b] - t)) <= MAX_INDEX_GAP) & (j < len(ts))
        F = np.where(near, np.interp(t, ts, d["idx"].values), np.nan) * np.exp(x["basis"].values)
        T = x["T"].values - lag / YEAR
        z = np.log(x["K"].values / F) / np.sqrt(T)
        return {"F": F, "T": T, "sig": Smile.value(self.smile.window(g, t, half), self.smile.slopes(g, t), z)}

    # For each trade, the trade of the same option nearest to t+h, if one falls inside the smile window.
    def next_same(self, i: np.ndarray, h: str) -> tuple[np.ndarray, np.ndarray]:
        (lag, half), k = HORIZONS[h], self.opt_key[self.by_opt]
        t = self.opt_key[i] + lag * 1000
        j = np.searchsorted(k, t, "left")
        a, b = np.maximum(j - 1, 0), np.minimum(j, len(k) - 1)
        n = np.where(np.abs(k[a] - t) < np.abs(k[b] - t), a, b)
        ok = np.abs(k[n] - t) <= half * 1000
        return self.by_opt[n], ok & np.isfinite(self.d["sig"].values[self.by_opt[n]])

    # Vol rebuilt at the instant of the trades `j` with the trades of their own option removed from the level.
    def leave_out(self, j: np.ndarray, h: str) -> np.ndarray:
        g, t, half = self.exp[j], self.d["ts"].values[j], HORIZONS[h][1]
        level = self.smile.window(g, t, half) - self.own.window(self.opt[j], t, half)
        return Smile.value(level, self.smile.slopes(g, t), self.d["z"].values[j])


# ---- cells and daily series -----------------------------------------------------
def cell(d: pd.DataFrame, tenor: str, near: bool, a: str, b: str) -> np.ndarray:
    h, z, ts, (lo, hi) = d["T"].values * 8760, np.abs(d["z"].values), d["ts"].values, TENORS[tenor]
    m = (h >= lo) & (h < hi) & ((z <= NEAR) if near else ((z > NEAR) & (z <= 1.0))) & ~d["block"].values
    return np.flatnonzero(m & (ts >= ms(a)) & (ts < ms(pd.Timestamp(b) + pd.Timedelta(days=1))))


def day_of(d, i) -> np.ndarray:
    return d["ts"].values[i] // 86_400_000


# Per-trade amounts in BTC, before the daily aggregation. `ok` marks the trades whose later mark could be rebuilt.
def markout(tape: Tape, i: np.ndarray, h: str) -> pd.DataFrame:
    x, n = tape.d.iloc[i], tape.later(i, h)
    F, K, T, sig, call, s, p, mark = (x[c].values for c in ("F", "K", "T", "sig", "call", "s", "p", "mark"))
    sd = sig * np.sqrt(T)
    d2 = np.log(F / K) / sd - sd / 2
    q = K * np.where(call, ndtr(d2), -ndtr(-d2))                        # USD of inverse contract that offsets one option
    move = s * (black(n["F"], K, n["T"], n["sig"], call) - mark - q * (1 / F - 1 / n["F"]))
    half, fee = s * (p - mark), np.minimum(FEE, FEE_CAP * p)
    r = pd.DataFrame({"day": day_of(tape.d, i), "s": s, "a": x["a"].values, "prem": mark,
                      "vega": np.exp(-(d2 + sd) ** 2 / 2) / np.sqrt(2 * np.pi) * np.sqrt(T) / 100, "half": half, "fee": fee,
                      "impact": move, "net": half - move - fee, "hedge_fee": 2 * PERP_TAKER * np.abs(q) / F})
    r["ok"] = np.isfinite(r["net"].values)
    return r


# Amount-weighted sums within the day, then a ratio per day: every day counts once.
def daily(r: pd.DataFrame, col: str, unit: str = "prem") -> pd.Series:
    g = pd.DataFrame({"day": r["day"], "x": r[col] * r["a"], "u": r[unit] * r["a"]}).groupby("day")
    e = g.sum()
    return (e["x"] / e["u"])[g.size() >= MIN_TRADES]


def mean_test(x: pd.Series, null: float = 0.0) -> dict:                 # Bartlett weights
    n, m = len(x), float(x.mean())
    if n <= HAC_LAG:
        return {"days": n, "mean": m, "se": float("inf"), "t": 0.0, "p_above": 0.5, "median_day": m}
    e = x.values - m
    var = float(e @ e) / n + sum(2 * (1 - j / (HAC_LAG + 1)) * float(e[j:] @ e[:-j]) / n for j in range(1, HAC_LAG + 1))
    se = float(np.sqrt(max(var, 1e-18) / n))
    return {"days": n, "mean": m, "se": se, "t": (m - null) / se, "p_above": float(stats.norm.sf((m - null) / se)), "median_day": float(x.median())}


def summary(tape: Tape, tenor: str, h: str, a: str, b: str, near: bool = True) -> dict:
    r = markout(tape, cell(tape.d, tenor, near, a, b), h)
    k = r[r["ok"]]
    out = {"trades": len(r), "coverage": float(k["a"].sum() / max(r["a"].sum(), 1e-9))}
    out["share_of_premium"] = {c: mean_test(daily(k, c)) for c in ("half", "fee", "impact", "net")}
    out["vol_points"] = {c: float(daily(k, c, "vega").mean()) for c in ("half", "fee", "impact", "net")}
    miss = r[~r["ok"]]                                                  # pooled: too few a day for a daily mean
    out["half_spread_if_not_rebuilt"] = float((miss["half"] * miss["a"]).sum() / max((miss["prem"] * miss["a"]).sum(), 1e-12))
    out["net_after_own_perp_hedge"] = float((daily(k, "net") - daily(k, "hedge_fee")).mean())
    out["net_when_taker"] = {n: float(daily(k[k["s"] == v], "net").mean()) for n, v in (("buys", 1.0), ("sells", -1.0))}
    return out


# Signed error of the rebuilt mark on the options that DID trade again: it must not depend on the side the taker took.
def rebuild_error(tape: Tape, i: np.ndarray, h: str) -> dict:
    j, ok = tape.next_same(i, h)
    i, j = i[ok], j[ok]
    x, d = tape.d.iloc[i], tape.d.iloc[j]
    err = x["s"].values * (black(d["F"].values, d["K"].values, d["T"].values, tape.leave_out(j, h), d["call"].values) - d["mark"].values)
    r = pd.DataFrame({"day": day_of(tape.d, i), "a": x["a"].values, "prem": x["mark"].values, "err": err})[np.isfinite(err)]
    return {"share_checked": len(r) / max(len(ok), 1), **mean_test(daily(r, "err"))}


# Positive control: MIN_MARGIN added on odd days only must be detected against the even ones. The true margin is common to
# both groups and cancels, so the control can pass, or fail for lack of power, whether makers earn or lose.
def planted(net: pd.Series) -> dict:
    odd = net.index.values % 2
    x = net + MIN_MARGIN * odd
    return mean_test(2 * (x - x.mean()) * (2 * odd - 1))


def holm(p: dict) -> dict:
    out, alive = {}, True
    for i, h in enumerate(sorted(p, key=p.get)):
        alive = alive and p[h] <= ALPHA / (len(p) - i)
        out[h] = bool(alive)
    return out


def judge(tape: Tape, split: str, val: dict | None = None) -> dict:
    i = cell(tape.d, PRIMARY, True, *SPLITS[split])
    r = markout(tape, i, HORIZON)
    k = r[r["ok"]]
    net, half = daily(k, "net"), daily(r, "half")
    coverage = float(k["a"].sum() / max(r["a"].sum(), 1e-9))
    require(min(len(net), len(half)) >= MIN_DAYS[split], f"only {len(net)} days with {MIN_TRADES} trades")
    require(coverage >= MIN_COVERAGE, f"later mark rebuilt for {coverage:.3f} of the amount")
    err, h1, h2 = rebuild_error(tape, i, HORIZON), mean_test(net), mean_test(half)
    require(err["days"] >= MIN_DAYS[split] / 2 and abs(err["mean"]) + 1.645 * err["se"] <= MAX_BIAS, f"rebuilt marks lean to one side: {err}")
    seen = planted(net)
    require(seen["t"] >= CONTROL_T, f"a planted margin of {MIN_MARGIN} is not detected: {seen}")
    require(h2["t"] > -CONTROL_T, f"takers trade better than the mark, the side may be inverted: {h2}")
    h2["p_below_assumed"] = 1 - mean_test(half, ASSUMED_COST)["p_above"]
    res = {"n_trades": len(r), "coverage": coverage, "control_rebuild": err, "control_planted": seen, "H1_maker_net": h1, "H2_taker_half_spread": h2}
    if val is None:
        res["outcome"] = {"H1": "ADVANCE" if h1["mean"] >= MIN_MARGIN else ("CLOSED" if h1["mean"] <= 0 else "NOT_MATERIAL"),
                          "H2": "ADVANCE" if h2["mean"] <= MAX_COST else "STOP"}
        return res
    live = {h: val["outcome"][h] == "ADVANCE" for h in ("H1", "H2")}
    p = {"H1": h1["p_above"] if live["H1"] else 1.0, "H2": h2["p_below_assumed"] if live["H2"] else 1.0}
    rejected, size = holm(p), {"H1": h1["mean"] >= MIN_MARGIN, "H2": h2["mean"] <= MAX_COST}
    res["p"], res["outcome"] = p, {h: ("PASS" if rejected[h] and size[h] else "FAIL") if live[h] else "NOT_TESTED" for h in live}
    return res


def off_gate(tape: Tape, a: str, b: str) -> dict:
    out = {f"{t} {h}": summary(tape, t, h, a, b) for t in TENORS for h in HORIZONS}
    return out | {f"{t} {HORIZON} away from the money": summary(tape, t, HORIZON, a, b, near=False) for t in TENORS}


# Counts only: no spread, no markout, no comparison between a price and a mark.
def count() -> dict:
    out = {}
    for split, (a, b) in SPLITS.items():
        tape = Tape(load(a, b))
        d = tape.d
        out[split] = {"rows": len(d), "forward_solved_share": float(d["solved"].mean()),
                      "mark_vol_solved_share": float(np.isfinite(d["sig"][d["z"].abs() <= NEAR]).mean())}
        for t in TENORS:
            i = cell(d, t, True, a, b)
            n, w = pd.Series(day_of(d, i)).value_counts(), d["a"].values[i]
            hours = pd.Series(d["ts"].values[i] // 3_600_000).drop_duplicates()
            c = {"trades": len(i), "days_with_min_trades": int((n >= MIN_TRADES).sum()), "median_per_day": float(n.median()),
                 "active_hours_per_day": float((hours // 24).value_counts().mean()), "coverage_by_amount": {}, "same_option_trades_again": {}}
            for h in HORIZONS:
                f = tape.later(i, h)
                good = np.isfinite(f["F"] * f["sig"] * d["sig"].values[i])
                c["coverage_by_amount"][h] = float(w[good].sum() / w.sum())
                c["same_option_trades_again"][h] = float(tape.next_same(i, h)[1].mean())
            out[split][t] = c
    return out


def report(stage: str) -> Path:
    return OUT / f"optcost_{stage}.json"


def run(stage: str) -> dict:
    if stage == "count":
        return count()
    if report(stage).exists():
        raise SystemExit(f"{report(stage)} already exists: the stage is run once")
    val = None
    if stage == "test":
        val = json.loads(report("val").read_text(encoding="utf-8")) if report("val").exists() else {"outcome": {}}
        if "ADVANCE" not in val["outcome"].values():
            raise SystemExit("val has not advanced any hypothesis: test not authorized")
    tape = Tape(load(*SPLITS[stage]))
    try:
        res = judge(tape, stage, val)
    except NoConclusion as e:
        res = {"outcome": {"H1": "NO_CONCLUSION", "H2": "NO_CONCLUSION"}, "failed_control": str(e)}
    res["off_gate"] = off_gate(tape, *SPLITS[stage])
    if stage == "test":
        res["off_gate"]["crash days"] = summary(Tape(load(*CRASH)), PRIMARY, HORIZON, *CRASH)
    report(stage).write_text(json.dumps(res, indent=2), encoding="utf-8")
    return res


if __name__ == "__main__":
    for _st in (sys.stdout, sys.stderr):
        _st.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="OPTCOST: maker margin and taker cost on Deribit BTC options")
    ap.add_argument("stage", choices=["count", "val", "test"])
    print(json.dumps(run(ap.parse_args().stage), indent=1))
