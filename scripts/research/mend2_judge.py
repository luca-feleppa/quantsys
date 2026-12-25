# MEND2 (pre-reg in STATUS.md): the MEND1 rule, unchanged, on two countries never looked at. One hypothesis: the equal-weight
# basket of Japan (Ministry of Finance par curve) and Sweden (Riksbank 10-year yield), 2000-01 to 2026-09.
# Window return: buy a 10-year par bond at the close of the fourth-last trading day of the month, sell it at the last close.
# PASS needs all three:
#   A    window return minus funding minus COST is positive
#   B    window return is above what the same bond earns in three average days of the rest of that month
#   C    the mean net return since RECENT is positive: MEND1 passed on a sample whose last years were empty
#   download | count | controls | read
# `controls` tests the clock of the data and the procedure on relocated noise, and never prints a month-end return.
import argparse
import hashlib
import io
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from scripts.research.mend1_judge import ALPHA, COST, DAYS, MIN_DAYS, MIN_MONTHS, one_sided, write  # noqa: E402

HOME, ECB10, OUT = ROOT / "data" / "mend2", ROOT / "data" / "mend1" / "ecb10.csv", ROOT / "results" / "vols"
MOF = "https://www.mof.go.jp/english/policy/jgbs/reference/interest_rate/historical/jgbcme_all.csv"
RIKSBANK = "https://api.riksbank.se/swea/v1/Observations/{s}/1999-01-01/2026-09-30"
SERIES = {"se10": "SEGVB10YC", "se_rate": "SECBREPOEFF"}
SPAN, RECENT, END = ("2000-01", "2026-09"), "2021-01", "2026-09-30"
COUPONS = {"JP": 2, "SE": 1}                                            # payments a year, also the compounding of the yield
MAX_MOVE = 60.0                                                         # bps a day
RUNS, MIN_POWER, MAX_SIZE = 1000, 0.80, 0.07                            # simulations, accepted power at 14 bps gross and size at the cost
SHA = {HOME / "jp.csv": "7147d0734d175a44", HOME / "se10.json": "72e082f7e530e6e1", HOME / "se_rate.json": "edd79c1041454fd4", ECB10: "ee2f1cfa6be21f76"}
# Gross effect in bps, (Japan, Sweden) until 2020 and (Japan, Sweden) since 2021: how often would the gate pass?
SCENARIOS = {"none": (0, 0, 0, 0), "cost_only": (4, 4, 4, 4), "gross_7": (7, 7, 7, 7), "gross_9": (9, 9, 9, 9), "gross_12": (12, 12, 12, 12), "gross_14": (14, 14, 14, 14),
             "gross_14_dead_since_2021": (14, 14, 0, 0), "sweden_only_14": (0, 14, 0, 14)}


def report(stage: str) -> Path:
    return OUT / f"mend2_{stage}.json"


# Yields in percent. `y_end` is the yield one year down the curve, used to roll the bond; Sweden quotes one benchmark
# bond, whose own ageing is already in its yield, so it is not rolled.
def curve(c: str) -> pd.DataFrame:
    if c == "JP":
        raw = pd.read_csv(HOME / "jp.csv", skiprows=1)
        raw.index = pd.to_datetime(raw["Date"], errors="coerce", format="%Y/%m/%d")
        y = raw.loc[raw.index.notna(), ["1Y", "9Y", "10Y"]].apply(pd.to_numeric, errors="coerce")
    else:
        s = {k: pd.DataFrame(json.loads((HOME / f"{k}.json").read_text(encoding="utf-8"))) for k in SERIES}
        ten, rate = (pd.Series(v["value"].values, index=pd.to_datetime(v["date"])).sort_index() for v in s.values())
        y = pd.concat([rate.reindex(ten.index, method="ffill"), ten, ten], axis=1)
        y = y[~((y.index.month == 12) & y.index.day.isin((24, 31)))]    # closed in Stockholm
    y.columns = ["fund", "y_end", "y10"]
    return y.dropna().sort_index().loc[:END]


# Value per unit of face, coupons accrued included, `dt` years after issue, of a 10-year bond with that coupon.
def price(coupon: float, y: float, dt: float, f: int) -> float:
    t = np.arange(1, 10 * f + 1) / f - dt
    v = (1 + y / 100 / f) ** (-f * t)
    return float(coupon / 100 / f * v.sum() + v[-1])


# Log return in bps, net of funding, of the par bond bought at close a and sold at close b.
def hold(y: pd.DataFrame, a: pd.Timestamp, b: pd.Timestamp, f: int) -> float:
    dt = (b - a).days / 365
    end = y.at[b, "y10"] - dt * (y.at[b, "y10"] - y.at[b, "y_end"])
    return 1e4 * np.log(price(y.at[a, "y10"], end, dt, f)) - 100 * dt * y.at[a, "fund"]


