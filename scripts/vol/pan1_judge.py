# PAN1 (pre-reg 2026-12-23): 30h variance on ten coins whose forecasts nobody has ever scored here.
#   A1  zero-shot: CONF1's frozen weights (network and trees, trained on BTC only) against each coin's
#       own daily WLS HAR-C. Only the input scaler is re-estimated, on the coin's training period.
#   A2  one tree model trained on the pooled coins against one tree model per coin
#   A3  the pooled model with market-wide variance among its inputs against the pooled model without
# Statistic: QLIKE averaged over the ten coins hour by hour, then Diebold-Mariano with HAC 30 on that
# single series, so the correlation between coins is inside the error. Holm m = 3, val first, test once.
# BTC enters the training pool but no hypothesis: its val and test have been read many times.
#   download | prepare | check | fit | val | test
# Bars are requested only before the reserved sample. Nothing outside data/pan1 is written, except reports.
import argparse
import importlib.util
import json
import os
import sys
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
_s = importlib.util.spec_from_file_location("conf1_judge", Path(__file__).with_name("conf1_judge.py"))
C1 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(C1)
TB, F3 = C1.TB, C1.F3

BTC = "BTCUSDT"
COINS = ("ETHUSDT", "SOLUSDT", "XRPUSDT", "DOGEUSDT", "BNBUSDT", "ADAUSDT", "AVAXUSDT", "LTCUSDT", "ETCUSDT", "LINKUSDT")
RESERVED = pd.Timestamp("2026-10-22", tz="UTC")
TRAIN_END = pd.Timestamp("2025-01-23 20:00")                            # last training label of the published split
SPLITS = {"val": ("2025-01-26", "2025-10-08"), "test": ("2025-10-21 02:00", "2026-10-20 12:00")}
CRASH = ("2025-10-08", "2025-10-21 02:00")                              # in no split, reported off gate
BTC_READ_TO = pd.Timestamp("2026-07-18 07:00")                          # last label of BTC's published test split
WARMUP_D, WINDOW, PATIENCE = 180, C1.WINDOW, 100
SCREEN = {"A1": 0.97, "A2": 0.98, "A3": 0.98}
MATERIAL = {"A1": 0.95, "A2": 0.97, "A3": 0.97}
PAIRS = {"A1": ("zero", "wls"), "A2": ("pool", "own"), "A3": ("pool_mkt", "pool")}
M_FAMILY, ALPHA, MIN_COVERAGE = 3, 0.05, 0.90
MARKET_H = (1, 6, 24, 120, 720)
HOME, OUT = Path("data/pan1"), Path("results/vols")


def report(stage: str) -> Path:
    return OUT / f"pan1_{stage}.json"


# ---- data -----------------------------------------------------------------------------------------

def pages(url: str, sym: str, key, extra: dict) -> list:
    import requests                                                     # noqa: PLC0415
    rows, t, end = [], int(pd.Timestamp("2019-01-01", tz="UTC").timestamp() * 1000), int(RESERVED.timestamp() * 1000) - 1
    while t <= end:
        for k in range(6):
            r = requests.get(url, params={"symbol": sym, "startTime": t, "endTime": end, "limit": 1000, **extra}, timeout=30)
            if r.ok:
                break
            time.sleep(30 if r.status_code in (418, 429) else 2 ** k)
        r.raise_for_status()
        p = r.json()
        if not p:
            break
        rows += p
        t = key(p[-1]) + 1
        time.sleep(0.2)
    return rows


def fetch(sym: str) -> str:
    from quantsys import data as qd                                     # noqa: PLC0415
    kp, fp = HOME / f"{sym}_candles.parquet", HOME / f"{sym}_funding.parquet"
    if not kp.exists():
        raw = qd._sanitize(qd._raw_to_df(pages(f"{qd.BINANCE_REST}/klines", sym, lambda x: x[0], {"interval": "1h"})), "1h")
        raw[raw["open_time"] < RESERVED].to_parquet(kp, index=False)
    if not fp.exists():
        f = pages(f"{qd.BINANCE_FAPI_REST}/fundingRate", sym, lambda x: x["fundingTime"], {})
        f = pd.DataFrame({"open_time": pd.to_datetime([x["fundingTime"] for x in f], unit="ms", utc=True),
                          "funding_rate": [float(x["fundingRate"]) for x in f]})
        f[f["open_time"] < RESERVED].to_parquet(fp, index=False)
    a, b = pd.read_parquet(kp), pd.read_parquet(fp)
    return f"{len(a)} candles {a['open_time'].min()} -> {a['open_time'].max()}, {len(b)} funding from {b['open_time'].min()}"


