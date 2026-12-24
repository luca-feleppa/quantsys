# WF22 (pre-reg in STATUS.md): 30h variance in walk-forward over 2022-2024, years in which the tree recipe has
# never been scored. Trees refitted every quarter, HAR-C every day, always on realized targets. One reading.
# Family A, what the claim rests on (Holm m = 3)
#   A1  trees against the daily WLS HAR-C
#   A2  the same HAR-C on 5-minute variance against the hourly one
#   A3  trees that see the 30h implied volatility against HAR-C plus the same implied volatility
# Family B, what improves the trees (Holm on all of B): extra inputs, or a fixed 50/50 log average
#   base | fit | check | read      with --coin btc (hypotheses) or eth (replication of what passed on btc)
# Inputs are not scaled nor clipped: trees do not need it, and nothing is then estimated outside a refit.
import argparse
import importlib.util
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def _load(name: str):
    s = importlib.util.spec_from_file_location(name, Path(__file__).with_name(f"{name}.py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


P = _load("pan1_judge")
C1, TB, F3 = P.C1, P.TB, P.F3

HOME, OUT = Path("data/wf22"), Path("results/vols")
SPAN = ("2022-01-01", "2025-01-01")
DEPTH_SPAN = ("2024-01-01", "2025-01-01")                               # the order book archive starts in 2023
ORIGINS = pd.date_range(SPAN[0], SPAN[1], freq="QS", inclusive="left")
CANDLES = {"btc": ("data/raw_candles.parquet", "data/funding_rate.parquet"),
           "eth": ("data/pan1/ETHUSDT_candles.parquet", "data/pan1/ETHUSDT_funding.parquet")}
# Extra inputs of each tree arm: (file, column prefix). Files hold what is known at the close of bar t.
# An input that starts in 2020 or later also tells the trees which years are early ones. The control of such an arm,
# "<arm>0", gets the same trees plus 0/1 flags of where each extra input exists.
ARMS = {"g2": (), "g2lin": (), "g2m": (("rv5", "m5_"),), "g2iv": (("iv", "iv_"),), "g2oi": (("oi", "oi_"),),
        "g2dp": (("depth", "dp_"),), "g2ev": (("events", "ev_"),),
        "g2all": (("rv5", "m5_"), ("iv", "iv_"), ("oi", "oi_"), ("events", "ev_"))}
FLAGGED = ("g2iv", "g2oi", "g2dp", "g2all")
AVERAGES = {"avg": "wls_lag", "tab": "tabicl", "chr": "chronos"}            # 0.5 trees + 0.5 other, in logs
FAMILY = {"A": {"A1": ("g2", "wls"), "A2": ("wls5", "wls"), "A3": ("g2iv", "wls_iv")},
          "B": {"B1": ("g2m", "g2"), "B2": ("g2iv", "g2iv0"), "B3": ("avg", "g2"), "B4": ("g2oi", "g2oi0"), "B5": ("g2dp", "g2dp0"),
                "B6": ("g2ev", "g2"), "B7": ("tab", "g2"), "B8": ("chr", "g2"), "B9": ("g2all", "g2all0"), "B10": ("g2lin", "g2")}}
BASELINES = ("wcal", "hlog", "hw2", "hw4", "arfima", "mshar", "tod5")               # other causal baselines, read off gate
MATERIAL = {"A1": 0.95, "A2": 0.97, "A3": 0.95} | {f"B{i}": 0.98 for i in range(1, 11)}
RIDGE = (1e-3, 1e-2, 1e-1)                                              # penalties of the linear part of g2lin
ALPHA, MIN_COVERAGE, WARMUP_D, COSINES = 0.05, 0.90, 180, 50
SHORT, COSINES_SHORT = 13_000, 24                                       # under a year and a half 50 transforms reject too often (NULL1)
EVENTS = {"may22": ("2022-05-05", "2022-05-20"), "jun22": ("2022-06-10", "2022-06-25"),
          "nov22": ("2022-11-06", "2022-11-20"), "aug24": ("2024-08-01", "2024-08-12")}


def report(stage: str, coin: str) -> Path:
    return OUT / f"wf22_{coin}_{stage}.json"


# ---- inputs -----------------------------------------------------------------------------------------

# Every label with a whole window: the features of G2, not normalized, ending one bar before the label.
def base_frame(raw: pd.DataFrame, funding: pd.DataFrame, lay: dict) -> pd.DataFrame:
    from quantsys.features import FeatureBuilder                        # noqa: PLC0415
    raw = raw[raw["open_time"] < P.RESERVED].reset_index(drop=True)
    fb = FeatureBuilder(interval_minutes=60, target_type="log_rv", **lay["builder"])
    feat = fb.build(raw, fit=False, normalize=False, funding_df=funding[funding["open_time"] < P.RESERVED], keep_unlabeled=True)
    at = pd.DatetimeIndex(pd.to_datetime(feat["open_time"], utc=True)).tz_localize(None)
    v = feat[lay["features"]].astype(np.float32).set_axis(at)
    keep = [c for c in lay["features"] if c not in TB.LEVELS]
    dyn = [c for c in lay["features"][:lay["n_dynamic"]] if c in keep]
    har = F3.build_har_cj_frame(raw, F3.H, 24)
    rv = TB.rv_features(pd.Series(raw["close"].astype(float).values, index=raw["open_time"].dt.tz_localize(None)))
    x = pd.concat([v[keep]] + [v[dyn].astype(float).rolling(k).mean().add_suffix(f"_m{k}") for k in TB.MEANS] + [rv.join(har[F3.HAR_C_COLS])], axis=1).shift(1)
    whole = pd.Series(C1.whole(at, at), index=at) & v.notna().all(axis=1).rolling(P.WINDOW).sum().shift(1).eq(P.WINDOW)
    t = har.index[(har.index >= har.index[0] + pd.Timedelta(days=WARMUP_D)) & (har.index < SPAN[1])]
    t = t[whole.reindex(t, fill_value=False).values]
    lag = C1.lagged(har)
    out = x.loc[t].astype(np.float32).assign(y=har.loc[t, "y"], wls=refit(har, t, F3.HAR_C_COLS), wls_lag=refit(lag, t, F3.HAR_C_COLS))
    out["on_floor"] = out["wls_lag"] <= P.har_floor(lag, t) + 1e-9
    return out


# The daily WLS of the claim with any regressors given in logs (F3.refit_har fixes them to HAR-C).
def refit(har: pd.DataFrame, idx: pd.DatetimeIndex, cols: list) -> pd.Series:
    har = har[["y", *cols]].dropna()
    idx = idx.intersection(har.index)
    f = har.rename(columns=dict(zip(cols, [f"r{i}" for i in range(len(cols))])))
    keep, F3.HAR_C_COLS = F3.HAR_C_COLS, [f"r{i}" for i in range(len(cols))]
    try:
        return F3.refit_har(f, idx)["wls"]
    finally:
        F3.HAR_C_COLS = keep


def candles(coin: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    f = pd.read_parquet(CANDLES[coin][1])
    f["open_time"] = pd.to_datetime(f["open_time"], utc=True)
    return C1.read_candles(CANDLES[coin][0]), f


def base(coin: str) -> dict:
    HOME.mkdir(parents=True, exist_ok=True)
    d = base_frame(*candles(coin), json.loads((C1.FROZEN / "layout.json").read_text(encoding="utf-8")))
    d.to_parquet(HOME / f"base_{coin}.parquet")
    e = d.loc[SPAN[0]:]
    return {"verdict": "BUILT", "labels": len(d), "first": str(d.index[0]), "inputs": len(input_cols(d)), "evaluated": len(e),
            "of": len(pd.date_range(*SPAN, freq="h", inclusive="left")), "on_floor_train": int(d["on_floor"].sum()), "on_floor_eval": int(e["on_floor"].sum())}


def input_cols(d: pd.DataFrame) -> list:
    return [c for c in d.columns if c not in ("y", "wls", "wls_lag", "on_floor")]


def load_base(coin: str) -> pd.DataFrame:
    return pd.read_parquet(HOME / f"base_{coin}.parquet")


# Rows whose 30-bar target is realized before the refit, and the quarter that refit forecasts.
def train_rows(d: pd.DataFrame, origin: pd.Timestamp) -> pd.DatetimeIndex:
    return d.index[(d.index <= origin - pd.Timedelta(hours=C1.REALIZED_H)) & ~d["on_floor"].values]


def eval_rows(d: pd.DataFrame, origin: pd.Timestamp) -> pd.DatetimeIndex:
    return d.index[(d.index >= origin) & (d.index < origin + pd.DateOffset(months=3))]


def ingredient(name: str, coin: str) -> pd.DataFrame:
    p = HOME / ("events.parquet" if name == "events" else f"{name}_{coin}.parquet")
    x = pd.read_parquet(p)
    if x.index.tz is not None or not x.index.is_unique or not x.index.is_monotonic_increasing or x.index.max() >= P.RESERVED.tz_localize(None):
        raise SystemExit(f"{p}: index not naive, unique, sorted and before the reserved sample")
    return x


# Extra inputs, moved by one hour like every other tree input: the row of label t sees bar t-1. The calendar of
# announcements is not moved: it is published months ahead and already refers to the 30 hours of label t.
def extra(arm: str, coin: str, t: pd.DatetimeIndex) -> pd.DataFrame:
    parts = []
    for name, prefix in ARMS[arm]:
        x = ingredient(name, coin)
        cols = list(_load("wf22_minutes").FEATURES) if name == "rv5" else ["iv_30h"] if name == "iv" else [c for c in x.columns if c.startswith(prefix)]
        parts.append((x[cols] if name == "events" else x[cols].shift(freq="h")).reindex(t).astype(np.float32))
    return pd.concat(parts, axis=1) if parts else pd.DataFrame(index=t)


# ---- forecasts --------------------------------------------------------------------------------------

# g2lin: a gamma regression of RV/HAR on the twelve variance levels, relative to the HAR forecast, then the trees on
# what it leaves. The linear part extrapolates, leaves cannot. Penalty chosen on the trees' own holdout.
def linear_part(d: pd.DataFrame, a: pd.DatetimeIndex, b: pd.DatetimeIndex) -> tuple[np.ndarray, np.ndarray]:
    from sklearn.linear_model import GammaRegressor                     # noqa: PLC0415
    cols = [f"lrv_{k}" for k in TB.RV_H] + F3.HAR_C_COLS
    z = d[cols].astype(float).sub(d["wls_lag"], axis=0)
    m, s, r = z.loc[a].mean(), z.loc[a].std(), np.exp(d.loc[a, "y"] - d.loc[a, "wls_lag"]).values
    z, cut = (z - m) / s, a.max() - pd.DateOffset(months=TB.HOLD_M)
    u, v = np.asarray(a < cut - pd.Timedelta(hours=TB.EMBARGO_H)), np.asarray(a >= cut)
    new = lambda k: GammaRegressor(alpha=k, max_iter=1000)              # noqa: E731
    score = [float(np.mean(r[v] / p + np.log(p))) for p in (new(k).fit(z.loc[a].values[u], r[u]).predict(z.loc[a].values[v]) for k in RIDGE)]
    g = new(RIDGE[int(np.argmin(score))]).fit(z.loc[a].values, r)
    return np.log(g.predict(z.loc[a].values)), np.log(g.predict(z.loc[b].values))


def tree_inputs(arm: str, coin: str, d: pd.DataFrame) -> pd.DataFrame:
    flags = arm.endswith("0")
    e = extra(arm.removesuffix("0"), coin, d.index)
    if "iv_30h" in e:                                                   # implied variance against the HAR forecast, both known at t-1
        e["iv_rel"] = (np.log(e["iv_30h"].astype(float) ** 2 * F3.H / 8760) - d["wls_lag"]).astype(np.float32)
    if flags:
        e = e.notna().astype(np.float32).add_prefix("has_")
    return pd.concat([d[input_cols(d)], e], axis=1)


def fit_task(job: tuple) -> tuple[tuple, pd.DataFrame, int]:
    coin, arm, origin = job
    d = load_base(coin)
    a, b = train_rows(d, origin), eval_rows(d, origin)
    x = tree_inputs(arm, coin, d)
    la, lb = linear_part(d, a, b) if arm == "g2lin" else (0.0, 0.0)
    p, n = P.trees(x.loc[a].values, np.exp(d.loc[a, "y"] - d.loc[a, "wls_lag"] - la).values, a, {"out": x.loc[b].values})
    return job, pd.DataFrame(p["out"].T + (d.loc[b, "wls_lag"].values + lb)[:, None], index=b, columns=[f"{arm}_{i}" for i in range(TB.SEEDS)]), n


# HAR-C with the information of the trees, times its mean error by hour of the week on the same training rows: how much
# of a gain is only the calendar, which HAR-C does not know.
def calendar_har(d: pd.DataFrame) -> pd.Series:
    cell, out = lambda t: t.dayofweek * 24 + t.hour, []                 # noqa: E731
    for o in ORIGINS:
        a, b = train_rows(d, o), eval_rows(d, o)
        m = np.exp(d.loc[a, "y"] - d.loc[a, "wls_lag"]).groupby(cell(a)).mean()
        out.append(d.loc[b, "wls_lag"] + np.log(m.reindex(cell(b)).values))
    return pd.concat(out)


# HAR-C on 5-minute variance, and HAR-C plus implied variance over the same 30 hours.
def linear(coin: str, t: pd.DatetimeIndex) -> pd.DataFrame:
    raw = candles(coin)[0]
    raw = raw[raw["open_time"] < P.RESERVED].reset_index(drop=True)
    har = F3.build_har_cj_frame(raw, F3.H, 24)
    m = _load("wf22_minutes")
    out = {"wls5": refit(m.har5_frame(raw, m.hourly(m.load_bars(f"{coin.upper()}USDT"))), t, F3.HAR_C_COLS)}
    if not (HOME / f"iv_{coin}.parquet").exists() and coin != "btc":
        return pd.DataFrame(out).reindex(t)
    iv = ingredient("iv", coin)["iv_30h"].reindex(har.index).astype(float)
    out["wls_iv"] = refit(har.assign(iv=np.log(iv ** 2 * F3.H / 8760)), t, [*F3.HAR_C_COLS, "iv"])
    out["iv_only"] = refit(har.assign(iv=np.log(iv ** 2 * F3.H / 8760)), t, ["iv"])
    return pd.DataFrame(out).reindex(t)


def arms_of(coin: str) -> list:
    have = [a for a, need in ARMS.items() if coin == "btc" or (a != "g2all" and all(n == "events" or (HOME / f"{n}_{coin}.parquet").exists() for n, _ in need))]
    return have + [f"{a}0" for a in have if a in FLAGGED]


def fit(coin: str) -> dict:
    d = load_base(coin)
    t = d.index[d.index >= SPAN[0]]
    jobs = [(coin, a, o) for a in arms_of(coin) for o in ORIGINS if a not in ("g2dp", "g2dp0") or o >= pd.Timestamp(DEPTH_SPAN[0])]
    os.environ["OMP_NUM_THREADS"] = "2"                                 # read by the children when they start
    parts, n = {}, {}
    with ProcessPoolExecutor(4) as ex:
        for (_, arm, o), p, k in ex.map(fit_task, jobs):
            parts.setdefault(arm, []).append(p)
            n.setdefault(arm, []).append(k)
    f = d.loc[t, ["y", "wls", "wls_lag"]].join([pd.concat(p) for p in parts.values()]).join(linear(coin, t))
    f["wcal"] = calendar_har(d).reindex(t)
    f["naive"] = d.loc[t, "lrv_24"] + np.log(F3.H)
    for k in ("tabicl", "chronos"):
        p = HOME / f"fc_{k}_{coin}.parquet"
        if p.exists():
            f[k] = pd.read_parquet(p)[k].reindex(t)
    p = HOME / f"fc_baselines_{coin}.parquet"
    if p.exists():
        f = f.join(pd.read_parquet(p)[[k for k in BASELINES if k != "wcal"]].reindex(t))
    for k, other in AVERAGES.items():
        if other in f:
            for i in range(TB.SEEDS):
                f[f"{k}_{i}"] = (f[f"g2_{i}"] + f[other]) / 2
    path = HOME / f"forecasts_{coin}.parquet"
    f.to_parquet(path)
    return {"verdict": "FITTED", "sha256": C1.sha(path), "inputs": {p.name: C1.sha(p) for p in sorted(HOME.glob("*.parquet")) if p != path},
            "trees": n, "coverage": {k: float(np.isfinite(f[k]).mean()) for k in f if "_" not in k or not k[-1].isdigit()}}


# Targets and HAR-C against the ones stored by the closed panel gate for the same coin. No loss involved.
def check(coin: str) -> dict:
    a, b = load_base(coin), pd.read_parquet(P.HOME / f"{coin.upper()}USDT_inputs.parquet", columns=["y", "wls", "wls_lag"])
    t = a.index[a.index >= SPAN[0]].intersection(b.index)
    gap = {k: float((a.loc[t, k] - b.loc[t, k]).abs().max()) for k in b}
    ok = len(t) >= 0.99 * (a.index >= SPAN[0]).sum() and max(gap.values()) < 1e-6
    return {"verdict": "REPRODUCED" if ok else "NOT_REPRODUCED", "n": len(t), "max_abs_log_gap": gap}


# ---- judge ------------------------------------------------------------------------------------------

def columns(f: pd.DataFrame, k: str) -> list:
    return P.member_cols(f, k) or ([k] if k in f else [])


# Mean loss gap a - b on one series, with the test calibrated for overlapping targets. Seeds: jackknife on the gap,
# the same seed out of both arms.
def compare(f: pd.DataFrame, a: str, b: str, t: pd.DatetimeIndex) -> dict:
    from quantsys.model.vol_metrics import cosine_test                  # noqa: PLC0415
    g, rv = f.loc[t], np.exp(f.loc[t, "y"].values)
    ca, cb = columns(f, a), columns(f, b)
    loss = lambda c, i=None: F3.qlike_series(rv, np.exp(g[[k for j, k in enumerate(c) if len(c) == 1 or j != i]].mean(axis=1).values))  # noqa: E731
    la, lb, m = loss(ca), loss(cb), max(len(ca), len(cb))
    seeds = np.array([(loss(ca, i) - loss(cb, i)).mean() for i in range(m)]) if m > 1 else np.zeros(1)
    r = cosine_test(la - lb, (m - 1) / m * float(((seeds - seeds.mean()) ** 2).sum()), COSINES if len(t) > SHORT else COSINES_SHORT)
    return {"qlike_a": float(la.mean()), "qlike_b": float(lb.mean()), "ratio": float(la.mean() / lb.mean()), **r}


# Hours in which both forecasts exist. A hypothesis whose data do not cover its span is not tested (p = 1).
def pair_index(f: pd.DataFrame, a: str, b: str) -> tuple[pd.DatetimeIndex, float]:
    span = pd.date_range(*(DEPTH_SPAN if a.startswith("g2dp") or b.startswith("g2dp") else SPAN), freq="h", inclusive="left")
    ca, cb = columns(f, a), columns(f, b)
    if not ca or not cb:
        return span[:0], 0.0
    t = f.index[np.isfinite(f[["y", *ca, *cb]]).all(axis=1)].intersection(span)
    return t, len(t) / len(span)


def holm(p: dict) -> dict:
    out, alive = {}, True
    for i, h in enumerate(sorted(p, key=p.get)):
        alive = alive and p[h] <= ALPHA / (len(p) - i)
        out[h] = bool(alive)
    return out


def judge(f: pd.DataFrame, families: dict = FAMILY) -> dict:
    t = f.index[np.isfinite(f[["y", "wls", "naive"]]).all(axis=1)]
    ctrl = compare(f, "wls", "naive", t)
    F3.require(ctrl["ratio"] < 1 and ctrl["p_one_sided"] < 0.05, f"HAR-C does not beat the last day's variance: {ctrl['ratio']:.3f}")
    res = {"control_har_vs_naive": ctrl}
    for fam, pairs in families.items():
        r = {}
        for h, (a, b) in pairs.items():
            t, cov = pair_index(f, a, b)
            r[h] = {"pair": f"{a}/{b}", "coverage": cov} | (compare(f, a, b, t) | {f"t_hac_{q}": P.compare({"x": f}, a, b, t, q)["t"] for q in (30, 120)} if cov >= MIN_COVERAGE else {"p_one_sided": 1.0})
        sig = holm({h: v["p_one_sided"] for h, v in r.items()})
        for h, v in r.items():
            v["outcome"] = "NOT_TESTED" if "ratio" not in v else "PASS" if sig[h] and v["ratio"] <= MATERIAL[h] else "NOT_SHOWN"
        res[fam] = r
    return res


# Descriptive only. Losses by year and in crashes use the hours common to all the forecasts shown; the depth arm, one year
# long, is left out of these tables.
def off_gate(f: pd.DataFrame) -> dict:
    names = [k for k in ("wls", "wls5", "iv_only", "wls_iv", *BASELINES, *ARMS, *AVERAGES, "tabicl", "chronos") if columns(f, k)]
    against = {}
    for b in ("wls", "wls5", "wls_iv", *(k for k in BASELINES if k in f), "g2"):
        for a in names:
            t, cov = pair_index(f, a, b) if columns(f, b) else (f.index[:0], 0.0)
            if a != b and len(t):
                r = compare(f, a, b, t)
                against[f"{a}/{b}"] = {"ratio": r["ratio"], "t": r["t"], "coverage": cov}
    names = [k for k in names if k != "g2dp"]
    t = f.index[np.isfinite(f[["y", *(c for k in names for c in columns(f, k))]]).all(axis=1)]
    loss = lambda k, u: float(P.panel_loss({"x": f}, k, u).mean()) if len(u) else None   # noqa: E731
    years = {str(y): {"n": int((t.year == y).sum())} | {k: loss(k, t[t.year == y]) for k in names} for y in (2022, 2023, 2024)}
    crash = {e: {"n": int(((t >= a) & (t < b)).sum())} | {k: loss(k, t[(t >= a) & (t < b)]) for k in names} for e, (a, b) in EVENTS.items()}
    return {"against": against, "qlike_by_year": years, "qlike_in_crashes": crash}


# Off gate: the same forecasts scored on the 5-minute measure of the same 30 hours, each at its best level.
def on_5m_label(f: pd.DataFrame, pairs: tuple) -> dict:
    y = np.log(pd.read_parquet(HOME / "rv5_target_btc.parquet")["LABEL_m5_target30"].reindex(f.index).astype(float))
    out = {}
    for a, b in pairs:
        t = pair_index(f, a, b)[0].intersection(y.index[np.isfinite(y)])
        g = {k: P.point(f.loc[t], k) for k in (a, b)}
        r = F3.compare(y[t].values, *(v + np.log(np.mean(np.exp(y[t].values - v))) for v in g.values()))
        out[f"{a}/{b}"] = {"ratio": r["ratio"], "t": r["t"], "n": r["n"]}
    return out


def read(coin: str) -> dict:
    if json.loads(report("check", coin).read_text(encoding="utf-8"))["verdict"] != "REPRODUCED":
        raise SystemExit("targets and HAR-C were not reproduced")
    path = HOME / f"forecasts_{coin}.parquet"
    if C1.sha(path) != json.loads(report("fit", coin).read_text(encoding="utf-8"))["sha256"]:
        raise SystemExit("the forecasts are not the ones written by fit")
    f, families = pd.read_parquet(path), FAMILY
    if coin != "btc":                                                   # replication: only what passed on BTC, one family
        first = json.loads(report("read", "btc").read_text(encoding="utf-8"))
        won = {h: pair for fam in FAMILY.values() for h, pair in fam.items() if any(first.get(k, {}).get(h, {}).get("outcome") == "PASS" for k in FAMILY)}
        families = {"replication": {h: p for h, p in won.items() if all(columns(f, k) for k in p)}}
        if not families["replication"]:
            raise SystemExit("nothing to replicate")
    res = judge(f, families)
    off = off_gate(f)
    if coin == "btc":
        off["on_5m_label"] = on_5m_label(f, [p for fam in FAMILY.values() for p in fam.values() if pair_index(f, *p)[1] > 0])
    return {"verdict": {h: v["outcome"] for k in families for h, v in res[k].items()}, **res, "off_gate": off}


STAGES = {"base": base, "fit": fit, "check": check, "read": read}


def main() -> int:
    ap = argparse.ArgumentParser(description="WF22: walk-forward 2022-2024 of the tree recipe and its extensions")
    ap.add_argument("stage", choices=list(STAGES))
    ap.add_argument("--coin", choices=list(CANDLES), default="btc")
    a = ap.parse_args()
    if a.stage in ("fit", "read") and report(a.stage, a.coin).exists():
        raise SystemExit(f"{report(a.stage, a.coin)} already exists: the stage is run once")
    try:
        res = STAGES[a.stage](a.coin)
    except F3.NoConclusion as e:
        res = {"verdict": "NO_CONCLUSION", "failed_control": str(e)}
    if a.stage != "base":
        report(a.stage, a.coin).write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    for _st in (sys.stdout, sys.stderr):
        _st.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
