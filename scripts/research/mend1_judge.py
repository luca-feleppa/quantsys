# MEND1 (pre-reg in STATUS.md): do 10-year government bonds earn an excess return in the last three trading days of the
# month, net of costs, when index funds must buy the longer bonds that enter their index?
#   EU   AAA euro area zero curve (ECB), 2010-01 to 2026-09: no test of the effect after 2010 was found
#   US   Treasury zero curve (Federal Reserve, off-the-run), 2019-01 to 2026-09: the years after the original paper
# Window return: buy the 10-year zero at the close of the fourth-last trading day, sell the same bond at the last close.
# Two conditions, both needed, because bond yields fell for most of the sample and any long position would have gained:
#   A    window return minus funding minus COST is positive
#   B    window return is above what the same bond earns in three average days of the rest of that month
#   count | controls | read
# `controls` must find the published effect in the published years (US 1990-2018) and never prints the judged years.
import argparse
import io
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import t as student

ROOT = Path(__file__).resolve().parents[2]
HOME, OUT = ROOT / "data" / "mend1", ROOT / "results" / "vols"
FED = "https://www.federalreserve.gov/data/yield-curve-tables/feds200628.csv"
ECB = "https://data-api.ecb.europa.eu/service/data/YC/B.U2.EUR.4F.G_N_A.SV_C_YM.SR_{n}Y?format=csvdata"
SPAN = {"EU": ("2010-01", "2026-09"), "US": ("2019-01", "2026-09")}
PAPER = ("1990-01", "2018-12")
DAYS = 3
COST = 4.0                                                              # bps of notional, round trip on a 10-year zero
ALPHA = 0.05
MIN_DAYS, MIN_MONTHS, MAX_MOVE = 15, 0.95, 60.0                         # trading days in a month, share of months, bps a day
CONTROL = (15.0, 35.0, 0.01)                                            # published mean 25 bps: accepted range and p


def report(stage: str) -> Path:
    return OUT / f"mend1_{stage}.json"


def write(path: Path, res: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(res, indent=2), encoding="utf-8")
    os.replace(tmp, path)


# Yields in percent, continuously compounded: 1 year (funding), 9 and 10 years.
def curve(region: str) -> pd.DataFrame:
    if region == "US":
        raw = pd.read_csv(HOME / "gsw.csv", skiprows=9, parse_dates=["Date"], index_col="Date")
        y = raw[["SVENY01", "SVENY09", "SVENY10"]].apply(pd.to_numeric, errors="coerce")
    else:
        y = pd.concat([pd.read_csv(HOME / f"ecb{n}.csv", parse_dates=["TIME_PERIOD"], index_col="TIME_PERIOD")["OBS_VALUE"]
                       for n in (1, 9, 10)], axis=1)
        y = y[~((y.index.month == 12) & y.index.day.isin((24, 31)))]    # the ECB publishes, Bund futures do not trade
    y.columns = ["y1", "y9", "y10"]
    return y.dropna().sort_index().loc[:"2026-09-30"]


# Log return in bps, net of funding at the 1-year yield, of a 10-year zero bought at close a and sold at close b.
def hold(y: pd.DataFrame, a: pd.Timestamp, b: pd.Timestamp) -> float:
    dt = (b - a).days / 365
    end = y.at[b, "y10"] - dt * (y.at[b, "y10"] - y.at[b, "y9"])       # yield at the maturity left
    return 100 * (10 * y.at[a, "y10"] - (10 - dt) * end - dt * y.at[a, "y1"])


# One row a month: window return, and the return of three average days between the previous month end and the window.
def months(y: pd.DataFrame, span: tuple, days: int = DAYS) -> pd.DataFrame:
    by = {m: g.index for m, g in y.groupby(y.index.to_period("M"))}
    rows = {}
    for m in pd.period_range(*span, freq="M"):
        d, prev = by.get(m, ()), by.get(m - 1, ())
        if len(d) < MIN_DAYS or len(prev) == 0:
            continue
        buy = d[-1 - days]
        rows[m] = {"window": hold(y, buy, d[-1]), "rest": hold(y, prev[-1], buy) * days / (len(d) - days)}
    return pd.DataFrame.from_dict(rows, orient="index")


