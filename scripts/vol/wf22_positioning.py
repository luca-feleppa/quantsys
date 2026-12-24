# WF22 inputs, positioning group (contract 2026-12-23): futures open interest and account ratios (oi_),
# futures order-book depth (dp_), scheduled US announcements (ev_), one row per 1h bar of BTC.
# Index t = naive UTC open of the bar; a value uses only what is known by its close, t+1h.
#   download_oi | oi | download_depth [first last] | depth | events | check
# Source: data.binance.vision, USD-M futures. Nothing from 2026-10-22 on is requested or stored.
# No loss, return or variance is computed here: coverage and agreement between sources only.
import argparse
import io
import json
import sys
import time
import zipfile
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

HOME, SYM = Path("data/wf22"), "BTCUSDT"
RAW = HOME / "positioning_raw"
BASE = "https://data.binance.vision/data/futures/um"
RESERVED = pd.Timestamp("2026-10-22")
OI_SPAN, DEPTH_SPAN = ("2020-09-01", "2026-10-21"), ("2023-01-01", "2024-12-31")
HOUR, OI_DELAY = pd.Timedelta(hours=1), pd.Timedelta(minutes=5)
MEDIAN_H, MEDIAN_MIN = 720, 360                                        # trailing 30 days, at least 15 present
MIN_SNAPS = 60                                                         # snapshots per hour, out of about 120
EV_WINDOW, EV_FAR = 30, 31

# Announcements in the calendar published before each year began. FOMC: last day of every scheduled
# meeting (federalreserve.gov); unscheduled ones are left out because nobody could know them, and the
# 17-18 March 2020 meeting because it was cancelled on 15 March, more than 30h ahead. CPI and
# employment: OMB schedule of Principal Federal Economic Indicators, issued the September before.
FOMC = """2019: 0130 0320 0501 0619 0731 0918 1030 1211
2020: 0129 0429 0610 0729 0916 1105 1216
2021: 0127 0317 0428 0616 0728 0922 1103 1215
2022: 0126 0316 0504 0615 0727 0921 1102 1214
2023: 0201 0322 0503 0614 0726 0920 1101 1213
2024: 0131 0320 0501 0612 0731 0918 1107 1218
2025: 0129"""
CPI = """2019: 11 13 12 10 10 12 11 13 12 10 13 11
2020: 14 13 11 10 12 10 14 12 11 13 12 10
2021: 13 10 10 13 12 10 13 11 14 13 10 10
2022: 12 10 10 12 11 10 13 10 13 13 10 13
2023: 12 14 14 12 10 13 12 10 13 12 14 12
2024: 11 13 12 10 15 12 11 14 11 10 13 11
2025: 15"""
NFP = """2019: 4 1 8 5 3 7 5 2 6 4 1 6
2020: 10 7 6 3 8 5 2 7 4 2 6 4
2021: 8 5 5 2 7 4 2 6 3 8 5 3
2022: 7 4 4 1 6 3 8 5 2 7 4 2
2023: 6 3 10 7 5 2 7 4 1 6 3 8
2024: 5 2 8 5 3 7 5 2 6 4 1 6
2025: 10"""
EV_SPAN = ("2019-01-01 00:00", "2024-12-31 23:00")


# ---- download -------------------------------------------------------------------------------------

def get(url: str, dest: Path) -> str:
    import requests                                                     # noqa: PLC0415
    if dest.exists():
        return "kept"
    for k in range(6):
        try:
            r = requests.get(url, timeout=60)
        except requests.RequestException:
            time.sleep(2 ** k)
            continue
        if r.status_code == 404:
            return "missing"
        if r.ok:
            if zipfile.ZipFile(io.BytesIO(r.content)).testzip():
                continue
            tmp = dest.with_suffix(".tmp")
            tmp.write_bytes(r.content)
            tmp.replace(dest)
            return "new"
        time.sleep(30 if r.status_code in (418, 429) else 2 ** k)
    raise RuntimeError(f"giving up on {url}")


def pull(jobs: list) -> dict:
    for _, d in jobs:
        d.parent.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        got = list(ex.map(lambda j: get(*j), jobs))
    return {"files": len(jobs), **{k: got.count(k) for k in ("new", "kept")},
            "missing": [d.name for (_, d), g in zip(jobs, got) if g == "missing"]}


def days(first, last) -> list:
    return [f"{d:%Y-%m-%d}" for d in pd.date_range(first, min(pd.Timestamp(last), RESERVED - pd.Timedelta(days=1)))]


def daily_jobs(kind: str, first, last) -> list:
    return [(f"{BASE}/daily/{kind}/{SYM}/{SYM}-{kind}-{d}.zip", RAW / kind / f"{d}.zip") for d in days(first, last)]