def download() -> dict:
    HOME.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(4) as ex:
        return dict(zip((BTC, *COINS), ex.map(fetch, (BTC, *COINS))))


# Inputs of one coin for every label: scaled features ending one bar before the label (as the network
# sees them), variances over nine horizons and HAR-C terms moved to BTC's training median, so that the
# trees fitted on BTC meet the level they know. Scaler and medians come from the training period.
def inputs(raw: pd.DataFrame, funding: pd.DataFrame, lay: dict) -> dict:
    from quantsys.features import FeatureBuilder                        # noqa: PLC0415
    fb = FeatureBuilder(interval_minutes=60, target_type="log_rv", **lay["builder"])
    feat = fb.build(raw, fit=False, normalize=False, funding_df=funding, keep_unlabeled=True)
    at = pd.DatetimeIndex(pd.to_datetime(feat["open_time"], utc=True)).tz_localize(None)
    fb.fit_scaler_only(feat[np.asarray(at <= TRAIN_END) & feat["target_ret"].notna().values])
    i = fb._scale_cols.index("target_ret")
    center, scale = float(fb.scaler.center_[i]), float(fb.scaler.scale_[i])
    v = fb._normalize(feat, fit=False)[lay["features"]].astype(np.float32).set_axis(at)
    keep = [c for c in lay["features"] if c not in TB.LEVELS]
    dyn = [c for c in lay["features"][:lay["n_dynamic"]] if c in keep]
    parts = [v[keep]] + [v[dyn].astype(float).rolling(k).mean().add_suffix(f"_m{k}") for k in TB.MEANS]
    har = F3.build_har_cj_frame(raw, F3.H, 24)
    rv = TB.rv_features(pd.Series(raw["close"].astype(float).values, index=raw["open_time"].dt.tz_localize(None)))
    level = rv.join(har[F3.HAR_C_COLS])
    x = pd.concat([*parts, level], axis=1).shift(1)
    whole = pd.Series(C1.whole(at, at), index=at) & v.notna().all(axis=1).rolling(WINDOW).sum().shift(1).eq(WINDOW)
    return {"x": x, "v": v, "har": har, "whole": whole, "center": center, "scale": scale, "level_cols": list(level.columns)}


# Log of the floor under the daily WLS forecast: the smallest variance in its estimation window. A
# forecast sitting on it is a failed fit, not a forecast (26 hours of DOGE in February 2021).
def har_floor(har: pd.DataFrame, idx: pd.DatetimeIndex) -> pd.Series:
    ts, y, out = har.index, har["y"].values, []
    for day, g in pd.Series(0, index=idx).groupby(idx.floor("D")):
        end = day - pd.Timedelta(hours=F3.EMBARGO_H)
        out.append(pd.Series(y[ts.searchsorted(end - pd.Timedelta(days=F3.WINDOW_D), "right"):ts.searchsorted(end, "right")].min(), g.index))
    return pd.concat(out)


def prepare_one(sym: str) -> str:
    lay = json.loads((C1.FROZEN / "layout.json").read_text(encoding="utf-8"))
    raw = C1.read_candles(HOME / f"{sym}_candles.parquet")
    p = inputs(raw, pd.read_parquet(HOME / f"{sym}_funding.parquet"), lay)
    first = max(pd.Timestamp(TB.FIRST), p["har"].index[0] + pd.Timedelta(days=WARMUP_D))
    t = p["har"].index[(p["har"].index >= first) & p["whole"].reindex(p["har"].index, fill_value=False).values]
    x = p["x"].loc[t].copy()
    med = x.loc[t <= TRAIN_END, p["level_cols"]].median()
    out = x.astype(np.float32).assign(y=p["har"].loc[t, "y"], wls=F3.refit_har(p["har"], t)["wls"],
                                      wls_lag=F3.refit_har(C1.lagged(p["har"]), t)["wls"])
    out["on_floor"] = out["wls_lag"] <= har_floor(C1.lagged(p["har"]), t) + 1e-9
    out.to_parquet(HOME / f"{sym}_inputs.parquet")
    p["v"][p["v"].index >= pd.Timestamp(SPLITS["val"][0]) - pd.Timedelta(hours=WINDOW + 1)].to_parquet(HOME / f"{sym}_window.parquet")
    (HOME / f"{sym}_scale.json").write_text(json.dumps({"center": p["center"], "scale": p["scale"], "median": med.to_dict()}), encoding="utf-8")
    return f"{len(t)} labels from {t[0]}, {int(out['on_floor'].sum())} on the floor, center {p['center']:.3f}, scale {p['scale']:.3f}"


