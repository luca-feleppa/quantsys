# FED1 (pre-reg in STATUS.md): after a scheduled Fed decision, does the dollar keep moving for four days in the direction of
# the short Treasury yields, enough to pay a retail trader who enters the day after?
#   signal   mean change of the 1 and 2-year Treasury yields on the day of the decision; no trade below MIN_MOVE
#   entry    first ECB reference rate after that day (14:10 Frankfurt): the announcement, 14:00 New York, is 18 hours old
#   exit     HOLD fixings later; basket of EUR, GBP and AUD against the dollar, equal weights: the three have a micro future
#   count | controls | read
import argparse
import hashlib
import io
import json
import os
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t as student

ROOT = Path(__file__).resolve().parents[2]
HOME, YIELDS, OUT = ROOT / "data" / "fed1", ROOT / "data" / "mend1" / "gsw.csv", ROOT / "results" / "vols"
SPAN, LATE, END = ("2022-05-01", "2026-09-30"), "2024-09-01", "2026-10-21"
HOLD, MIN_MOVE, COST, ALPHA, MIN_TRADES = 4, 2.0, 4.0, 0.05, 24         # fixings, bps of yield, bps of notional, one-sided, trades
STRONG = 26.0                                                           # gross bps a trade: half of the published 2016-20 effect left after entry
SHA = {"fomc.html": "ba8ac5706452e42b", "eurofxref-hist.csv": "23b4d93ba35389a3", "gsw.csv": "0f99ff4155d39835"}
MONTHS = {m: i + 1 for i, m in enumerate("January February March April May June July August September October November December".split())}


# Dollars of one unit of the basket, as logs in bps; up means a weaker dollar.
def dollar() -> pd.Series:
    x = pd.read_csv(HOME / "eurofxref-hist.csv", parse_dates=["Date"], index_col="Date")[["USD", "GBP", "AUD"]].apply(pd.to_numeric, errors="coerce").dropna().sort_index().loc[:END]
    logs = pd.concat([np.log(x["USD"]), np.log(x["USD"] / x["GBP"]), np.log(x["USD"] / x["AUD"])], axis=1)
    return 1e4 * logs.mean(axis=1)


def yields() -> pd.Series:
    raw = pd.read_csv(YIELDS, skiprows=9, parse_dates=["Date"], index_col="Date")[["SVENY01", "SVENY02"]].apply(pd.to_numeric, errors="coerce")
    return 100 * raw.dropna().sort_index().loc[:END].mean(axis=1)


# Second day of every scheduled two-day meeting in the official calendar.
def meetings() -> pd.DatetimeIndex:
    t = re.sub(r"[\s|]+", " ", re.sub(r"<[^>]+>", "|", (HOME / "fomc.html").read_text(encoding="utf-8", errors="replace")))
    out = []
    for y in range(2022, 2027):
        seg = t[t.index(f"{y} FOMC Meetings"):]
        seg = seg[:seg.index("FOMC Meetings", 30)] if "FOMC Meetings" in seg[30:] else seg
        for m, a, b in re.findall(r"\b([A-Z][a-z]+(?:/[A-Z][a-z]+)?) (\d{1,2})-(\d{1,2})\*? ", seg):
            last = next((k for k in MONTHS if k.startswith(m.split("/")[-1])), None)
            if last and (int(b) == int(a) + 1 or int(b) == 1):
                out.append(pd.Timestamp(y, MONTHS[last], int(b)))
    d = pd.DatetimeIndex(sorted(set(out)))
    return d[(d >= SPAN[0]) & (d <= SPAN[1])]


def trades() -> pd.DataFrame:
    fx, y, rows = dollar(), yields().diff(), {}
    for d in meetings():
        after = fx.index[fx.index > d]
        if d not in y.index or len(after) <= HOLD:
            continue
        rows[d] = {"signal": y[d], "entry": after[0], "exit": after[HOLD], "before": fx.index[fx.index <= d][-1]}
    r = pd.DataFrame.from_dict(rows, orient="index")
    return r[r["signal"].abs() >= MIN_MOVE]


# Higher yields, stronger dollar: the basket is sold.
def profit(r: pd.DataFrame, a: str, b: str) -> pd.Series:
    fx = dollar()
    return pd.Series(-np.sign(r["signal"].values) * (fx[r[b]].values - fx[r[a]].values), index=r.index)


