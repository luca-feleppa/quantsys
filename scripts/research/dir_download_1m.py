# 1-minute klines of Binance USDT perpetuals from the public archive (data.binance.vision),
# one parquet per symbol in data/dir1m/. Stops before the sample reserved from 2026-10-22.
#   python scripts/research/dir_download_1m.py --symbols BTCUSDT ETHUSDT
import argparse
import io
import sys
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

BASE = "https://data.binance.vision/data/futures/um"
FIRST, LAST_DAY = "2020-01", "2026-10-21"
COLS = ["open_time", "open", "high", "low", "close", "volume", "close_time", "quote_vol", "trades", "taker_buy_vol",
        "taker_buy_quote_vol", "ignore"]
KEEP = ["open", "high", "low", "close", "volume", "quote_vol", "trades", "taker_buy_vol", "taker_buy_quote_vol"]
OUT = Path("data/dir1m")


def fetch(job):
    kind, sym, tag = job
    url = f"{BASE}/{kind}/klines/{sym}/1m/{sym}-1m-{tag}.zip"
    for attempt in range(4):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                raw = r.read()
            break
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            err = e
        except OSError as e:
            err = e
        if attempt == 3:
            raise RuntimeError(f"{url}: {err}")
    with zipfile.ZipFile(io.BytesIO(raw)) as z:
        d = pd.read_csv(io.BytesIO(z.read(z.namelist()[0])), header=None, names=COLS, low_memory=False)
    if str(d.iloc[0, 0]) == "open_time":           # recent files carry a header row
        d = d.iloc[1:]
    t = d["open_time"].astype(np.int64)
    d.index = pd.to_datetime(t, unit="us" if t.iloc[0] > 10 ** 14 else "ms").rename("open_time")
    return d[KEEP].astype(np.float64)


def main() -> int:
    ap = argparse.ArgumentParser(description="1m perpetual klines from the public archive")
    ap.add_argument("--symbols", nargs="+", default=["BTCUSDT", "ETHUSDT"])
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    last = pd.Timestamp(LAST_DAY)
    months = pd.period_range(FIRST, last.to_period("M") - 1, freq="M")
    days = pd.date_range(last.replace(day=1), last, freq="D")
    for sym in a.symbols:
        jobs = [("monthly", sym, str(m)) for m in months] + [("daily", sym, f"{x:%Y-%m-%d}") for x in days]
        with ThreadPoolExecutor(8) as ex:
            parts = list(ex.map(fetch, jobs))
        miss = [j[2] for j, p in zip(jobs, parts) if p is None]
        d = pd.concat([p for p in parts if p is not None]).sort_index()
        dup = int(d.index.duplicated().sum())
        d = d[~d.index.duplicated(keep="last")]
        d = d[d.index < last + pd.Timedelta(days=1)]
        full = pd.date_range(d.index[0], d.index[-1], freq="min")
        d.to_parquet(OUT / f"{sym}.parquet")
        print(f"{sym}: {len(d):,} bars {d.index[0]} -> {d.index[-1]}, missing {len(full) - len(d):,}, duplicates {dup}, absent files {miss}")
    return 0


if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):
        _s.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