# One row a month: window return, and the return of three average days between the previous month end and the window.
def months(y: pd.DataFrame, f: int) -> pd.DataFrame:
    by = {m: g.index for m, g in y.groupby(y.index.to_period("M"))}
    rows = {}
    for m in pd.period_range(*SPAN, freq="M"):
        d, prev = by.get(m, ()), by.get(m - 1, ())
        if len(d) < MIN_DAYS or len(prev) == 0:
            continue
        buy = d[-1 - DAYS]
        rows[m] = {"window": hold(y, buy, d[-1], f), "rest": hold(y, prev[-1], buy, f) * DAYS / (len(d) - DAYS)}
    return pd.DataFrame.from_dict(rows, orient="index")


# Equal weights, only the months in which both countries count.
def basket() -> pd.DataFrame:
    a, b = (months(curve(c), f) for c, f in COUPONS.items())
    return ((a + b) / 2).dropna()


# A PASS is called a replication only if Japan, the one country that does not follow the euro area, covers the cost by itself.
def reading(verdict: str, japan_window: pd.Series) -> str:
    return "NOT_SHOWN" if verdict != "PASS" else "REPLICATED" if japan_window.mean() > COST else "SWEDEN_FOLLOWS_THE_EURO_AREA"


def judge(m: pd.DataFrame) -> dict:
    net = m["window"] - COST
    a, b, recent = one_sided(net.values), one_sided((m["window"] - m["rest"]).values), net[net.index >= pd.Period(RECENT)]
    p = max(a["p"], b["p"])
    return {"months": len(m), "A_net": a, "B_above_rest": b, "p": p, "C_net_since_recent": one_sided(recent.values) | {"months": len(recent)},
            "net_sharpe": float(net.mean() / net.std(ddof=1) * 12 ** 0.5),
            "verdict": "PASS" if p <= ALPHA and recent.mean() > 0 else "NOT_SHOWN"}


def count() -> dict:
    changed = [p.name for p, h in SHA.items() if hashlib.sha256(p.read_bytes()).hexdigest()[:16] != h]
    if changed:
        raise SystemExit(f"not the registered files: {changed}")
    out, want = {}, len(pd.period_range(*SPAN, freq="M"))
    for c, f in COUPONS.items():
        y = curve(c).loc[SPAN[0]:]
        move = y["y10"].diff().abs() * 100
        out[c] = {"first": str(y.index[0].date()), "last": str(y.index[-1].date()), "days": len(y), "months": len(months(curve(c), f)), "of": want,
                  "moves_too_large": int((move > MAX_MOVE).sum()), "unchanged_days": round(float((move == 0).mean()), 3),
                  "december_ends": sorted({str(g.index[-1].date())[5:] for _, g in y[y.index.month == 12].groupby(y[y.index.month == 12].index.year)})}
    n = len(basket())
    return out | {"basket_months": n, "verdict": "COUNTED" if n >= MIN_MONTHS * want and not any(v["moves_too_large"] for v in out.values()) else "NO_CONCLUSION"}


# Days far from both month ends: the only ones the controls may use.
def far(y: pd.DataFrame) -> pd.Series:
    d = y["y10"].diff() * 100
    keep = [i for _, g in y.groupby(y.index.to_period("M")) if len(g) >= MIN_DAYS for i in g.index[3:-8]]
    return d.loc[keep].dropna()


