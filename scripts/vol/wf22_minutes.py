# WF22: variance measures of BTC and ETH spot from 5-minute bars, one row per hour, for the walk-forward
# evaluation on labels 2022-2024. Hour t holds the twelve 5m bars opened in [t, t+1h): every value is
# known at t+1h, when the hourly bar closes. No further shift is applied here.
#   download | build | check
#   data/wf22/minutes_raw/<symbol>/*.zip   archive files, each verified against its published SHA-256
#   data/wf22/rv5_btc.parquet, rv5_eth.parquet   measures, full hourly grid, NaN where bars are missing
#   data/wf22/rv5_target_btc.parquet   LABEL, looks 30 hours ahead: never an input
# No stage relates a measure to later variance. Nothing from the reserved sample is requested.
import argparse
import hashlib
import io
import json
import sys
import time
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from quantsys.model.vol_metrics import _BV_SCALE, EPS, build_har_cj_frame  # noqa: E402

BASE = "https://data.binance.vision/data/spot"
SYMBOLS = {"BTCUSDT": "btc", "ETHUSDT": "eth"}
CANDLES = {"BTCUSDT": Path("data/raw_candles.parquet"), "ETHUSDT": Path("data/pan1/ETHUSDT_candles.parquet")}
FIRST, LAST_DAY, RESERVED = "2019-01", pd.Timestamp("2026-10-21"), pd.Timestamp("2026-10-22")
LAST_LABEL = pd.Timestamp("2024-12-31 23:00")
HOME = Path("data/wf22")
RAW = HOME / "minutes_raw"
M, STEP, H = 12, pd.Timedelta(minutes=5), 30
RV_H = (1, 3, 6, 12, 24, 48, 120, 240, 720)      # horizons of the hourly tree inputs (tab1_judge.RV_H)
PK_H, SHAPE_H, MIN_BARS = (1, 6, 24), 24, 0.90
COLS = ["open_time", "open", "high", "low", "close", "volume", "close_time", "quote_vol", "trades", "taker_buy_vol",
        "taker_buy_quote_vol", "ignore"]
HOURLY = ("m5_n", "m5_rv", "m5_bv", "m5_rsneg", "m5_rq", "m5_pk")      # levels of one hour, building blocks
# Inputs fixed ex ante:
#   m5_lrv_k      the hourly inputs lrv_k with twelve times the returns, so less measurement error
#   m5_xc_h/w/m   jump-robust variance over the HAR-C windows
#   m5_lpk_k      range estimator, more efficient than squared returns over a few hours
#   m5_jump_24    log RV/C: variance due to jumps decays faster than the continuous part
#   m5_negshare_24  share of variance from negative returns (leverage effect), an input and never a target
#   m5_rqrel_24   log relative standard error of the 24h RV: how far to trust the last day (HAR-Q)
FEATURES = (*(f"m5_lrv_{k}" for k in RV_H), "m5_xc_h", "m5_xc_w", "m5_xc_m", *(f"m5_lpk_{k}" for k in PK_H),
            f"m5_jump_{SHAPE_H}", f"m5_negshare_{SHAPE_H}", f"m5_rqrel_{SHAPE_H}")


# ---- archive --------------------------------------------------------------------------------------

# Monthly files up to the month before the last day, then daily files: the monthly file of the last
# month would contain reserved bars.
def jobs(sym: str) -> list:
    months = pd.period_range(FIRST, LAST_DAY.to_period("M") - 1, freq="M")
    days = pd.date_range(LAST_DAY.replace(day=1), LAST_DAY, freq="D")
    return [("monthly", sym, str(m)) for m in months] + [("daily", sym, f"{d:%Y-%m-%d}") for d in days]


def zip_path(job) -> Path:
    return RAW / job[1] / f"{job[1]}-5m-{job[2]}.zip"