def download_oi() -> dict:
    months = [str(m) for m in pd.period_range("2020-08", "2026-09", freq="M")]
    kl = [(f"{BASE}/monthly/klines/{SYM}/1h/{SYM}-1h-{m}.zip", RAW / "klines" / f"{m}.zip") for m in months]
    kl += [(f"{BASE}/daily/klines/{SYM}/1h/{SYM}-1h-{d}.zip", RAW / "klines" / f"{d}.zip") for d in days("2026-10-01", OI_SPAN[1])]
    return {"metrics": pull(daily_jobs("metrics", *OI_SPAN)), "klines": pull(kl)}


def read_zip(p: Path, **kw) -> pd.DataFrame:
    with zipfile.ZipFile(p) as z:
        return pd.read_csv(z.open(z.namelist()[0]), **kw)


# ---- open interest --------------------------------------------------------------------------------

def read_metrics() -> pd.DataFrame:
    d = pd.concat([read_zip(p) for p in sorted((RAW / "metrics").glob("*.zip"))], ignore_index=True)
    d.insert(0, "at", pd.to_datetime(d.pop("create_time")))
    return d[d["at"] < RESERVED].drop(columns="symbol")


# Volume of the perpetual in BTC, total and bought by takers, by hour of open.
def read_volume() -> pd.DataFrame:
    d = pd.concat([read_zip(p, header=None, dtype=str) for p in sorted((RAW / "klines").glob("*.zip"))], ignore_index=True)
    d = d[d[0].str.isdigit()].astype({0: "int64", 5: float, 9: float})            # some files carry a header line
    v = pd.DataFrame({"vol": d[5].values, "buy": d[9].values}, pd.to_datetime(d[0].values, unit="ms")).sort_index()
    return v[~v.index.duplicated() & (v.index < RESERVED)]


# The stamp of open interest is not proven to be the time it became public, so every row counts five
# minutes later. During outages the source repeats its last row (16 hours on 21 May 2021) or writes
# zeros: neither is an observation. The large-trader ratios and the taker ratio of the same files are
# empty for most of 2022: the former are not used, the latter is rebuilt from the hourly candles.
def oi_features(m: pd.DataFrame, vol: pd.DataFrame) -> pd.DataFrame:
    m = m.sort_values("at", kind="stable").drop_duplicates("at").set_index("at")
    m = m[["sum_open_interest", "count_long_short_ratio"]].astype(float)
    m = m[(m > 0).all(axis=1) & (m != m.shift()).any(axis=1)]
    t = (m.index + OI_DELAY).ceil("h") - HOUR
    grid = pd.date_range(t.min(), t.max(), freq="h", name="t")
    last = m.assign(stamp=m.index).groupby(t).last().reindex(grid)
    oi = np.log(last["sum_open_interest"])
    day = vol.reindex(grid.union(vol.index)).rolling(24, min_periods=24).sum().reindex(grid)
    day = day.where(day["vol"] > 0)
    return pd.DataFrame({
        "oi_turnover": oi - np.log(day["vol"]),                         # leverage against the volume able to unwind it
        "oi_chg24": oi.diff(24),                                        # positions opened or closed in a day
        "oi_chg120": oi.diff(120),                                      # and in five days
        "oi_crowd": np.log(last["count_long_short_ratio"]).abs(),       # one-sidedness of the accounts, either way
        "oi_taker24": (2 * day["buy"] / day["vol"] - 1).abs(),          # one-sided aggression over a day, either way
        "age_oi_min": (grid + HOUR - last["stamp"]) / pd.Timedelta(minutes=1),  # bookkeeping, not an input
    }, index=grid).astype(np.float32)


# ---- order-book depth -----------------------------------------------------------------------------

# One hour of snapshots: mean USDT resting within 1% and 5% of the price on each side, thinnest 1% book.
# USDT over BTC is the average price of a band: a snapshot whose bids are not below its asks, or are
# further from them than two 1% bands allow, is a broken file (11-15 October 2025) and is dropped.
def depth_hours(d: pd.DataFrame) -> pd.DataFrame:
    d = d.assign(at=pd.to_datetime(d["timestamp"]), percentage=d["percentage"].astype(float))
    d = d[d["percentage"].abs().isin((1.0, 5.0)) & (d["notional"] > 0) & (d["at"] < RESERVED)].drop_duplicates(["at", "percentage"])
    w = d.pivot(index="at", columns="percentage", values=["notional", "depth"])
    s, q = (w[k].reindex(columns=[-5.0, -1.0, 1.0, 5.0]) for k in ("notional", "depth"))
    gap = (s[1.0] / q[1.0]) / (s[-1.0] / q[-1.0])
    s = s[(gap > 1) & (gap < 1.01 / 0.99)].dropna()
    s = s.set_axis(["bid5", "bid1", "ask1", "ask5"], axis=1)
    s = s[(s != s.shift()).any(axis=1)]                                 # a repeated snapshot is an outage
    h = s.index.floor("h")
    out = s.groupby(h).mean()
    out["low1"] = (s["bid1"] + s["ask1"]).groupby(h).min()
    out["snaps"] = s.groupby(h).size()
    return out.rename_axis("t")


