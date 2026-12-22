# STRAT2 DATA (pre-reg 2026-12-22): daily klines and funding of every USDT perpetual
# Binance ever listed, delisted ones included, so the universe has no survivorship bias.
# Symbols come from the public archive listing, not from the live exchange info.
# Bars are requested only up to END (exclusive): the reserved sample never reaches disk.
# Output: data/xs2/klines.parquet, data/xs2/funding.parquet (daily sums). Resumable.
import argparse
import io
import re
import sys
import threading
import time
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "data" / "xs2"
S3 = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision"
VISION, FAPI = "https://data.binance.vision", "https://fapi.binance.com/fapi/v1"
START, END = pd.Timestamp("2020-06-01", tz="UTC"), pd.Timestamp("2026-10-22", tz="UTC")
NOT_COINS = re.compile(r"^(USDC|BUSD|FDUSD|TUSD|USDE|USD1|XAU|XAG|PAXG|XAUT|BTCDOM|DEFI|FOOTBALL|BLUEBIRD)")


# Shared pacing: at most `per_min` calls a minute over all threads.
class Pace:
    def __init__(self, per_min):
        self.dt, self.next, self.lock = 60 / per_min, 0.0, threading.Lock()

    def wait(self):
        with self.lock:
            now = time.monotonic()
            self.next = max(self.next + self.dt, now)
            d = self.next - now
        time.sleep(d)


def get(url, params=None, pace=None, ok404=False):
    for k in range(6):
        if pace:
            pace.wait()
        try:
            r = requests.get(url, params=params, timeout=30)
        except requests.RequestException:
            time.sleep(2 ** k)
            continue
        if r.ok or r.status_code == 400 or (ok404 and r.status_code == 404):
            return r
        time.sleep(30 if r.status_code in (418, 429) else 2 ** k)
    raise RuntimeError(f"no answer after retries: {url.split('?')[0]}")


def listing(prefix, tag="Prefix"):
    out, marker = [], ""
    while True:
        t = get(S3, {"delimiter": "/", "prefix": prefix, "marker": marker}).text
        page = [x for x in re.findall(rf"<{tag}>([^<]+)</{tag}>", t) if x != prefix]
        out += page
        if "<IsTruncated>true" not in t or not page:
            return out
        marker = page[-1]


def symbols():
    s = [p.split("/")[-2] for p in listing("data/futures/um/monthly/klines/")]
    info = get(f"{FAPI}/exchangeInfo").json()["symbols"]
    other = {x["symbol"] for x in info if x.get("underlyingType", "COIN") != "COIN"}
    return sorted(x for x in s if x.endswith("USDT") and x not in other and not NOT_COINS.match(x))


KPACE, FPACE = Pace(200), Pace(95)


def klines(sym):
    rows, t = [], int(START.timestamp() * 1000)
    end = int(END.timestamp() * 1000) - 1
    while t < end:
        r = get(f"{FAPI}/klines", {"symbol": sym, "interval": "1d", "startTime": t, "endTime": end, "limit": 1500}, KPACE)
        if r.status_code == 400:
            return archived(sym)                                  # delisted and no longer served
        p = r.json()
        rows += [(x[0], float(x[4]), float(x[7])) for x in p]
        if len(p) < 1500:
            break
        t = p[-1][0] + 1
    return pd.DataFrame(rows, columns=["t", "close", "quote"]).assign(symbol=sym)


def archived(sym):
    rows = []
    for k in listing(f"data/futures/um/monthly/klines/{sym}/1d/", "Key"):
        if k.endswith(".zip"):
            z = zipfile.ZipFile(io.BytesIO(get(f"{VISION}/{k}").content))
            for ln in z.read(z.namelist()[0]).decode().splitlines():
                x = ln.split(",")
                if x[0].isdigit():
                    rows.append((int(x[0]), float(x[4]), float(x[7])))
    d = pd.DataFrame(rows, columns=["t", "close", "quote"]).assign(symbol=sym)
    return d[(d["t"] >= START.timestamp() * 1000) & (d["t"] < END.timestamp() * 1000)]


def funding(sym):
    rows, t, end = [], int(START.timestamp() * 1000), int(END.timestamp() * 1000) - 1
    while t < end:
        p = get(f"{FAPI}/fundingRate", {"symbol": sym, "startTime": t, "endTime": end, "limit": 1000}, FPACE).json()
        if not isinstance(p, list) or not p:
            break
        rows += [(x["fundingTime"], float(x["fundingRate"])) for x in p]
        if len(p) < 1000:
            break
        t = p[-1]["fundingTime"] + 1
    d = pd.DataFrame(rows, columns=["t", "rate"])
    # paid at 00:00 belongs to the bar that has just closed: 1 ms back before flooring.
    d["day"] = pd.to_datetime(d["t"] // 1000 * 1000 - 1, unit="ms", utc=True).dt.floor("D")
    return d.groupby("day", as_index=False)["rate"].sum().assign(symbol=sym)


def main():
    ap = argparse.ArgumentParser(description="STRAT2 data: daily klines and funding of all USDT perpetuals")
    ap.add_argument("--workers", type=int, default=6)
    a = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    kp, fp = OUT / "klines.parquet", OUT / "funding.parquet"
    if not kp.exists():
        s = symbols()
        with ThreadPoolExecutor(a.workers) as ex:
            k = pd.concat([x for x in ex.map(klines, s) if len(x)], ignore_index=True)
        k["day"] = pd.to_datetime(k["t"], unit="ms", utc=True)
        k.drop(columns="t").to_parquet(kp, index=False)
        print(f"klines: {k['symbol'].nunique()} of {len(s)} symbols, {len(k):,} bars, last {k['day'].max()}", flush=True)
    from xs2_factors import members, panel                        # noqa: PLC0415
    c, q = panel(pd.read_parquet(kp))
    ever = sorted(c.columns[members(c, q).any()])
    print(f"ever in the universe: {len(ever)}", flush=True)
    with ThreadPoolExecutor(a.workers) as ex:
        f = pd.concat(list(ex.map(funding, ever)), ignore_index=True)
    f.to_parquet(fp, index=False)
    print(f"funding: {f['symbol'].nunique()} symbols, {len(f):,} symbol-days")


if __name__ == "__main__":
    main()
