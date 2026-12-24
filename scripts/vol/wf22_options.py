# WF22: hourly 30h at-the-money implied vol of BTC and ETH, 2020 -> 2026-10-21, rebuilt from the public
# 1m candles of EXPIRED Deribit options. The archive serves no option trade before 2024-11, but it does
# serve the candles of every expired instrument.
#   python scripts/vol/wf22_options.py download --coin BTC     resumable, one parquet per expiry
#   python scripts/vol/wf22_options.py estimate --coin BTC     data/wf22/iv_btc.parquet
#   python scripts/vol/wf22_options.py validate --coin BTC     only against the implied vol already on disk
# Causality: the strikes DOWNLOADED depend on the whole path of the perpetual inside the expiry's window;
# the strikes USED at hour t depend on data stamped before t+1h only. The first set contains every strike
# the second rule can ask for, so the wider choice leaves no trace in the output.
# No candle at or after 2026-10-22 is requested.
import argparse
import logging
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd
import requests

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from quantsys.utils import setup_logging                                  # noqa: E402
from quantsys.utils.atomic_save import atomic_save_parquet                # noqa: E402

log = logging.getLogger("quantsys.script.wf22_options")
_local = threading.local()

API = "https://history.deribit.com/api/v2/public/"
HOME = ROOT / "data" / "wf22"
RAW = HOME / "options_raw"
MIN, HOUR = 60_000, 3_600_000                                             # milliseconds
START = int(pd.Timestamp("2020-01-01", tz="UTC").timestamp() * 1000)
RESERVED = int(pd.Timestamp("2026-10-22", tz="UTC").timestamp() * 1000)
CHUNK = 5000                                                              # candles per call, longer calls are cut
TENOR = 30.0
FAR_H, NEAR_H = 54, 6                                                     # life of an expiry in which it can bracket 30h
OTM, ITM = 0.040, 0.005                                                   # log-moneyness requested, at 30h, times sqrt(T/30)
# Estimator, settled on 2026-01 -> 2026-10 against the implied vol on disk, then unchanged for every year
# and for ETH.
# Moneyness is measured in standard deviations of the option itself, so that one rule fits a vol of 30%
# with strikes every 0.5% and a vol of 100% with strikes every 2.5%.
WINDOW_H, MAX_Z, KERNEL_Z, DECAY_H, MIN_OBS = 12, 1.0, 0.4, 1.0, 3


# ---- download -------------------------------------------------------------------------------------

# One pace for all threads: bursts meet a 429, whose pause costs more than going slowly. Every 429 stops
# all threads and slows the pace by a quarter.
class Pace:
    def __init__(self, per_second: float):
        self.gap, self.next, self.lock = 1 / per_second, 0.0, threading.Lock()

    def wait(self) -> None:
        with self.lock:
            now = time.monotonic()
            due = max(now, self.next)
            self.next = due + self.gap
        time.sleep(due - now)

    def refused(self, pause: float) -> None:
        with self.lock:
            self.gap *= 1.25
            self.next = max(self.next, time.monotonic() + pause)
        log.warning(f"rate limit: pause {pause:.0f}s, then {1 / self.gap:.1f} requests/s")


PACE = Pace(8)


# One kept-alive session per thread: three times faster than a new TLS handshake per call.
def session_get(url, **kw):
    PACE.wait()
    if not hasattr(_local, "s"):
        _local.s = requests.Session()
    return _local.s.get(url, **kw)


def call(method: str, get=session_get, **params) -> dict | list:
    err = None
    for k in range(8):
        try:
            r = get(API + method, params=params, timeout=180 if method == "get_instruments" else 40)
            if r.status_code in (418, 429):
                PACE.refused(10 * (k + 1))
                err = f"http {r.status_code}"
                continue
            r.raise_for_status()
            return r.json()["result"]
        except (requests.RequestException, KeyError, ValueError) as e:
            err = type(e).__name__
            time.sleep(min(60, 2 ** k))
    raise RuntimeError(f"{method} {params.get('instrument_name', '')} failed after retries: {err}")


def candles(name: str, t0: int, t1: int, get=session_get) -> pd.DataFrame:
    r = call("get_tradingview_chart_data", get, instrument_name=name, start_timestamp=t0, end_timestamp=t1, resolution=1)
    if r["status"] not in ("ok", "no_data"):
        raise RuntimeError(f"{name}: status {r['status']}")
    return pd.DataFrame({"ts": np.array(r["ticks"], "int64"), "open": np.array(r["open"], float),
                         "close": np.array(r["close"], float), "volume": np.array(r["volume"], float)})