def depth_day(p: Path) -> pd.DataFrame:
    return depth_hours(read_zip(p))


# Dollars inside a band given in percent of the price, over their own trailing median: free of both the
# price level and the slow growth of the market.
def depth_features(h: pd.DataFrame) -> pd.DataFrame:
    grid = pd.date_range(h.index.min(), h.index.max(), freq="h", name="t")
    h = h.where(h["snaps"] >= MIN_SNAPS).reindex(grid)
    one, five = h["bid1"] + h["ask1"], h["bid5"] + h["ask5"]
    med = lambda x: x.rolling(MEDIAN_H, min_periods=MEDIAN_MIN).median()  # noqa: E731
    return pd.DataFrame({
        "dp_near": np.log(one / med(one)),                              # liquidity next to the price
        "dp_far": np.log(five / med(five)),                             # liquidity a large move would meet
        "dp_imb": ((h["bid1"] - h["ask1"]) / one).abs(),                # one side withdrawn, whichever it is
        "dp_low": np.log(h["low1"] / med(one)),                         # thinnest instant of the hour
        "dp_slope": np.log(one / five),                                 # share of the book that stays close
    }, index=grid).astype(np.float32)


def depth() -> dict:
    files = sorted((RAW / "bookDepth").glob("*.zip"))
    with ProcessPoolExecutor(2) as ex:
        h = pd.concat(ex.map(depth_day, files, chunksize=20))
    h = h.groupby(level=0).agg({"bid5": "mean", "bid1": "mean", "ask1": "mean", "ask5": "mean", "low1": "min", "snaps": "sum"})
    h.to_parquet(RAW / "depth_hourly.parquet")
    return save(depth_features(h), "depth_btc")


# ---- scheduled announcements ----------------------------------------------------------------------

def calendar() -> dict:
    def at(rows, clock):
        return pd.DatetimeIndex([pd.Timestamp(f"{d} {clock}", tz="America/New_York") for d in rows]).tz_convert("UTC").tz_localize(None)
    def monthly(s):                                                     # noqa: E306
        return [f"{y}-{m:02d}-{int(d):02d}" for y, row in (x.split(":") for x in s.splitlines()) for m, d in enumerate(row.split(), 1)]
    fomc = [f"{y}-{d[:2]}-{d[2:]}" for y, row in (x.split(":") for x in FOMC.splitlines()) for d in row.split()]
    return {"fomc": at(fomc, "14:00"), "cpi": at(monthly(CPI), "08:30"), "nfp": at(monthly(NFP), "08:30")}


# Hours from t+1h to the next event of each kind, and events in [t+1h, t+31h), the span of the target: an
# announcement on the hour moves the bar that opens with it.
def event_features(grid: pd.DatetimeIndex, cal: dict) -> pd.DataFrame:
    now, out, n = grid + HOUR, {}, np.zeros(len(grid))
    for k, e in cal.items():
        h = (e[e.searchsorted(now, "left")] - now) / HOUR              # raises when the calendar runs out
        out[f"ev_h_{k}"] = np.where(h < EV_WINDOW, h, EV_FAR)
        n += e.searchsorted(now + EV_WINDOW * HOUR, "left") - e.searchsorted(now, "left")
    return pd.DataFrame({**out, "ev_n30": n}, index=grid).astype(np.float32)


# ---- output ---------------------------------------------------------------------------------------

def save(x: pd.DataFrame, name: str) -> dict:
    assert x.index.is_unique and x.index.is_monotonic_increasing and x.index.max() < RESERVED
    assert not np.isinf(x.values).any()
    x.rename_axis("t").to_parquet(HOME / f"{name}.parquet")
    return {"rows": len(x), "from": str(x.index[0]), "to": str(x.index[-1]), "coverage": coverage(x)}


def coverage(x: pd.DataFrame) -> dict:
    full = pd.date_range("2020-01-01", "2024-12-31 23:00", freq="h")
    return x.reindex(full).notna().groupby(full.year).mean().round(4).T.to_dict()


# ---- checks ---------------------------------------------------------------------------------------

