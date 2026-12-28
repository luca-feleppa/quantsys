# PHASE1: ETF bars from the Alpaca market data API, regular New York session only. Default: 30 minutes joined into seven
# bars a day. --minutes: one-minute bars as they are, for the intraday branch (same number of requests). Personal research only: the terms forbid republishing the prices, so they never enter git.
import argparse
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import requests

URL = "https://data.alpaca.markets/v2/stocks/{}/bars"
OUT = Path("data/phase1/etf")
RESERVED = pd.Timestamp("2026-10-22", tz="UTC")
SYMBOLS = ("SPY GLD TLT FXE USO EEM QQQ FXY SLV EWG IEF UNG XLE EWJ HYG FXB IWM DBC FXI XLF GDX LQD FXA EFA EWZ XLK "
           "EWU XLU FEZ INDA XLV DIA").split()


def fetch(sym: str, head: dict, frame: str) -> pd.DataFrame:
    rows, q = [], {"timeframe": frame, "start": "2016-01-01T00:00:00Z", "end": RESERVED.strftime("%Y-%m-%dT%H:%M:%SZ"),
                   "adjustment": "all", "feed": "sip", "limit": 10000}
    while True:
        for k in range(8):
            r = requests.get(URL.format(sym), params=q, headers=head, timeout=60)
            if r.status_code not in (429, 500, 502, 503, 504):
                break
            time.sleep(2 ** k)
        if r.status_code != 200:
            raise RuntimeError(f"{sym}: HTTP {r.status_code}")          # never print the request: it carries the key
        j = r.json()
        rows += j.get("bars") or []
        if not j.get("next_page_token"):
            return pd.DataFrame(rows)
        q["page_token"] = j["next_page_token"]


def session(d: pd.DataFrame, minutes: bool) -> pd.DataFrame:
    ny = pd.to_datetime(d["t"], utc=True).dt.tz_convert("America/New_York")
    m = ny.dt.hour * 60 + ny.dt.minute
    d = d.assign(day=ny.dt.date, slot=(m - 570) // 60, ts=pd.to_datetime(d["t"], utc=True))[(m >= 570) & (m < 960)]
    if minutes:
        x = d.rename(columns={"o": "open", "h": "high", "l": "low", "c": "close", "v": "volume"})
        return x[["ts", "open", "high", "low", "close", "volume"]].sort_values("ts").reset_index(drop=True)
    g = d.sort_values("ts").groupby(["day", "slot"], sort=True)
    x = g.agg(ts=("ts", "first"), open=("o", "first"), high=("h", "max"), low=("l", "min"), close=("c", "last"), volume=("v", "sum"))
    return x.reset_index(drop=True)


def main() -> int:
    ap = argparse.ArgumentParser(description="PHASE1: ETF bars from Alpaca, regular session, up to the reserved sample")
    ap.add_argument("--symbols", nargs="*", default=SYMBOLS)
    ap.add_argument("--minutes", action="store_true")
    a = ap.parse_args()
    out, frame = (OUT.with_name("etf_m1"), "1Min") if a.minutes else (OUT, "30Min")
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    from quantsys.utils import load_config                              # noqa: PLC0415
    c = load_config()["alpaca"]
    head = {"APCA-API-KEY-ID": c["api_key_id"], "APCA-API-SECRET-KEY": c["api_secret_key"]}
    out.mkdir(parents=True, exist_ok=True)

    def one(sym):
        x = session(fetch(sym, head, frame), a.minutes)
        x = x[x["ts"] < RESERVED]
        x.to_parquet(out / f"{sym}.part", index=False)
        (out / f"{sym}.part").replace(out / f"{sym}.parquet")          # readers never see half a file
        n = x.groupby(x["ts"].dt.date).size()
        jump = (x["close"] / x["open"] - 1).abs().max()
        return f"{sym:5s} {len(x):6d} bars {x.ts.iloc[0]:%Y-%m-%d} -> {x.ts.iloc[-1]:%Y-%m-%d} days {len(n)} full {(n == n.median()).mean():.3f} close {x.close.iloc[-1]:.2f} max bar {jump:.3f}"
    todo = [s for s in a.symbols if not (out / f"{s}.parquet").exists()]
    with ThreadPoolExecutor(3) as ex:
        for line in ex.map(one, todo):
            print(line, flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