def prepare() -> dict:
    with ProcessPoolExecutor(5) as ex:
        return dict(zip((BTC, *COINS), ex.map(prepare_one, (BTC, *COINS))))


def load(sym: str) -> tuple[pd.DataFrame, dict]:
    d, s = pd.read_parquet(HOME / f"{sym}_inputs.parquet"), json.loads((HOME / f"{sym}_scale.json").read_text(encoding="utf-8"))
    ref = json.loads((HOME / f"{BTC}_scale.json").read_text(encoding="utf-8"))["median"]
    for c, m in s["median"].items():
        d[c] = (d[c] - m + ref[c]).astype(np.float32)
    return d, s


# ---- forecasts --------------------------------------------------------------------------------------

def frozen_network(models, sym: str, t: pd.DatetimeIndex, s: dict, n_macro: int) -> np.ndarray:
    import torch                                                        # noqa: PLC0415
    v = pd.read_parquet(HOME / f"{sym}_window.parquet")
    dev = next(models[0].parameters()).device
    m, i = torch.from_numpy(v.values.astype(np.float32)).to(dev), torch.from_numpy(v.index.get_indexer(t)).to(dev)
    if int(i.min()) < WINDOW:
        raise SystemExit(f"{sym}: a label has no full window")
    back, out = torch.arange(-WINDOW, 0, device=dev), []
    with torch.inference_mode():
        for a in range(0, len(i), 512):
            x = m[i[a:a + 512, None] + back]
            z = torch.zeros((len(x), n_macro), device=dev)              # this arm never saw macro
            out.append(torch.stack([k(x, z)[0][:, 2] for k in models]).double().mean(dim=0).cpu())
    return torch.cat(out).numpy() * s["scale"] + s["center"]


def network_members():
    import torch                                                        # noqa: PLC0415
    from quantsys.model.ensemble import EnsembleModel                   # noqa: PLC0415
    ens = EnsembleModel.load(str(C1.FROZEN / "network"), torch.device("cuda" if torch.cuda.is_available() else "cpu"))
    if len(ens._models) != C1.CM.SEEDS:
        raise SystemExit(f"{len(ens._models)} members loaded")
    return ens._models


def eval_index(t: pd.DatetimeIndex) -> pd.DatetimeIndex:
    return t[(t >= SPLITS["val"][0]) & (t < SPLITS["test"][1])]


# Same recipe as G2 of TAB1 on any set of rows: trees counted on the last 12 months of training with
# an embargo (stop after PATIENCE trees without improvement), refit on everything, 5 seeds.
# Returns log(RV / HAR), one row per seed.
def trees(X, r, t, outs: dict) -> tuple[dict, int]:
    from sklearn.ensemble import HistGradientBoostingRegressor          # noqa: PLC0415
    cut = t.max() - pd.DateOffset(months=TB.HOLD_M)
    a, b = np.asarray(t < cut - pd.Timedelta(hours=TB.EMBARGO_H)), np.asarray(t >= cut)
    kw = {**TB.KW, "loss": "gamma"}
    stop = {"early_stopping": True, "scoring": "loss", "n_iter_no_change": PATIENCE, "tol": 0.0}
    m = HistGradientBoostingRegressor(**{**kw, **stop}, max_iter=TB.MAX_ITER, random_state=0).fit(X[a], r[a], X_val=X[b], y_val=r[b])
    n = max(1, int(np.argmax(m.validation_score_)))                     # entry 0 is the model without trees
    ms = [HistGradientBoostingRegressor(**kw, max_iter=n, random_state=s).fit(X, r) for s in range(TB.SEEDS)]
    return {k: np.stack([np.log(m.predict(x)) for m in ms]) for k, x in outs.items()}, n


