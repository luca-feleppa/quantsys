# OPA1 (pre-reg in STATUS.md): buy the target of an Italian cash tender offer at or below the offer price just before the
# offer document is published, tender the shares, keep the chance of a raise. Net of costs and of the risk-free rate.
#   count | power | read
# Two tables, both typed from documents filed with Consob, the source of every figure:
#   offers.csv    known before the outcome: i, target, kind, start, offer, entry_date, entry, pre (last price before the
#                 announcement), pay_date (planned)
#   outcomes.csv  opened only by `read`:    i, final (price paid, dividends that reduce it included), lapsed (0/1),
#                 paid (actual payment date, empty if as planned). One row for every buyable offer, empty final = unknown
import argparse
import hashlib
import io
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t as student

ROOT = Path(__file__).resolve().parents[2]
HOME, RATE, OUT = ROOT / "data" / "opa1", ROOT / "data" / "mend1" / "ecb1.csv", ROOT / "results" / "vols"
COST_IN, COST_OUT = 0.60, 0.40                                          # percent: purchase, and sale when the offer lapses
ALPHA, MATERIAL, RECENT = 0.05, 0.50, "2020"                            # percent a deal
MIN_DEALS, MIN_KNOWN = 60, 0.90                                         # buyable deals, share of them whose outcome is found
FIRST, LAST = "2008-01-01", "2026-10-21"                                # LAST also bounds the payment: later data are reserved
SHA = {"offers": "7dd93584a329b6cc", "outcomes": "074ae12e47abd5bf", "rate": "171fa82e79e1a6e9"}     # outcomes: committed after the two readings, before `read`
SEEN = [13, 15, 19, 20]                                                 # raises of that period were counted before the registration


def locked(path: Path, sha: str) -> None:
    if hashlib.sha256(path.read_bytes()).hexdigest()[:16] != sha:
        raise SystemExit(f"{path.name} is not the registered file")


def table(name: str) -> pd.DataFrame:
    locked(HOME / f"{name}.csv", SHA[name])
    d = pd.read_csv(HOME / f"{name}.csv", index_col="i")
    if not d.index.is_unique:
        raise SystemExit(f"{name}.csv has repeated offers")
    for c in d.columns.intersection(["start", "entry_date", "pay_date", "paid"]):
        d[c] = pd.to_datetime(d[c])
    return d


# The rule sees only the offer price and the last price before the document. A mandatory offer cannot lapse: `pre` is not needed.
def buyable(d: pd.DataFrame) -> pd.DataFrame:
    d = d.assign(pre=d["pre"].where(d["pre"].notna() | (d["kind"] != "mandatory"), d["entry"])).dropna(subset=["offer", "entry", "pre", "entry_date", "pay_date"])
    d = d[(d["start"] >= FIRST) & (d["pay_date"] <= LAST)]
    return d[d["entry"] <= d["offer"]]


# Net excess return in percent. A lapsed offer is sold at the price before the announcement, never at a gain.
def returns(d: pd.DataFrame, rate: pd.Series) -> pd.Series:
    years = (d["pay_date"] - d["entry_date"]).dt.days / 365
    funding = np.maximum(rate.reindex(d["entry_date"], method="ffill").values, 0) * years
    kept, lost = 100 * (d["final"] / d["entry"] - 1), 100 * (np.minimum(d["pre"], d["entry"]) / d["entry"] - 1) - COST_OUT
    return kept.where(d["lapsed"] == 0, lost) - COST_IN - funding


# One-sided t with errors clustered by half year: raises come in waves.
def clustered(x: pd.Series, when: pd.Series) -> dict:
    g = (when.dt.year * 2 + (when.dt.month > 6)).values
    e = pd.Series(x.values - x.mean()).groupby(g).sum()
    k = len(e)
    se = (k / (k - 1) * (e ** 2).sum()) ** 0.5 / len(x)
    t = x.mean() / se
    return {"n": len(x), "clusters": k, "mean_pct": float(x.mean()), "se": float(se), "t": float(t), "p": float(student.sf(t, k - 1)),
            "upper_99": float(x.mean() + student.ppf(0.99, k - 1) * se)}


# `full` is the same trade bought at the offer price itself: yesterday's official price cannot be traded.
def judge(x: pd.Series, when: pd.Series, full: pd.Series) -> dict:
    a = clustered(x, when)
    recent = x[(when >= RECENT).values]
    ok = a["p"] <= ALPHA and a["mean_pct"] >= MATERIAL and recent.mean() > 0 and full.mean() > 0
    verdict = "PASS" if ok else "REFUTED" if a["upper_99"] < MATERIAL else "NOT_SHOWN"
    return a | {"recent_n": len(recent), "recent_mean_pct": float(recent.mean()), "mean_bought_at_offer_pct": float(full.mean()), "verdict": verdict}


def count() -> dict:
    d = table("offers")
    b = buyable(d)
    gap = 100 * (b["offer"] / b["entry"] - 1)
    return {"offers": len(d), "complete": len(d.dropna(subset=["offer", "entry", "pre"])), "buyable": len(b), "by_kind": b["kind"].value_counts().to_dict(),
            "since_2020": int((b["start"] >= RECENT).sum()), "gap_to_offer_pct": gap.describe().round(2).to_dict(),
            "fall_if_lapsed_pct": round(float((100 * (b["pre"] / b["entry"] - 1)).median()), 1), "verdict": "COUNTED" if len(b) >= MIN_DEALS else "NO_CONCLUSION"}