def perpetual(coin: str) -> pd.DataFrame:
    path = RAW / f"{coin}_perp_1m.parquet"
    if not path.exists():
        starts = range(START - 3 * 24 * HOUR, RESERVED, CHUNK * MIN)
        with ThreadPoolExecutor(4) as ex:
            p = list(ex.map(lambda t: candles(f"{coin}-PERPETUAL", t, min(t + CHUNK * MIN, RESERVED) - MIN), starts))
        d = pd.concat(p, ignore_index=True).drop_duplicates("ts").sort_values("ts", ignore_index=True)
        atomic_save_parquet(d[d["ts"] < RESERVED], path, index=False)
    return pd.read_parquet(path)


def instruments(coin: str) -> pd.DataFrame:
    path = RAW / f"{coin}_instruments.parquet"
    if not path.exists():
        d = pd.DataFrame(call("get_instruments", currency=coin, kind="option", expired="true"))
        d = d[["instrument_name", "strike", "option_type", "expiration_timestamp", "creation_timestamp"]]
        atomic_save_parquet(d, path, index=False)
    d = pd.read_parquet(path)
    # every expiry settles at 08:00 UTC; the archive also lists four misprinted BTC options at 08:20 on 2023-10-26
    d = d[d["expiration_timestamp"] % (24 * HOUR) == 8 * HOUR]
    return d[(d["expiration_timestamp"] > START) & (d["expiration_timestamp"] < RESERVED + FAR_H * HOUR)]


# Band of log(K/S) around the money for an option with h hours to run.
def band(h):
    return OTM * np.sqrt(np.asarray(h, float) / TENOR)


# Every instrument the estimator can ask for while this expiry is in its window.
def wanted(g: pd.DataFrame, perp: pd.DataFrame) -> pd.DataFrame:
    exp = int(g["expiration_timestamp"].iloc[0])
    p = perp[perp["ts"].between(exp - FAR_H * HOUR, exp - NEAR_H * HOUR - 1)]
    if p.empty:
        return g.iloc[:0]
    s, w = np.log((p["open"] + p["close"]).values / 2), band((exp - p["ts"].values) / HOUR)
    k, c = np.log(g["strike"].values), (g["option_type"] == "call").values
    lo = np.where(c, (s - ITM).min(), (s - w).min())
    hi = np.where(c, (s + w).max(), (s + ITM).max())
    return g[(k >= lo) & (k <= hi) & (g["creation_timestamp"] < exp - NEAR_H * HOUR).values]


def download(coin: str, workers: int) -> None:
    out = RAW / coin
    out.mkdir(parents=True, exist_ok=True)
    perp, ins = perpetual(coin), instruments(coin)
    # newest first: the estimator is settled on the overlap with the trade archive
    todo = [(e, g) for e, g in sorted(ins.groupby("expiration_timestamp"), reverse=True)]
    jobs = [(e, w, out / f"{pd.Timestamp(e, unit='ms'):%Y%m%d_%H}.parquet") for e, w in ((e, wanted(g, perp)) for e, g in todo)]
    left = [j for j in jobs if not j[2].exists()]
    total = sum(len(j[1]) for j in left)
    log.info(f"{coin}: {len(jobs)} expiries, {len(left)} to do, {total} requests")

    def one(name, e):
        d = candles(name, e - FAR_H * HOUR, min(e - NEAR_H * HOUR, RESERVED) - MIN)
        return d[d["volume"] > 0].assign(instrument_name=name)            # volume 0 repeats the previous price

    done, t0 = 0, time.time()
    with ThreadPoolExecutor(workers) as ex:
        for i, (e, w, path) in enumerate(left, 1):
            parts = list(ex.map(lambda n: one(n, e), w["instrument_name"]))
            d = pd.concat(parts, ignore_index=True) if parts else pd.DataFrame(
                columns=["ts", "open", "close", "volume", "instrument_name"])
            d = d.merge(w[["instrument_name", "strike", "option_type"]], on="instrument_name", how="left")
            atomic_save_parquet(d[["ts", "close", "volume", "strike", "option_type"]].astype({"ts": "int64"}), path, index=False)
            done += len(w)
            if i % 20 == 0 or i == len(left):
                rate = done / (time.time() - t0)
                log.info(f"{coin} {i}/{len(left)} expiries ({path.stem}), {done}/{total} requests, {rate:.1f}/s, "
                         f"{(total - done) / rate / 60:.0f} min left")


# ---- estimate -------------------------------------------------------------------------------------

def norm_cdf(x):
    from scipy.special import ndtr                                        # noqa: PLC0415
    return ndtr(x)