# (1) Sweden must move with the euro area on the same day, not a day before or after: a late or early quote would shift the window.
# (2) On daily moves drawn from far days, month end holding no effect must rarely pass and 14 bps must usually pass.
def controls() -> dict:
    counted, y = count(), {c: curve(c) for c in COUPONS}
    e = pd.read_csv(ECB10, parse_dates=["TIME_PERIOD"], index_col="TIME_PERIOD")["OBS_VALUE"]
    both = pd.concat([y["SE"]["y10"], e], axis=1, keys=["se", "eu"]).dropna().loc[SPAN[0]:END].diff().dropna()
    clock = {str(k): float(both["se"].corr(both["eu"].shift(k))) for k in (-1, 0, 1)}
    moves = pd.concat({c: far(v.loc[SPAN[0]:]) for c, v in y.items()}, axis=1).dropna()
    dur = np.array([price_slope(c, y[c]) for c in COUPONS])
    span, rng, n_rest = pd.period_range(*SPAN, freq="M"), np.random.default_rng(0), 18
    by_year = {k: -(g - g.mean()).values * dur for k, g in moves.groupby(moves.index.year)}
    passed, replicated = dict.fromkeys(SCENARIOS, 0), dict.fromkeys(SCENARIOS, 0)
    recent = np.asarray(span >= pd.Period(RECENT))[:, None]
    for _ in range(RUNS):                                               # each month draws its days from its own year
        r = np.concatenate([by_year[k][rng.integers(0, len(by_year[k]), (int((span.year == k).sum()), DAYS + n_rest))] for k in by_year])
        w, rest = r[:, :DAYS].sum(1), r[:, DAYS:].sum(1) * DAYS / n_rest
        for name, e in SCENARIOS.items():
            each = w + np.where(recent, e[2:], e[:2])
            v = judge(pd.DataFrame({"window": each.mean(1), "rest": rest.mean(1)}, index=span))["verdict"]
            passed[name] += (v == "PASS") / RUNS
            replicated[name] += (reading(v, pd.Series(each[:, 0])) == "REPLICATED") / RUNS
    good = counted["verdict"] == "COUNTED" and clock["0"] > max(clock["-1"], clock["1"]) and passed["gross_14"] >= MIN_POWER and passed["cost_only"] <= MAX_SIZE
    return {"count": counted, "clock": clock, "far_days": len(moves), "pass_rate": passed, "called_replication": replicated,
             "verdict": "PASSED" if good else "FAILED"}


# Price change in bps for one basis point of yield, at the median yield.
def price_slope(c: str, y: pd.DataFrame) -> float:
    m, f = float(y.loc[SPAN[0]:, "y10"].median()), COUPONS[c]
    return -1e4 * (price(m, m + 0.01, 0, f) - 1)


def off_gate() -> dict:
    def look(m):
        w, five = m["window"], m["window"].abs().nlargest(5).index
        eras = {k: one_sided((w[(w.index.year >= a) & (w.index.year <= b)] - COST).values) for k, (a, b) in {"2000-2009": (2000, 2009), "2010-2020": (2010, 2020), "2021-2026": (2021, 2026)}.items()}
        return {"net_by_era": eras, "net_without_five_largest": one_sided((w.drop(five) - COST).values), "five_largest": {str(k): round(float(w[k]), 1) for k in five},
                "gross_by_year": {str(k): round(float(v), 1) for k, v in w.groupby(w.index.year).mean().items()}, "autocorrelation_1": float(w.autocorr(1)), "share_positive": float((w > 0).mean())}
    each = {c: months(curve(c), f) for c, f in COUPONS.items()}
    return {"basket": look(basket())} | {c: judge(m) | look(m) for c, m in each.items()}


def read() -> dict:
    if not report("controls").exists() or json.loads(report("controls").read_text(encoding="utf-8"))["verdict"] != "PASSED":
        raise SystemExit("the controls have not passed")
    count()
    j = judge(basket())
    return {"cost_bps": COST, "basket": j, "reading": reading(j["verdict"], months(curve("JP"), COUPONS["JP"])["window"]), "off_gate": off_gate()}


# Rows after END belong to a reserved sample: they are dropped before touching the disk.
def download() -> dict:
    import requests                                                     # noqa: PLC0415
    HOME.mkdir(parents=True, exist_ok=True)
    for name, url in ({"jp": MOF} | {k: RIKSBANK.format(s=s) for k, s in SERIES.items()}).items():
        r = requests.get(url, timeout=60)
        r.raise_for_status()
        if name == "jp":
            lines = r.content.decode("utf-8-sig", errors="replace").splitlines()
            days = pd.to_datetime([x.split(",")[0] for x in lines[2:]], errors="coerce", format="%Y/%m/%d")
            kept = lines[:2] + [x for x, d in zip(lines[2:], days) if pd.notna(d) and d <= pd.Timestamp(END)]
            (HOME / "jp.csv").write_bytes(("\n".join(kept) + "\n").encode())
        else:
            (HOME / f"{name}.json").write_bytes(r.content)
    return {"files": sorted(p.name for p in HOME.iterdir())}


STAGES = {"download": download, "count": count, "controls": controls, "read": read}


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        if isinstance(s, io.TextIOWrapper):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="MEND2: month-end return of 10-year government bonds, Japan and Sweden")
    ap.add_argument("stage", choices=list(STAGES))
    stage = ap.parse_args().stage
    if stage in ("controls", "read") and report(stage).exists():
        raise SystemExit(f"{report(stage)} already exists: the stage is run once")
    if stage == "download" and report("controls").exists():
        raise SystemExit("the data are fixed before the controls")
    res = STAGES[stage]()
    if stage in ("controls", "read"):
        write(report(stage), res)
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