def one_sided(x: pd.Series) -> dict:
    se = x.std(ddof=1) / len(x) ** 0.5
    return {"n": len(x), "mean_bps": float(x.mean()), "se": float(se), "p": float(student.sf(x.mean() / se, len(x) - 1)), "upper_95": float(x.mean() + student.ppf(0.95, len(x) - 1) * se)}


def judge(gross: pd.Series) -> dict:
    net, late = one_sided(gross - COST), gross[gross.index >= LATE] - COST
    verdict = "PASS" if net["p"] <= ALPHA and late.mean() > 0 else "REFUTED" if net["upper_95"] + COST < STRONG else "NOT_SHOWN"
    return {"net": net, "late_n": len(late), "late_net_bps": float(late.mean()), "verdict": verdict}


def count() -> dict:
    bad = [n for n, h in SHA.items() if hashlib.sha256((YIELDS if n == "gsw.csv" else HOME / n).read_bytes()).hexdigest()[:16] != h]
    if bad:
        raise SystemExit(f"not the registered files: {bad}")
    r, m = trades(), meetings()
    return {"meetings": len(m), "trades": len(r), "late": int((r.index >= LATE).sum()), "up": int((r["signal"] > 0).sum()), "mean_abs_signal_bps": round(float(r["signal"].abs().mean()), 1),
            "days_from_meeting_to_entry": sorted({int((a - d).days) for d, a in r["entry"].items()}), "verdict": "COUNTED" if len(r) >= MIN_TRADES else "NO_CONCLUSION"}


# (1) The announcement itself, from the last fixing before it to the entry, must move the dollar with the yields: signs, dates and units.
# (2) Pass rate on real four-day moves that touch no meeting, with an added effect.
def controls() -> dict:
    c, r, fx = count(), trades(), dollar().loc[SPAN[0]:SPAN[1]]
    hit = one_sided(profit(r, "before", "entry"))
    used = {k for d in meetings() for k in fx.index[(fx.index > d - pd.Timedelta(days=4)) & (fx.index <= d + pd.Timedelta(days=9))]}
    quiet = np.array([fx.iloc[k + HOLD] - fx.iloc[k] for k in range(0, len(fx) - HOLD) if not used & set(fx.index[k:k + HOLD + 1])])
    rng, rates = np.random.default_rng(0), {}
    for g in (0.0, COST, 10.0, 20.0, STRONG, 2 * STRONG):
        rates[str(g)] = float(np.mean([judge(pd.Series(rng.choice(quiet - quiet.mean(), len(r)) * rng.choice((-1, 1), len(r)) + g, index=r.index))["verdict"] == "PASS" for _ in range(2000)]))
    ok = c["verdict"] == "COUNTED" and hit["p"] <= 0.05 and rates[str(COST)] <= 0.07
    return {"count": c, "announcement": hit, "quiet_windows": len(quiet), "sd_quiet_bps": round(float(quiet.std()), 1), "pass_rate_by_gross_effect": rates, "verdict": "PASSED" if ok else "FAILED"}


def read() -> dict:
    count()
    if json.loads((OUT / "fed1_controls.json").read_text(encoding="utf-8"))["verdict"] != "PASSED":
        raise SystemExit("the controls have not passed")
    r = trades()
    g = profit(r, "entry", "exit")
    top = g.abs().nlargest(5).index
    return {"cost_bps": COST, "result": judge(g), "off_gate": {"up": one_sided(g[r["signal"] > 0]), "down": one_sided(g[r["signal"] < 0]), "without_five_largest": one_sided(g.drop(top)),
            "five_largest": {str(k.date()): round(float(g[k]), 1) for k in top}, "each_trade": {str(k.date()): [round(float(r.at[k, "signal"]), 1), round(float(v), 1)] for k, v in g.items()}}}


STAGES = {"count": count, "controls": controls, "read": read}


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        if isinstance(s, io.TextIOWrapper):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="FED1: four-day drift of the dollar after Fed decisions")
    ap.add_argument("stage", choices=list(STAGES))
    stage = ap.parse_args().stage
    path = OUT / f"fed1_{stage}.json"
    if stage != "count" and path.exists():
        raise SystemExit(f"{path} already exists: the stage is run once")
    res = STAGES[stage]()
    if stage != "count":
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(res, indent=2), encoding="utf-8")
        os.replace(tmp, path)
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
