# PHASE1: one-minute bid bars from HistData.com (forex, metals, indices, oil), joined into five-minute bars in UTC.
# Personal research only: the prices are not republished and never enter git.
# Source clock: the site declares fixed EST, the data say otherwise. Measured weekly against the UTC minutes of US ETFs, the
# stamps are UTC-5 plus summer time, on the US dates through 2018 and on the European dates from 2019 (see to_utc).
# Resumable: an archive already on disk is not requested again. Rows from the reserved sample are cut in memory,
# before anything is written, so the raw archive of the cut month is rewritten without them.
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

SITE = "https://www.histdata.com"
PAGE = SITE + "/download-free-forex-historical-data/?/ascii/1-minute-bar-quotes/{}/{}"
RAW, OUT = Path("data/phase1/m5_raw"), Path("data/phase1/m5")
RESERVED = pd.Timestamp("2026-10-22", tz="UTC")
EST = pd.Timedelta(hours=5)
CUT = (RESERVED - EST).strftime("%Y%m%d %H%M%S").encode()               # winter offset: in summer it cuts one hour early
SYMBOLS = ("EURUSD XAUUSD SPXUSD USDJPY GBPUSD WTIUSD XAGUSD GRXEUR AUDUSD USDCAD USDCHF BCOUSD EURJPY NSXUSD NZDUSD "
           "EURGBP GBPJPY JPXJPY").split()
PERIODS = [str(y) for y in range(2016, 2026)] + [f"2026/{m}" for m in range(1, 11)]
# Stretches where the archive holds another instrument: GRXEUR drops to Euro Stoxx 50 levels, about a quarter of the DAX.
WRONG = {"GRXEUR": ("2020-06-15", "2023-12-03 23:00")}
ROW = re.compile(rb"\d{8} \d{6}(;\d+(\.\d+)?){5}")
MAX_BYTES = 200_000_000                                                  # refuses an archive that expands abnormally
LOCAL = threading.local()


def call(method: str, url: str, pause: float, **kw) -> requests.Response:
    if not hasattr(LOCAL, "s"):
        LOCAL.s = requests.Session()
        LOCAL.s.headers["User-Agent"] = "Mozilla/5.0 (compatible; python-requests)"
    for k in range(7):
        time.sleep(pause)
        try:
            r = LOCAL.s.request(method, url, timeout=120, **kw)
        except (requests.ConnectionError, requests.Timeout):
            r = None
        if r is not None and r.status_code == 200:
            return r
        if r is not None and r.status_code not in (429, 500, 502, 503, 504):
            break
        wait = r.headers.get("Retry-After", "") if r is not None else ""
        time.sleep(max(5 * 2 ** k, int(wait) if wait.isdigit() else 0))
    raise RuntimeError(f"{url}: HTTP {r.status_code if r is not None else 'no answer'}")


def rows_of(blob: bytes) -> bytes:
    with zipfile.ZipFile(io.BytesIO(blob)) as z:
        m = [i for i in z.infolist() if i.filename.lower().endswith(".csv")]
        if len(m) != 1 or m[0].file_size > MAX_BYTES:
            raise ValueError("unexpected archive content")
        return z.read(m[0])


def raw_path(sym: str, period: str) -> Path:
    y, _, m = period.partition("/")
    return RAW / sym / f"{y}{int(m):02d}.zip" if m else RAW / sym / f"{y}.zip"


def download(sym: str, period: str, pause: float) -> str:
    p = raw_path(sym, period)
    if p.exists():
        return "kept"
    url = PAGE.format(sym.lower(), period)
    form = re.search(r'<form id="file_down".*?</form>', call("GET", url, pause).text, re.S)
    if not form:
        raise RuntimeError(f"{sym} {period}: no download form")
    data = dict(re.findall(r'name="(\w+)" id="\w+" value="([^"]*)"', form.group(0)))
    blob = call("POST", SITE + "/get.php", pause, data=data, headers={"Referer": url}).content
    lines = rows_of(blob).split()                                        # date, "time;o;h;l;c;v" alternate
    lines = [d + b" " + t for d, t in zip(lines[::2], lines[1::2], strict=True)]
    bad = sum(ROW.fullmatch(x) is None for x in lines)
    if not lines or bad:
        raise ValueError(f"{sym} {period}: {bad} malformed rows of {len(lines)}")
    keep = [x for x in lines if x[:15] < CUT]
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(".part")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(f"{sym}_{p.stem}.csv", b"\n".join(keep) + b"\n")
    tmp.replace(p)
    return f"{len(keep)} rows"


