# TF1 (pre-reg in STATUS.md): do S&P 500 options that settle at the opening of the third Friday still push the market up
# during the night before and let it fall back during the day, as published for 2003-2021?
#   trade    long from Thursday's close to Friday's open, short from Friday's open to Friday's close; two round trips
#   data     daily bars of a US total-market ETF (VTI): opening and closing prices, adjusted for dividends
#   count | controls | read
# Data provider's terms: private, non-commercial analysis; the bars are never published, only the results.
import argparse
import hashlib
import io
import json
import os
import sys
import urllib.request
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t as student

ROOT = Path(__file__).resolve().parents[2]
FILE, OUT = ROOT / "data" / "tf1" / "vti.json", ROOT / "results" / "vols"
URL = "https://eodhd.com/api/eod/VTI.US?from=2002-12-01&to=2026-10-21&api_token=demo&fmt=json"
SHA = "00ae1be841cf178b"
OLD, NEW, KNOWN = ("2003-01-01", "2021-12-31"), ("2022-01-01", "2026-10-21"), "2023-10-01"     # KNOWN: after the press article
COST, ALPHA, PUBLISHED, MIN_EVENTS = 5.0, 0.05, 24.0, 50                # bps: 4 of trading, 1 of the night's interest a future does not earn; published net gain


def download() -> dict:
    FILE.parent.mkdir(parents=True, exist_ok=True)
    if FILE.exists():
        raise SystemExit(f"{FILE} already exists")
    FILE.write_bytes(urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "research-client/1.0"}), timeout=60).read())
    return {"sha256": hashlib.sha256(FILE.read_bytes()).hexdigest()[:16]}


def bars() -> pd.DataFrame:
    if hashlib.sha256(FILE.read_bytes()).hexdigest()[:16] != SHA:
        raise SystemExit("vti.json is not the registered file")
    d = pd.DataFrame(json.loads(FILE.read_text(encoding="utf-8")))
    d["date"] = pd.to_datetime(d["date"])
    return d.set_index("date").sort_index().loc[:NEW[1]]


# Bps of the two legs for every Friday: night (previous close to open, dividends added back) and day (open to close).
def fridays(d: pd.DataFrame) -> pd.DataFrame:
    factor = d["adjusted_close"] / d["close"]
    night = 1e4 * (d["open"] * factor / d["adjusted_close"].shift(1) - 1)
    day = 1e4 * (d["close"] / d["open"] - 1)
    r = pd.DataFrame({"night": night, "day": day, "gap": d.index.to_series().diff().dt.days})
    r = r[r.index.dayofweek == 4].dropna()
    r["third"] = (r.index.day >= 15) & (r.index.day <= 21)
    return r.assign(gain=r["night"] - r["day"])


# A third Friday on which the market is closed settles on Thursday: it is not in the bars and it is not replaced.
def events(span: tuple[str, str], third: bool = True) -> pd.DataFrame:
    r = fridays(bars()).loc[span[0]:span[1]]
    return r[r["third"] == third]


def one_sided(x: pd.Series) -> dict:
    se = x.std(ddof=1) / len(x) ** 0.5
    return {"n": len(x), "mean_bps": float(x.mean()), "se": float(se), "p": float(student.sf(x.mean() / se, len(x) - 1)), "upper_95": float(x.mean() + student.ppf(0.95, len(x) - 1) * se)}


# Third Fridays against the others (Welch): any Friday may earn more by night than by day, only the expiry makes a spike.
def contrast(x: pd.Series, y: pd.Series) -> dict:
    a, b = x.var(ddof=1) / len(x), y.var(ddof=1) / len(y)
    se, gap = (a + b) ** 0.5, x.mean() - y.mean()
    df = (a + b) ** 2 / (a ** 2 / (len(x) - 1) + b ** 2 / (len(y) - 1))
    return {"gap_bps": float(gap), "se": float(se), "p": float(student.sf(gap / se, df))}