def same(a: pd.DataFrame, b: pd.DataFrame, cut: pd.Timestamp) -> int:
    a, b = (x[x.index + HOUR <= cut] for x in (a, b))
    pd.testing.assert_frame_equal(a, b.reindex(a.index), check_freq=False, check_exact=True)
    return len(a)


# Units of the depth files, day by day: USDT over BTC is the average price inside a band, so it must sit
# within the band around the mid price, and depth must grow with the band.
def band_day(p: Path) -> dict:
    d = read_zip(p)
    d["percentage"] = d["percentage"].astype(float)
    w = d[d["depth"] > 0].drop_duplicates(["timestamp", "percentage"]).pivot(index="timestamp", columns="percentage", values=["depth", "notional"])
    q, v = w["depth"], w["notional"] / w["depth"]
    mid = (v[-1.0] + v[1.0]) / 2
    off = {b: float((v[b] / mid - 1).median() * 100) for b in (-5.0, -1.0, 1.0, 5.0)}
    bad = {b: float(((v[b] / mid - 1).abs() * 100 > abs(b) * 1.1 + 0.1).mean()) for b in off}
    grow = float(((q[-5.0] >= q[-1.0]) & (q[5.0] >= q[1.0])).mean())
    return {"day": p.stem, "bands": ",".join(f"{b:g}" for b in sorted(q.columns)), "snaps": len(w), "grow": grow,
            **{f"off{b:g}": x for b, x in off.items()}, "outside": max(bad.values())}


def check() -> dict:
    rng, out = np.random.default_rng(0), {}
    instants = lambda a, b, n: [a + pd.Timedelta(seconds=int(s)) for s in rng.integers(0, int((b - a).total_seconds()), n)]  # noqa: E731
    if (HOME / "oi_btc.parquet").exists():
        full, m, v = pd.read_parquet(HOME / "oi_btc.parquet"), read_metrics(), read_volume()
        cuts = instants(full.index[200], full.index[-1], 12)
        out["oi_truncation"] = {str(c): same(full, oi_features(m[m["at"] < c], v[v.index + HOUR <= c]), c) for c in cuts}
    if (HOME / "depth_btc.parquet").exists():
        full, h, out["depth_truncation"] = pd.read_parquet(HOME / "depth_btc.parquet"), pd.read_parquet(RAW / "depth_hourly.parquet"), {}
        for c in instants(full.index[800], full.index[-1], 12):
            d = read_zip(RAW / "bookDepth" / f"{c:%Y-%m-%d}.zip")
            part = pd.concat([h[h.index < c.normalize()], depth_hours(d[pd.to_datetime(d["timestamp"]) < c])])
            out["depth_truncation"][str(c)] = same(full, depth_features(part), c)
        with ProcessPoolExecutor(2) as ex:
            b = pd.DataFrame(ex.map(band_day, sorted((RAW / "bookDepth").glob("*.zip")), chunksize=20))
        b.to_csv(RAW / "depth_bands.csv", index=False)
        out["bands"] = {k: [g["day"].min(), g["day"].max(), len(g)] for k, g in b.groupby("bands")}
        out["band_offsets_by_year"] = b.groupby(b["day"].str[:4])[["off-5", "off-1", "off1", "off5", "grow", "outside", "snaps"]].median().round(4).T.to_dict()
        out["worst_days"] = b.nlargest(5, "outside")[["day", "outside"]].values.tolist()
    # Announcements further away than the horizon may change without moving a value.
    grid = pd.date_range(*EV_SPAN, freq="h")
    full, cal = event_features(grid, calendar()), calendar()
    for c in instants(grid[0], grid[-1], 12):
        seen = {k: e[e <= c + (EV_WINDOW + 1) * HOUR].append(pd.DatetimeIndex(["2100-01-01"])) for k, e in cal.items()}
        same(full, event_features(grid[grid + HOUR <= c], seen), c)
    out["events_truncation"] = "12 cuts identical"
    return out


def main() -> None:
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=("download_oi", "oi", "download_depth", "depth", "events", "check"))
    ap.add_argument("span", nargs="*", default=list(DEPTH_SPAN))
    a = ap.parse_args()
    HOME.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    out = {"download_oi": download_oi, "oi": lambda: save(oi_features(read_metrics(), read_volume()), "oi_btc"),
           "download_depth": lambda: pull(daily_jobs("bookDepth", *a.span)), "depth": depth,
           "events": lambda: save(event_features(pd.date_range(*EV_SPAN, freq="h", name="t"), calendar()), "events"),
           "check": check}[a.stage]()
    print(json.dumps({**out, "seconds": round(time.time() - t0)}, indent=1, default=str))


if __name__ == "__main__":
    main()