# Black-76 implied vol by bisection, price in coin (the premium is paid in the underlying) and no rate.
# NaN where the price is outside the no-arbitrage bounds or the vol outside [0.05, 5].
def implied_vol(price, m, years, call):
    price, m, years = (np.asarray(a, float) for a in (price, m, years))
    sign, root = np.where(call, 1.0, -1.0), np.sqrt(years)
    k = np.exp(m)                                                         # strike over forward

    def value(v):
        d1 = (-m + 0.5 * v * v * years) / (v * root)
        return sign * (norm_cdf(sign * d1) - k * norm_cdf(sign * (d1 - v * root)))

    lo, hi = np.full(price.shape, 0.05), np.full(price.shape, 5.0)
    bad = ~((price > value(lo)) & (price < value(hi)))
    for _ in range(40):
        mid = 0.5 * (lo + hi)
        up = value(mid) < price
        lo, hi = np.where(up, mid, lo), np.where(up, hi, mid)
    return np.where(bad, np.nan, 0.5 * (lo + hi))

# One row per traded minute of an option inside the band, at the perpetual's mid of the same minute.
# `known` is the instant the candle closes: nothing before it may use the row.
def observations(coin: str, perp: pd.DataFrame, files=None) -> pd.DataFrame:
    parts = []
    for f in files or sorted((RAW / coin).glob("*.parquet")):
        d = pd.read_parquet(f)
        if len(d):
            parts.append(d.assign(exp=int(pd.Timestamp(f.stem.replace("_", " ") + ":00").timestamp() * 1000)))
    d = pd.concat(parts, ignore_index=True)
    s = pd.Series((perp["open"] + perp["close"]).values / 2, index=perp["ts"].values)
    d["known"] = d["ts"] + MIN
    d["m"] = np.log(d["strike"] / d["ts"].map(s))
    d["h"] = (d["exp"] - d["known"]) / HOUR
    d["call"] = d["option_type"] == "call"
    d["iv"] = implied_vol(d["close"], d["m"], d["h"] / 8760, d["call"])
    d["z"] = d["m"] / (d["iv"] * np.sqrt(d["h"] / 8760))
    # Same band as the download, at this minute's price: a strike further out is on disk only if the price
    # went there later, so using it would let the future choose the strikes.
    otm = np.where(d["call"], d["m"], -d["m"])
    d = d[(d["h"] > 1) & (d["z"].abs() <= MAX_Z) & (otm >= -ITM) & (otm <= band(d["h"]))]
    return d.sort_values("known", kind="stable", ignore_index=True)[["known", "exp", "call", "z", "iv"]]


def weighted_median(v: np.ndarray, w: np.ndarray) -> float:
    i = np.argsort(v, kind="stable")
    c = np.cumsum(w[i])
    return float(v[i][np.searchsorted(c, c[-1] / 2)])


# Weights of the expiries (sorted hours to run) in the total variance at 30h; flat outside the listed
# range, refused when the only expiry is too far to stand for 30h (same limits as iv30_from_trades.py).
def tenor_iv(h: np.ndarray, iv: np.ndarray) -> tuple[float, slice]:
    j = int(np.searchsorted(h, TENOR))
    if j == 0:
        return (float(iv[0]), slice(0, 1)) if len(h) and h[0] <= 54 else (np.nan, slice(0, 0))
    if j == len(h):
        return (float(iv[-1]), slice(j - 1, j)) if h[-1] >= 18 else (np.nan, slice(0, 0))
    return float(np.sqrt(np.interp(TENOR, h, iv ** 2 * h) / TENOR)), slice(j - 1, j + 1)


# One value per bar t from the rows known by its close, t+1h. iv_age_h: hours from the newest trade of the
# staler of the expiries used to the close. iv_n: traded minutes behind the value.
def build(obs: pd.DataFrame, bars: pd.DatetimeIndex) -> pd.DataFrame:
    known, exp, z, iv = (obs[c].values for c in ("known", "exp", "z", "iv"))
    kernel = np.exp(-0.5 * (z / KERNEL_Z) ** 2)
    close = bars.values.astype("datetime64[ms]").astype("int64") + HOUR
    lo, hi = np.searchsorted(known, close - WINDOW_H * HOUR, "right"), np.searchsorted(known, close, "right")
    out = np.full((len(bars), 3), np.nan)
    out[:, 2] = 0
    for j, (c, a, b) in enumerate(zip(close, lo, hi)):
        e, v, age = exp[a:b], iv[a:b], (c - known[a:b]) / HOUR
        w = kernel[a:b] * np.exp(-age / DECAY_H)
        pts = []
        for x in np.unique(e[e > c + HOUR]):
            q = e == x
            if q.sum() >= MIN_OBS:
                pts.append(((x - c) / HOUR, weighted_median(v[q], w[q]), age[q].min(), q.sum()))
        if pts:
            p = np.array(pts)
            out[j, 0], used = tenor_iv(p[:, 0], p[:, 1])
            if np.isfinite(out[j, 0]):
                out[j, 1:] = p[used, 2].max(), p[used, 3].sum()
    return pd.DataFrame(out, index=bars.rename("t"), columns=["iv_30h", "iv_age_h", "iv_n"]).astype("float32")