# Variance of the whole market: mean over the coins of the aligned levels at the same (lagged) bar.
def market(data: dict) -> pd.DataFrame:
    cols = [f"lrv_{k}" for k in MARKET_H]
    t = pd.DatetimeIndex(sorted(set().union(*(d.index for d in data.values()))))
    parts = [d[cols].reindex(t) for d in data.values()]
    m = sum(x.fillna(0.0) for x in parts) / sum(x.notna().astype(float) for x in parts)
    return pd.concat([m.add_prefix("mkt_"), data[BTC][cols].reindex(t).add_prefix("btc_")], axis=1).astype(np.float32)


def input_cols(d: pd.DataFrame) -> list:
    return [c for c in d.columns if c not in ("y", "wls", "wls_lag", "on_floor")]


# Training rows end REALIZED_H before the last training label, so no target reaches the output period.
def train_index(t: pd.DatetimeIndex) -> pd.DatetimeIndex:
    return t[t <= TRAIN_END - pd.Timedelta(hours=C1.REALIZED_H)]


# One tree model: a coin's own, or the pooled one with or without the market columns.
def fit_task(task: str) -> tuple[dict, int, int]:
    data = {s: load(s)[0] for s in ((BTC, *COINS) if task.startswith("pool") else (task,))}
    mk = market(data) if task == "pool_mkt" else None
    X, r, t, outs = [], [], [], {}
    for s, d in data.items():
        full = lambda u: np.column_stack([d.loc[u, input_cols(d)].values, *([mk.loc[u].values] if mk is not None else [])])  # noqa: B023,E731
        u = train_index(d.index[~d["on_floor"].values])                  # amendment 1: same rows for every model
        X.append(full(u)), r.append(np.exp(d.loc[u, "y"] - d.loc[u, "wls_lag"]).values), t.append(u.values)
        outs[s] = full(eval_index(d.index))
    X, r, t = np.concatenate(X), np.concatenate(r), pd.DatetimeIndex(np.concatenate(t))
    a = time.monotonic()
    p, n = trees(X, r, t, outs)
    print(f"{task}: {len(r)} rows, {n} trees, {time.monotonic() - a:.0f} s", file=sys.stderr, flush=True)
    return p, n, len(r)