# How often the gate passes on the real gaps and falls, with invented raises. No outcome is used.
def power(runs: int = 2000) -> dict:
    b, rng, out = buyable(table("offers")), np.random.default_rng(0), {}
    gap, fall = 100 * (b["offer"] / b["entry"] - 1).values, 100 * (np.minimum(b["pre"], b["entry"]) / b["entry"] - 1).values
    for chance, size, lapse in ((0, 0, .03), (.10, 5, .03), (.12, 5, .03), (.15, 5, .03), (.15, 8, .03), (.20, 8, .03), (.20, 8, .06), (.20, 12, .03), (.05, 25, .03)):
        ok, refuted, mean = 0, 0, 0.0
        for _ in range(runs):
            raised = rng.random(len(b)) < chance
            fails = (rng.random(len(b)) < lapse) & ~raised & (b["kind"] == "voluntary").values
            when = b["start"].reset_index(drop=True)
            x = np.where(fails, fall - COST_OUT, gap + raised * rng.gamma(2, size / 2, len(b))) - COST_IN - 0.25
            j = judge(pd.Series(x), when, pd.Series(x - gap))
            ok, refuted, mean = ok + (j["verdict"] == "PASS"), refuted + (j["verdict"] == "REFUTED"), mean + j["mean_pct"] / runs
        out[f"raise {chance:.0%} of {size}% on average, lapse {lapse:.0%}"] = {"true_mean_pct": round(mean, 2), "pass_rate": ok / runs, "refuted_rate": refuted / runs}
    return out


# Unknown outcomes at their worst: no raise, and voluntary offers lapse.
def worst(d: pd.DataFrame) -> pd.DataFrame:
    unknown = d["final"].isna() | d["lapsed"].isna()
    return d.assign(final=d["final"].where(~unknown, d["offer"]), lapsed=d["lapsed"].where(~unknown, (d["kind"] == "voluntary").astype(float)))


def read() -> dict:
    locked(RATE, SHA["rate"])
    b, o = buyable(table("offers")), table("outcomes")
    if set(o.index) != set(b.index) or not o["lapsed"].dropna().isin((0, 1)).all() or not (o["final"].dropna() > 0).all():
        raise SystemExit("outcomes.csv must hold one valid row for every buyable offer")
    full = b.join(o)
    full["pay_date"] = full["paid"].fillna(full["pay_date"])
    full = full[full["pay_date"] <= LAST]                               # postponed into the reserved period
    d = full.dropna(subset=["final", "lapsed"])
    if len(d) < max(MIN_DEALS, MIN_KNOWN * len(full)):
        return {"buyable": len(full), "with_outcome": len(d), "verdict": "NO_CONCLUSION"}
    rate = pd.read_csv(RATE, parse_dates=["TIME_PERIOD"], index_col="TIME_PERIOD")["OBS_VALUE"].dropna()
    x, w = returns(d, rate), worst(full)
    main = judge(x, d["start"], returns(d.assign(entry=d["offer"]), rate))
    low = judge(returns(w, rate), w["start"], returns(w.assign(entry=w["offer"]), rate))
    main["verdict"] = "NOT_SHOWN" if main["verdict"] == "PASS" != low["verdict"] else main["verdict"]
    seen = ~d.index.isin(SEEN)
    top = x.abs().nlargest(5).index
    raised = d["final"] > d["offer"]
    days = (d["pay_date"] - d["entry_date"]).dt.days
    return {"cost_pct": [COST_IN, COST_OUT], "result": main, "unknown": len(full) - len(d), "unknown_at_worst": low,
            "off_gate": {"by_kind": {k: clustered(x[d["kind"] == k], d.loc[d["kind"] == k, "start"]) for k in d["kind"].unique()},
                         "raised_share": float(raised.mean()), "mean_raise_pct": float(100 * (d["final"] / d["offer"] - 1)[raised].mean()), "lapsed_share": float(d["lapsed"].mean()),
                         "median_days": float(days.median()), "without_the_period_seen_before": clustered(x[seen], d.loc[seen, "start"]), "break_even_purchase_cost_pct": float(x.mean() + COST_IN),
                         "without_five_largest": clustered(x.drop(top), d["start"].drop(top)),
                         "five_largest": {str(d.at[k, "target"]): round(float(x[k]), 1) for k in top}, "by_year": {str(k): round(float(v), 2) for k, v in x.groupby(d["start"].dt.year).mean().items()},
                         "deals_by_year": {str(k): int(v) for k, v in d["start"].dt.year.value_counts().sort_index().items()}}}


STAGES = {"count": count, "power": power, "read": read}


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        if isinstance(s, io.TextIOWrapper):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="OPA1: Italian cash tender offers bought at the offer price")
    ap.add_argument("stage", choices=list(STAGES))
    stage, path = ap.parse_args().stage, OUT / "opa1_read.json"
    if stage == "read" and path.exists():
        raise SystemExit(f"{path} already exists: the reading is done once")
    res = STAGES[stage]()
    if stage == "read":
        tmp = path.with_suffix(".tmp")
        tmp.write_text(json.dumps(res, indent=2), encoding="utf-8")
        os.replace(tmp, path)
    print(json.dumps(res, indent=1, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