def one_sided(x: np.ndarray) -> dict:
    t = x.mean() / (x.std(ddof=1) / len(x) ** 0.5)
    return {"mean_bps": float(x.mean()), "t": float(t), "p": float(student.sf(t, len(x) - 1))}


def judge(m: pd.DataFrame) -> dict:
    net, over = one_sided((m["window"] - COST).values), one_sided((m["window"] - m["rest"]).values)
    sharpe = net["mean_bps"] / (m["window"].std(ddof=1)) * 12 ** 0.5
    return {"months": len(m), "A_net": net, "B_above_rest": over, "p": max(net["p"], over["p"]), "net_sharpe": float(sharpe)}


# Holm on two regions. A failed count in either stops both before this point.
def verdict(res: dict) -> dict:
    out, open_ = {}, True
    for k, r in enumerate(sorted(res, key=lambda r: res[r]["p"])):
        open_ = open_ and res[r]["p"] <= ALPHA / (len(res) - k)
        out[r] = "PASS" if open_ else "NOT_SHOWN"
    return out


def count() -> dict:
    out = {}
    for r, span in SPAN.items():
        y = curve(r)
        d = y.loc[span[0]:].index
        n, want = len(months(y, span)), len(pd.period_range(*span, freq="M"))
        big = int((y["y10"].diff().abs() * 100 > MAX_MOVE).loc[span[0]:].sum())
        out[r] = {"first": str(d[0].date()), "last": str(d[-1].date()), "days": len(d), "months": n, "of": want, "moves_too_large": big,
                  "ok": n >= MIN_MONTHS * want and big == 0}
    return out | {"verdict": "COUNTED" if all(v["ok"] for v in out.values()) else "NO_CONCLUSION"}


def controls() -> dict:
    counted = count()
    j = judge(months(curve("US"), PAPER))
    w = one_sided(months(curve("US"), PAPER)["window"].values)
    ok = counted["verdict"] == "COUNTED" and CONTROL[0] <= w["mean_bps"] <= CONTROL[1] and w["p"] <= CONTROL[2]
    return {"count": counted, "paper_years": w | {"months": j["months"], "above_rest": j["B_above_rest"]}, "verdict": "PASSED" if ok else "FAILED"}


def off_gate(y: pd.DataFrame, span: tuple) -> dict:
    m = months(y, span)
    w, quarter = m["window"], m.index.month % 3 == 0
    five = w.reindex(w.abs().sort_values(ascending=False).index[:5])
    return {"by_year": {str(k): round(float(v), 1) for k, v in w.groupby(m.index.year).mean().items()},
            "quarter_ends": one_sided(w[quarter].values), "other_months": one_sided(w[~quarter].values),
            "without_five_largest": one_sided(w.drop(five.index).values), "five_largest": {str(k): round(float(v), 1) for k, v in five.items()},
            "last_days": {str(k): one_sided(months(y, span, k)["window"].values) for k in (1, 2, 4, 5)},
            "autocorrelation_1": float(w.autocorr(1)), "share_positive": float((w > 0).mean())}


def read() -> dict:
    if not report("controls").exists() or json.loads(report("controls").read_text(encoding="utf-8"))["verdict"] != "PASSED":
        raise SystemExit("the controls have not passed")
    res = {r: judge(months(curve(r), span)) for r, span in SPAN.items()}
    return {"cost_bps": COST, "regions": res, "verdict": verdict(res), "off_gate": {r: off_gate(curve(r), span) for r, span in SPAN.items()}}


def download() -> dict:
    import requests                                                     # noqa: PLC0415
    HOME.mkdir(parents=True, exist_ok=True)
    for name, url in ({"gsw": FED} | {f"ecb{n}": ECB.format(n=n) for n in (1, 9, 10)}).items():
        r = requests.get(url, timeout=120)
        r.raise_for_status()
        (HOME / f"{name}.csv").write_bytes(r.content)
    return {"files": sorted(p.name for p in HOME.glob("*.csv"))}


STAGES = {"download": download, "count": count, "controls": controls, "read": read}


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        if isinstance(s, io.TextIOWrapper):
            s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="MEND1: month-end return of 10-year government bonds, net of costs")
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