def get(url: str) -> bytes:
    for k in range(6):
        try:
            with urllib.request.urlopen(url, timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 404 or k == 5:
                raise
            time.sleep(30 if e.code in (418, 429) else 2 ** k)
        except OSError:
            if k == 5:
                raise
            time.sleep(2 ** k)


def fetch(job) -> int:
    p = zip_path(job)
    if p.exists():
        return 0
    url = f"{BASE}/{job[0]}/klines/{job[1]}/5m/{p.name}"
    raw, want = get(url), get(url + ".CHECKSUM").decode().split()[0]
    if hashlib.sha256(raw).hexdigest() != want:
        raise RuntimeError(f"{p.name}: checksum mismatch")
    tmp = p.with_suffix(".part")
    tmp.write_bytes(raw)
    tmp.replace(p)
    return 1


def download() -> dict:
    out = {}
    for sym in SYMBOLS:
        (RAW / sym).mkdir(parents=True, exist_ok=True)
        with ThreadPoolExecutor(4) as ex:
            out[sym] = {"files": len(jobs(sym)), "new": sum(ex.map(fetch, jobs(sym)))}
    return out


# One archive file. Spot timestamps are in milliseconds up to 2024 and in microseconds from 2025.
def parse(raw: bytes) -> pd.DataFrame:
    d = pd.read_csv(io.BytesIO(raw), header=None, names=COLS, low_memory=False)
    if str(d.iloc[0, 0]) == "open_time":
        d = d.iloc[1:]
    ts = d["open_time"].astype(np.int64)
    if (ts > 10 ** 14).nunique() != 1:
        raise RuntimeError("two timestamp units in one file")
    d.index = pd.DatetimeIndex(pd.to_datetime(ts.values, unit="us" if ts.iloc[0] > 10 ** 14 else "ms")).as_unit("ns")
    if (d.index != d.index.floor("5min")).any():
        raise RuntimeError("bar off the 5-minute grid")
    return d[["open", "high", "low", "close", "volume"]].astype(np.float64)


def load_bars(sym: str) -> pd.DataFrame:
    parts = []
    for job in jobs(sym):
        with zipfile.ZipFile(zip_path(job)) as z:
            d = parse(z.read(zip_path(job).with_suffix(".csv").name))
        lo = pd.Timestamp(job[2])
        hi = lo + (pd.DateOffset(months=1) if job[0] == "monthly" else pd.Timedelta(days=1))
        if d.index[0] < lo or d.index[-1] >= hi:
            raise RuntimeError(f"{zip_path(job).name}: bars outside its period")
        parts.append(d)
    b = pd.concat(parts)
    if not b.index.is_monotonic_increasing or b.index.has_duplicates or b.index[-1] >= RESERVED:
        raise RuntimeError(f"{sym}: unsorted, duplicated or reserved bars")
    if not ((b["low"] > 0) & (b["high"] >= b[["open", "close"]].max(axis=1)) & (b["low"] <= b[["open", "close"]].min(axis=1))).all():
        raise RuntimeError(f"{sym}: inconsistent bar")
    return b


# ---- measures -------------------------------------------------------------------------------------

# Sums by hour over the available bars, one row per hour that has at least one. A return always joins two
# consecutive available bars, so the move across a halt falls on the bar that reopens, as it does with
# hourly candles. n counts the returns that span five minutes and end on a traded bar: a full hour has 12.
# Bars without volume are the archive's filler during halts (56 since 2019, the same ones on both coins).
def hourly(bars: pd.DataFrame) -> pd.DataFrame:
    r = np.log(bars["close"]).diff()
    a = r.abs()
    p = pd.DataFrame({"n": ((bars.index.to_series().diff() == STEP) & (bars["volume"] > 0)).astype(float), "rv": r ** 2, "bv": _BV_SCALE * a * a.shift(1),
                      "rsneg": r.clip(upper=0) ** 2, "rq": M / 3 * r ** 4,
                      "pk": np.log(bars["high"] / bars["low"]) ** 2 / (4 * np.log(2))})
    g = p.groupby(bars.index.floor("h"))
    h = g.sum()
    h.index.name = "t"
    return h


# C and J over the windows and with the scaling of build_har_cj_frame: C = min(RV, BV), J = RV - C, both
# sums over the last h, 7d and 30d hourly rows, the last two brought back to h bars.
def continuous(hours: pd.DataFrame, h: int = H, bars_day: int = 24) -> pd.DataFrame:
    out = {}
    for tag, k in (("h", h), ("w", 7 * bars_day), ("m", 30 * bars_day)):
        rv, bv = (hours[c].rolling(k).sum() * (h / k) for c in ("rv", "bv"))
        c = np.minimum(rv, bv)
        out[f"xc_{tag}"], out[f"xj_{tag}"] = np.log(c + EPS), np.log1p(rv - c)
    return pd.DataFrame(out)


# Twin of build_har_cj_frame: same index, columns and target y (hourly candles), regressors from 5m bars.
# fam3_judge.refit_har runs on it unchanged. `raw` are the hourly candles, `hours` comes from hourly().
def har5_frame(raw: pd.DataFrame, hours: pd.DataFrame, h: int = H, bars_day: int = 24) -> pd.DataFrame:
    har = build_har_cj_frame(raw, h, bars_day)
    t = pd.DatetimeIndex(pd.to_datetime(raw["open_time"], utc=True)).tz_localize(None).as_unit("ns").sort_values()
    if len(t.difference(hours.index)):
        raise RuntimeError(f"{len(t.difference(hours.index))} candles without 5m bars")
    inside = hours[(hours.index >= t[0]) & (hours.index <= t[-1])]
    # an hour with 5m bars but no candle (one halt, 2020-12-21 14:00) joins the next candle, as its return does there
    x = continuous(inside.groupby(t[t.searchsorted(inside.index)]).sum(), h, bars_day).reindex(pd.DatetimeIndex(har.index).as_unit("ns"))
    out = har.copy()
    for c in x:
        out[c] = x[c].values
    if not np.isfinite(out.values).all():
        raise RuntimeError("missing 5m regressors")
    return out


# Rolling windows count rows (hours that traded), like the hourly inputs. A window with less than 90% of
# its 5m returns is missing; so is the level of any incomplete hour.
def features(bars: pd.DataFrame) -> pd.DataFrame:
    x = hourly(bars)
    ok = {k: x["n"].rolling(k).sum() >= MIN_BARS * M * k for k in {*RV_H, *PK_H, H, 168, SHAPE_H}}
    s = {c: x[c].rolling(SHAPE_H).sum() for c in ("rv", "bv", "rsneg", "rq")}
    f = {c: x[c[3:]].where((x["n"] == M) | (c == "m5_n")) for c in HOURLY}
    f |= {f"m5_lrv_{k}": np.log(x["rv"].rolling(k).mean() + EPS).where(ok[k]) for k in RV_H}
    c = continuous(x)
    f |= {f"m5_xc_{tag}": c[f"xc_{tag}"].where(ok[k]) for tag, k in (("h", H), ("w", 168), ("m", 720))}
    f |= {f"m5_lpk_{k}": np.log(x["pk"].rolling(k).mean() + EPS).where(ok[k]) for k in PK_H}
    good = ok[SHAPE_H] & (s["rv"] > 0)
    f[f"m5_jump_{SHAPE_H}"] = np.log((s["rv"] + EPS) / (np.minimum(s["rv"], s["bv"]) + EPS)).where(good)
    f[f"m5_negshare_{SHAPE_H}"] = (s["rsneg"] / s["rv"]).where(good)
    f[f"m5_rqrel_{SHAPE_H}"] = (0.5 * np.log(s["rq"] / 6) - np.log(s["rv"])).where(good)      # sd(RV) = sqrt(2/M * sum of hourly RQ)
    out = pd.DataFrame(f)[[*HOURLY, *FEATURES]]
    grid = pd.date_range(out.index[0], out.index[-1], freq="h", name="t")
    out = out.reindex(grid)
    out["m5_n"] = out["m5_n"].fillna(0)
    return out.astype(np.float32)


# LABEL for off-gate evaluation: 5m realized variance of rows t+1..t+30. Column and index names differ
# from the measures on purpose, so that no prefix selection or join on t can pick it up.
def label30(bars: pd.DataFrame) -> pd.DataFrame:
    x = hourly(bars)
    y = pd.DataFrame({"LABEL_m5_target30": x["rv"].rolling(H).sum().shift(-H), "LABEL_n_returns": x["n"].rolling(H).sum().shift(-H)})
    y.index.name = "label_t"
    return y[y.index <= LAST_LABEL].dropna()


def save(d: pd.DataFrame, p: Path):
    tmp = p.with_suffix(".part")
    d.to_parquet(tmp)
    tmp.replace(p)


def build() -> dict:
    out = {}
    for sym, tag in SYMBOLS.items():
        bars = load_bars(sym)
        f = features(bars)
        save(f, HOME / f"rv5_{tag}.parquet")
        out[tag] = {"rows": len(f), "from": str(f.index[0]), "to": str(f.index[-1]), "columns": f.shape[1]}
        if sym == "BTCUSDT":
            y = label30(bars)
            save(y, HOME / "rv5_target_btc.parquet")
            out["label"] = {"rows": len(y), "from": str(y.index[0]), "to": str(y.index[-1])}
    return out


# ---- checks ---------------------------------------------------------------------------------------

def check_one(sym: str, tag: str) -> dict:
    bars, f = load_bars(sym), pd.read_parquet(HOME / f"rv5_{tag}.parquet")
    raw = pd.read_parquet(CANDLES[sym]).sort_values("open_time")
    raw.index = pd.DatetimeIndex(pd.to_datetime(raw["open_time"], utc=True)).tz_localize(None).as_unit("ns")
    last = bars.groupby(bars.index.floor("h")).agg(close=("close", "last"), high=("high", "max"), low=("low", "min"), n=("close", "size"))
    both = last.index.intersection(raw.index)
    diff = {c: (last.loc[both, c] / raw.loc[both, c] - 1).abs() for c in ("close", "high", "low")}
    grid = pd.Series(1, pd.date_range(bars.index[0], RESERVED - STEP, freq="5min"))
    absent = grid[~grid.index.isin(bars.index)]
    # agreement of two measurements of the same past 24 hours
    lr2 = np.log(raw["close"]).diff() ** 2
    gap = (f["m5_lrv_24"] - np.log(lr2.rolling(24).mean() + EPS).reindex(f.index)).dropna()
    har = har5_frame(raw.reset_index(drop=True), hourly(bars))
    base = build_har_cj_frame(raw.reset_index(drop=True), H, 24)
    rng, cuts = np.random.default_rng(0), []
    for i in rng.integers(len(bars) // 4, len(bars), 5):
        cut = bars.index[i]
        g = features(bars[bars.index + STEP <= cut])
        g = g[g.index + pd.Timedelta(hours=1) <= cut]
        cuts.append({"cut": str(cut), "rows": len(g), "identical": g.equals(f.loc[g.index[0]:g.index[-1]])})
    year = f.index.year
    return {"bars": len(bars), "missing_bars_by_year": absent.groupby(absent.index.year).size().to_dict(),
            "zero_volume_bars_by_year": bars["volume"].eq(0).groupby(bars.index.year).sum().to_dict(),
            "zero_return_share_by_year": np.log(bars["close"]).diff().eq(0).groupby(bars.index.year).mean().round(4).to_dict(),
            "hours_compared": len(both), "hours_only_in_candles": [str(t) for t in raw.index.difference(last.index)],
            "hours_only_in_5m": [str(t) for t in last.index.difference(raw.index) if t <= raw.index[-1]],
            "mismatches": {c: {"n": int((d > 1e-9).sum()), "worst": float(d.max()), "when": {str(t): float(v) for t, v in d[d > 1e-9][:10].items()}}
                           for c, d in diff.items()},
            "incomplete_hours_by_year": ((f["m5_n"] < M)).groupby(year).sum().astype(int).to_dict(),
            "coverage_by_year": f[["m5_rv", "m5_lrv_1", "m5_lrv_24", "m5_lrv_720", "m5_xc_h"]].notna().groupby(year).mean().round(4).T.to_dict(),
            "log_rv24_5m_minus_1h_by_year": gap.groupby(gap.index.year).describe()[["50%", "std"]].round(3).T.to_dict(),
            "har5": {"rows": len(har), "same_index": har.index.equals(base.index), "same_columns": list(har) == list(base),
                     "same_target": har["y"].equals(base["y"])},
            "causality": cuts}


def check() -> dict:
    return {tag: check_one(sym, tag) for sym, tag in SYMBOLS.items()}


def main() -> int:
    ap = argparse.ArgumentParser(description="WF22: variance measures from 5-minute spot bars")
    ap.add_argument("stage", choices=["download", "build", "check"])
    print(json.dumps({"download": download, "build": build, "check": check}[ap.parse_args().stage](), indent=1))
    return 0


if __name__ == "__main__":
    for _st in (sys.stdout, sys.stderr):
        _st.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