def to_utc(raw: pd.Series) -> pd.Series:
    # Both clock changes fall on a closed weekend, so the trial time below never picks the wrong side of one.
    trial = (raw + EST).dt.tz_localize("UTC")
    def summer(tz: str, base: int) -> pd.Series:
        return trial.dt.tz_convert(tz).dt.tz_localize(None) - trial.dt.tz_localize(None) > pd.Timedelta(hours=base)
    dst = summer("America/New_York", -5).where(raw.dt.year < 2019, summer("Europe/London", 0))
    return trial - pd.to_timedelta(dst.astype(int), unit="h")


def minutes(sym: str, periods: list[str] = PERIODS) -> pd.DataFrame:
    parts = [pd.read_csv(io.BytesIO(rows_of(p.read_bytes())), sep=";", header=None,
                         names=["ts", "open", "high", "low", "close", "volume"], dtype={"ts": str})
             for p in sorted(raw_path(sym, q) for q in periods) if p.exists()]
    d = pd.concat(parts, ignore_index=True)
    d["ts"] = to_utc(pd.to_datetime(d["ts"], format="%Y%m%d %H%M%S"))
    if d["ts"].max() >= RESERVED:
        raise ValueError(f"{sym}: rows from the reserved sample")
    if sym in WRONG:
        a, b = (pd.Timestamp(x, tz="UTC") for x in WRONG[sym])
        d = d[(d["ts"] < a) | (d["ts"] >= b)]
    return d.sort_values("ts", kind="stable")


def build(sym: str, periods: list[str]) -> str:
    d = minutes(sym, periods)
    dup = int(d["ts"].duplicated().sum())                                # a repeated minute is merged, not dropped
    top, low = d[["open", "close"]].max(axis=1), d[["open", "close"]].min(axis=1)
    bad = int(((d["high"] < top) | (d["low"] > low) | (d["low"] <= 0)).sum())
    x = d.groupby(d["ts"].dt.floor("5min")).agg(open=("open", "first"), high=("high", "max"), low=("low", "min"),
                                                close=("close", "last"), volume=("volume", "sum"), n_min=("ts", "nunique"))
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = OUT / f"{sym}.part"
    x.rename_axis("ts").reset_index().to_parquet(tmp, index=False)
    tmp.replace(OUT / f"{sym}.parquet")
    return f"{len(d) - dup} minutes, {len(x)} bars, {x.index[0]} / {x.index[-1]}, duplicates {dup}, bad OHLC {bad}"


def main() -> int:
    ap = argparse.ArgumentParser(description="PHASE1: HistData minutes to five-minute UTC bars, up to the reserved sample")
    ap.add_argument("--symbols", nargs="*", default=SYMBOLS)
    ap.add_argument("--periods", nargs="*", default=PERIODS, help="YYYY, or YYYY/M for 2026")
    ap.add_argument("--pause", type=float, default=1.5, help="seconds before each request")
    ap.add_argument("--workers", type=int, default=2, choices=(1, 2))
    ap.add_argument("--no-build", action="store_true", help="download only")
    a = ap.parse_args()
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    failed = 0
    for sym in a.symbols:
        t0 = time.time()
        with ThreadPoolExecutor(a.workers) as ex:
            jobs = {p: ex.submit(download, sym, p, a.pause) for p in a.periods}
        errors = {p: j.exception() for p, j in jobs.items() if j.exception()}
        for p, e in errors.items():
            print(f"{sym} {p}: FAILED {type(e).__name__} {e}", flush=True)
        failed += len(errors)
        size = sum(f.stat().st_size for f in (RAW / sym).glob("*.zip")) / 1e6
        print(f"{sym}: {len(jobs) - len(errors)}/{len(jobs)} archives, {size:.1f} MB, {time.time() - t0:.0f} s", flush=True)
        if not a.no_build and not errors:                               # never a series with a silent hole
            print(f"{sym}: {build(sym, a.periods)}", flush=True)
    return 1 if failed else 0


if __name__ == "__main__":
    raise SystemExit(main())