def fit() -> dict:
    import joblib                                                       # noqa: PLC0415
    C1.assert_frozen()
    if json.loads(report("check").read_text(encoding="utf-8"))["verdict"] != "REPRODUCED":
        raise SystemExit("the BTC control did not pass")
    lay = json.loads((C1.FROZEN / "layout.json").read_text(encoding="utf-8"))
    names, done = (BTC, *COINS), {}
    for tasks, procs in ((names, 4), (("pool", "pool_mkt"), 2)):
        os.environ["OMP_NUM_THREADS"] = str(max(1, (os.cpu_count() or 4) // procs))   # read by the children at start
        with ProcessPoolExecutor(procs) as ex:
            done |= dict(zip(tasks, ex.map(fit_task, tasks)))
    g2, nets, frames = joblib.load(C1.FROZEN / "g2_trees.joblib"), network_members(), {}
    ref = json.loads((HOME / f"{BTC}_scale.json").read_text(encoding="utf-8"))["median"]
    for s in names:
        d, sc = load(s)
        t = eval_index(d.index)
        f, base = d.loc[t, ["y", "wls", "wls_lag"]].copy(), d.loc[t, "wls_lag"].values
        f["naive"] = d.loc[t, "lrv_24"] - ref["lrv_24"] + sc["median"]["lrv_24"] + np.log(F3.H)
        f["zero_g2"] = np.log(np.mean([m.predict(d.loc[t, input_cols(d)].values) for m in g2], axis=0)) + base
        f["zero_nn"] = frozen_network(nets, s, t, sc, lay["n_macro"])
        f["zero"] = (f["zero_g2"] + f["zero_nn"]) / 2
        for k, p in (("own", done[s][0][s]), ("pool", done["pool"][0][s]), ("pool_mkt", done["pool_mkt"][0][s])):
            f = f.join(pd.DataFrame(p.T + base[:, None], index=f.index, columns=[f"{k}_{i}" for i in range(len(p))]))
        frames[s] = f
    pd.concat(frames, names=["coin", "t"]).to_parquet(HOME / "forecasts.parquet")
    return {"verdict": "FITTED", "sha256": C1.sha(HOME / "forecasts.parquet"), "trees": {k: v[1] for k, v in done.items()}, "rows": {k: v[2] for k, v in done.items()}}


# BTC through this code against the reference frozen by CONF1, built from the training dataset itself.
# Outcomes used: BTC test labels already read by TAB1.
def check() -> dict:
    import joblib                                                       # noqa: PLC0415
    ref, (d, s) = pd.read_parquet(C1.FROZEN / "reference.parquet"), load(BTC)
    lay = json.loads((C1.FROZEN / "layout.json").read_text(encoding="utf-8"))
    t = ref.index.intersection(d.index)
    xc = input_cols(d)
    f = pd.DataFrame({"wls": d.loc[t, "wls"], "nn": frozen_network(network_members(), BTC, t, s, lay["n_macro"]),
                      "g2": np.log(np.mean([m.predict(d.loc[t, xc].values) for m in joblib.load(C1.FROZEN / "g2_trees.joblib")], axis=0)) + d.loc[t, "wls_lag"]})
    f["g3"] = (f["g2"] + f["nn"]) / 2
    y = ref.loc[t, "y"]
    q = {k: [float(F3.qlike(np.exp(y), np.exp(z[k]))) for z in (f, ref.loc[t])] for k in f}
    ok = len(t) >= 0.99 * len(ref) and all(abs(a / b - 1) <= C1.SAME for a, b in q.values())
    return {"verdict": "REPRODUCED" if ok else "NOT_REPRODUCED", "n": len(t), "of": len(ref), "qlike_here_and_reference": q,
            "max_abs_log_gap": {k: float((f[k] - ref.loc[t, k]).abs().max()) for k in f}}


# ---- judge ------------------------------------------------------------------------------------------

def member_cols(f: pd.DataFrame, k: str) -> list:
    return [c for c in f.columns if c.startswith(f"{k}_") and c[len(k) + 1:].isdigit()]


def point(f: pd.DataFrame, k: str) -> np.ndarray:
    m = member_cols(f, k)
    return f[m].mean(axis=1).values if m else f[k].values


# Hour-by-hour QLIKE of forecast k averaged over the coins present; `drop` leaves one seed out.
def panel_loss(fr: dict, k: str, t, drop: int | None = None) -> np.ndarray:
    out = []
    for f in fr.values():
        f = f.reindex(t)
        m = member_cols(f, k)
        p = f[[c for i, c in enumerate(m) if i != drop]].mean(axis=1).values if m else f[k].values
        out.append(F3.qlike_series(np.exp(f["y"].values), np.exp(p)))
    return np.nanmean(out, axis=0)


def seed_var(fr: dict, k: str, t) -> float:
    n = len(member_cols(next(iter(fr.values())), k))
    if n == 0:
        return 0.0                                                      # frozen or deterministic forecast
    q = np.array([panel_loss(fr, k, t, i).mean() for i in range(n)])
    return float((n - 1) / n * ((q - q.mean()) ** 2).sum())


def compare(fr: dict, a: str, b: str, t, lag: int = F3.H) -> dict:
    from scipy import stats                                             # noqa: PLC0415
    la, lb = panel_loss(fr, a, t), panel_loss(fr, b, t)
    dm = F3.diebold_mariano(la, lb, h=F3.H, lag=lag)
    se = float(np.hypot(dm["mean_diff"] / dm["dm_hln"], np.sqrt(seed_var(fr, a, t) + seed_var(fr, b, t))))
    z = dm["mean_diff"] / se
    return {"qlike_a": float(la.mean()), "qlike_b": float(lb.mean()), "ratio": float(la.mean() / lb.mean()), "se": se,
            "t": float(z), "p_one_sided": float(stats.t.cdf(z, df=dm["n"] - 1)), "n": int(dm["n"])}


def common(fr: dict, span: tuple) -> pd.DatetimeIndex:
    t = pd.date_range(*span, freq="h", inclusive="left")
    full = len(t)
    for f in fr.values():
        t = t.intersection(f.index)
    F3.require(len(t) >= MIN_COVERAGE * full, f"only {len(t)} common labels out of {full}")
    return t


def read(split: str, wanted) -> dict:
    if C1.sha(HOME / "forecasts.parquet") != json.loads(report("fit").read_text(encoding="utf-8"))["sha256"]:
        raise SystemExit("the forecasts are not the ones written by fit")
    x = pd.read_parquet(HOME / "forecasts.parquet")
    every = {s: x.loc[s] for s in (BTC, *COINS)}
    fr = {s: every[s] for s in COINS}
    t = common(fr, SPLITS[split])
    F3.require(all(np.isfinite(f.loc[t].values).all() for f in fr.values()), "missing forecasts")
    one = lambda s, a, b, u: compare({s: every[s]}, a, b, u)["ratio"]     # noqa: E731
    har = {s: one(s, "wls", "naive", t) for s in COINS}
    F3.require(sum(v < 1 for v in har.values()) >= 8, f"HAR-C does not beat the last day's variance: {har}")
    res = {"n": len(t), "har_vs_naive": har}
    for h in wanted:
        a, b = PAIRS[h]
        res[h] = {**compare(fr, a, b, t), "t_hac_120": compare(fr, a, b, t, 120)["t"], "by_coin": {s: one(s, a, b, t) for s in COINS}}
    tb = t.intersection(every[BTC].index)
    res["off_gate"] = {"btc": {f"{a}/{b}": compare({BTC: every[BTC]}, a, b, tb) for a, b in (("pool", "own"), ("pool_mkt", "own"))},
                       "against_wls": {k: compare(fr, k, "wls", t) for k in ("zero_nn", "zero_g2", "own", "pool", "pool_mkt")}}
    if split == "val":
        u = t0 = pd.date_range(*CRASH, freq="h", inclusive="left")
        for f in fr.values():
            u = u.intersection(f.index)
        res["off_gate"]["crash_days"] = {"n": len(u), "of": len(t0)} | {k: float(panel_loss(fr, k, u).mean()) for k in ("wls", "zero", "own", "pool", "pool_mkt")}
    if split == "test" and "A1" in wanted:                              # after the last BTC label used to choose the average
        res["off_gate"]["A1_after_btc_test"] = compare(fr, *PAIRS["A1"], t[t > BTC_READ_TO])
    return res


def judge(stage: str) -> dict:
    if json.loads(report("check").read_text(encoding="utf-8"))["verdict"] != "REPRODUCED":
        raise SystemExit("the BTC control did not pass")
    if stage == "val":
        res = read("val", PAIRS)
        adv = [h for h in PAIRS if res[h]["ratio"] <= SCREEN[h]]
        return {"verdict": "ADVANCE" if adv else "STOP", "advanced": adv, **res}
    v = json.loads(report("val").read_text(encoding="utf-8")) if report("val").exists() else {}
    if not v.get("advanced"):
        raise SystemExit("nothing advanced on val, the test is not read")
    res, sig, alive = read("test", v["advanced"]), {}, True
    for i, h in enumerate(sorted(v["advanced"], key=lambda h: res[h]["p_one_sided"])):
        alive = alive and res[h]["p_one_sided"] <= ALPHA / (M_FAMILY - i)
        sig[h] = bool(alive)
    out = {h: "PASS" if sig.get(h) and res[h]["ratio"] <= MATERIAL[h] else "NOT_SHOWN" for h in PAIRS}
    return {"verdict": out, "holm": sig, **res}


STAGES = {"download": download, "prepare": prepare, "check": check, "fit": fit, "val": lambda: judge("val"), "test": lambda: judge("test")}


def main() -> int:
    ap = argparse.ArgumentParser(description="PAN1: 30h variance on ten other coins")
    ap.add_argument("stage", choices=list(STAGES))
    stage = ap.parse_args().stage
    if stage in ("fit", "val", "test") and report(stage).exists():
        raise SystemExit(f"{report(stage)} already exists: the stage is run once")
    try:
        res = STAGES[stage]()
    except F3.NoConclusion as e:
        res = {"verdict": "NO_CONCLUSION", "failed_control": str(e)}
    if stage not in ("download", "prepare"):
        report(stage).write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    for _st in (sys.stdout, sys.stderr):
        _st.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