def output(coin: str) -> Path:
    return HOME / f"iv_{coin.lower()}.parquet"


def estimate(coin: str) -> None:
    missing = [e for e in instruments(coin)["expiration_timestamp"].unique()
               if not (RAW / coin / f"{pd.Timestamp(e, unit='ms'):%Y%m%d_%H}.parquet").exists()]
    if missing:
        raise SystemExit(f"{coin}: {len(missing)} expiries not downloaded yet, run the download stage first")
    bars = pd.date_range(pd.Timestamp(START, unit="ms"), pd.Timestamp(RESERVED - HOUR, unit="ms"), freq="1h")
    d = build(observations(coin, perpetual(coin)), bars)
    atomic_save_parquet(d, output(coin))
    ok = d["iv_30h"].notna()
    t = pd.DataFrame({"coverage": ok, "median_iv": d["iv_30h"], "median_n": d["iv_n"].where(ok), "median_age_h": d["iv_age_h"],
                      "p99_age_h": d["iv_age_h"]}).groupby(d.index.year)
    log.info(f"{coin}: {len(d)} hours -> {output(coin).name}\n" + t.agg(
        {"coverage": "mean", "median_iv": "median", "median_n": "median", "median_age_h": "median",
         "p99_age_h": lambda x: x.quantile(0.99)}).round(4).to_string())


# Agreement with the measurements already on disk, in vol points. No realized variance, no return.
#   trades  30h ATM vol from the trade archive (venue IV per trade), BTC, 2024-11 onwards
#   mark    30h ATM vol of the recorded chain (venue mark IV), BTC, 2026-06 onwards
def validate(coin: str) -> None:
    if coin != "BTC":
        raise SystemExit("only BTC has an implied vol on disk to compare with")
    d = pd.read_parquet(output(coin))["iv_30h"].astype(float) * 100
    close = d.index + pd.Timedelta(hours=1)
    tr = pd.read_parquet(ROOT / "data/iv_hist/iv30_trades.parquet")
    tr = pd.Series(tr["iv30"].values, index=pd.to_datetime(tr["tick"], utc=True).dt.tz_localize(None))
    mk = pd.read_parquet(ROOT / "data/iv/atm_30h.parquet", columns=["timestamp", "iv_30h"]).dropna()
    mk["timestamp"] = pd.to_datetime(mk["timestamp"], utc=True).dt.tz_localize(None).astype("datetime64[ns]")
    mk = pd.merge_asof(pd.DataFrame({"timestamp": close.astype("datetime64[ns]")}), mk.sort_values("timestamp"),
                       on="timestamp", tolerance=pd.Timedelta(minutes=15))["iv_30h"]
    ref = pd.DataFrame({"trades": tr.reindex(close).values, "mark": mk.values}, index=d.index)
    ref = ref[ref.index >= tr.index.min() - pd.Timedelta(hours=1)]
    pairs = {"new vs trades": (d.reindex(ref.index), ref["trades"]), "new vs mark": (d.reindex(ref.index), ref["mark"]),
             "trades vs mark": (ref["trades"], ref["mark"])}
    for name, (x, y) in pairs.items():
        g = (x - y).dropna()
        log.info(f"{name}: n {len(g)}, |gap| median {g.abs().median():.2f} p90 {g.abs().quantile(0.9):.2f} "
                 f"p99 {g.abs().quantile(0.99):.2f} max {g.abs().max():.1f}, bias median {g.median():+.2f} mean {g.mean():+.2f}, "
                 f"present where the reference is {x[y.notna()].notna().mean():.4f}")


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        if hasattr(s, "reconfigure"):
            s.reconfigure(encoding="utf-8", errors="replace")
    setup_logging()
    ap = argparse.ArgumentParser(description="30h ATM implied vol from the candles of expired options")
    ap.add_argument("stage", choices=("download", "estimate", "validate"))
    ap.add_argument("--coin", choices=("BTC", "ETH"), default="BTC")
    ap.add_argument("--workers", type=int, default=4)
    a = ap.parse_args()
    if a.stage == "download":
        download(a.coin, a.workers)
    elif a.stage == "estimate":
        estimate(a.coin)
    else:
        validate(a.coin)
    return 0


if __name__ == "__main__":
    sys.exit(main())