def judge(gross: pd.Series) -> dict:
    net, late = one_sided(gross - COST), gross[gross.index >= KNOWN] - COST
    verdict = "PASS" if net["p"] <= ALPHA and late.mean() > 0 else "REFUTED" if net["upper_95"] < PUBLISHED else "NOT_SHOWN"
    return {"net": net, "late_n": len(late), "late_net_bps": float(late.mean()), "verdict": verdict}


def count() -> dict:
    d, e = bars(), events(NEW)
    quiet = events(NEW, third=False)["gain"]
    bad = int((d[["open", "high", "low", "close"]].le(0).any(axis=1) | (d["open"] > d["high"]) | (d["open"] < d["low"])).sum())
    return {"bars": len(d), "last_bar": str(d.index[-1].date()), "events": len(e), "late": int((e.index >= KNOWN).sum()), "old_events": len(events(OLD)), "invalid_bars": bad,
            "open_equal_to_previous_close": int((d["open"] == d["close"].shift(1)).loc["2003":].sum()), "ex_dividend_on_event": int((e.index.isin(d.index[(d["adjusted_close"] / d["close"]).pct_change().abs() > 5e-4])).sum()),
            "quiet_fridays": len(quiet), "sd_quiet_bps": round(float(quiet.std()), 1), "verdict": "COUNTED" if len(e) >= MIN_EVENTS and not bad else "NO_CONCLUSION"}


# (1) In the years of the paper third Fridays must beat the other Fridays on this ETF: data, clock and sign, not the present.
# (2) Pass rate on the quiet Fridays of the new period, centred, with an added effect.
def controls() -> dict:
    c, old, quiet = count(), events(OLD), events(NEW, third=False)["gain"]
    e, rng, rates = events(NEW).index, np.random.default_rng(0), {}
    for g in (0.0, COST, 13.5, 27.0):
        v = [judge(pd.Series(rng.choice(quiet - quiet.mean(), len(e)) + g, index=e))["verdict"] for _ in range(2000)]
        rates[str(g)] = {k: v.count(k) / 2000 for k in ("PASS", "REFUTED", "NOT_SHOWN")}
    known = contrast(old["gain"], events(OLD, third=False)["gain"])
    ok = c["verdict"] == "COUNTED" and known["p"] <= 0.05 and rates[str(COST)]["PASS"] <= 0.07
    return {"count": c, "published_period_against_other_fridays": known, "published_period_gross": one_sided(old["gain"]), "night_bps": float(old["night"].mean()), "day_bps": float(old["day"].mean()), "rate_by_gross_effect": rates, "verdict": "PASSED" if ok else "FAILED"}


def read() -> dict:
    if json.loads((OUT / "tf1_controls.json").read_text(encoding="utf-8"))["verdict"] != "PASSED":
        raise SystemExit("the controls have not passed")
    e, quiet = events(NEW), events(NEW, third=False)
    g, top = e["gain"], e["gain"].abs().nlargest(5).index
    return {"cost_bps": COST, "result": judge(g), "off_gate": {"night": one_sided(e["night"]), "minus_day": one_sided(-e["day"]), "quarterly": one_sided(g[e.index.month % 3 == 0]),
            "other_fridays": one_sided(quiet["gain"]), "against_other_fridays": contrast(g, quiet["gain"]), "without_five_largest": one_sided(g.drop(top)), "five_largest": {str(k.date()): round(float(g[k]), 1) for k in top},
            "by_year": {str(k): round(float(v), 1) for k, v in g.groupby(g.index.year).mean().items()}}}


STAGES = {"download": download, "count": count, "controls": controls, "read": read}


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        if isinstance(s, io.TextIOWrapper):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="TF1: price spike at the opening of the third Friday")
    ap.add_argument("stage", choices=list(STAGES))
    stage = ap.parse_args().stage
    path = OUT / f"tf1_{stage}.json"
    if stage in ("controls", "read") and path.exists():
        raise SystemExit(f"{path} already exists: the stage is run once")
    res = STAGES[stage]()
    if stage in ("controls", "read"):
        tmp = path.with_suffix(".tmp")
        tmp.write_bytes((json.dumps(res, indent=2) + "\n").encode())
        os.replace(tmp, path)
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
