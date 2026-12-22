# DERIBIT OPTION-TRADE HISTORY BACKFILL (public archive, no account).
# history.deribit.com serves BTC option trades from 2024-11-21 onwards, each with
# `iv`, `mark_price` and `index_price` (the main endpoint keeps ~24h). It is the
# only free source of short-tenor BTC implied vol before the 01c poller started
# (2026-06-12). Whether the start date rolls forward is unknown: keep a local copy.
# One parquet per UTC day under data/deribit_trades_hist/ (gitignored). Resumable:
# complete days on disk are skipped, the current UTC day is never written.
# Usage: python scripts/vol/deribit_history_backfill.py [--start YYYY-MM-DD]
#        [--end YYYY-MM-DD] [--workers 4]
import argparse
import logging
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from quantsys.utils import setup_logging                      # noqa: E402
from quantsys.utils.atomic_save import atomic_save_parquet    # noqa: E402

setup_logging()
log = logging.getLogger("quantsys.script.deribit_history")

URL = "https://history.deribit.com/api/v2/public/get_last_trades_by_currency_and_time"
OUT = ROOT / "data" / "deribit_trades_hist"
PAGE = 10000
COLS = ["trade_id", "timestamp", "instrument_name", "iv", "mark_price", "price",
        "index_price", "direction", "amount", "block_trade_id"]


# One page, retried with backoff: a silent partial day would look complete forever.
def fetch_page(start_ms: int, end_ms: int, get=requests.get) -> tuple[list, bool]:
    for attempt in range(6):
        try:
            r = get(URL, params={"currency": "BTC", "kind": "option", "start_timestamp": start_ms,
                                 "end_timestamp": end_ms, "count": PAGE, "sorting": "asc"}, timeout=60)
            r.raise_for_status()
            res = r.json()["result"]
            return res["trades"], bool(res["has_more"])
        except (requests.RequestException, KeyError, ValueError) as e:
            err = e
            time.sleep(min(30, 2 ** attempt))
    raise RuntimeError(f"page {start_ms} failed after retries: {type(err).__name__}")


def fetch_day(day: pd.Timestamp, get=requests.get) -> pd.DataFrame:
    start = int(day.timestamp() * 1000)
    end = start + 86_400_000 - 1
    rows, seen = [], set()
    while True:
        trades, more = fetch_page(start, end, get)
        new = [t for t in trades if t["trade_id"] not in seen]
        rows += new
        seen.update(t["trade_id"] for t in new)
        if not more:
            break
        if not new:
            raise RuntimeError(f"{day:%Y-%m-%d}: pagination made no progress")
        # restart AT the last timestamp (not after): same-ms trades may straddle pages.
        start = trades[-1]["timestamp"]
    df = pd.DataFrame(rows).reindex(columns=COLS)
    df["timestamp"] = pd.to_datetime(df["timestamp"].astype("int64"), unit="ms", utc=True)
    return df.sort_values("timestamp").reset_index(drop=True)


def run_day(day: pd.Timestamp) -> int:
    path = OUT / f"option_trades_{day:%Y%m%d}.parquet"
    if path.exists():
        return 0
    df = fetch_day(day)
    if df.empty:
        # outside retention, or a venue outage: never write an empty "complete" day.
        log.warning(f"{day:%Y-%m-%d}: no trades returned, day not written")
        return 0
    atomic_save_parquet(df, path, index=False)
    return len(df)


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    today = pd.Timestamp.now(tz="UTC").normalize()
    ap = argparse.ArgumentParser(description="Backfill of Deribit option trades from the public archive")
    ap.add_argument("--start", default="2024-11-21")
    ap.add_argument("--end", default=str((today - pd.Timedelta(days=1)).date()), help="last day, inclusive")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    end = min(pd.Timestamp(a.end, tz="UTC"), today - pd.Timedelta(days=1))
    days = list(pd.date_range(pd.Timestamp(a.start, tz="UTC"), end, freq="D"))
    # oldest first: those are the days the archive drops next.
    with ThreadPoolExecutor(a.workers) as ex:
        n = 0
        for i, k in enumerate(ex.map(run_day, days), 1):
            n += k
            if i % 50 == 0:
                log.info(f"{i}/{len(days)} days, {n:,} new trades")
    log.info(f"done: {len(days)} days requested, {n:,} new trades, {len(list(OUT.glob('*.parquet')))} files")
    return 0


if __name__ == "__main__":
    sys.exit(main())
