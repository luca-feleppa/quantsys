# CONF1 (pre-reg 2026-12-23): frozen confirmation on data nobody has read, read once over 12 months of
# labels, 2026-10-22 to 2027-10-21. Three hypotheses in a fixed order, each at 5% and only if the
# previous one passed:
#   H1  the average of network and trees beats the daily WLS HAR-C
#   H2  the average beats the network alone
#   H3  the network alone beats the daily WLS HAR-C
# The network is the arm WITHOUT macro of CM1 (macro was not shown to help): candles and funding are the
# only inputs, so no third-party series can stop or bias a reading months from now.
# Weights are frozen: the error is the DM one only, no seed variance, the claim is on THESE weights.
#   freeze    copies the network, refits the G2 trees as TAB1 did, stores the reference forecasts and
#             the feature settings, writes the hash of every file
#   check     rebuilds the reference (test split of TAB1) from local candles
#   rehearse  the same on a fresh download, cut before the reserved sample (may be repeated)
#   read      refuses to run before its date; downloads into data/conf1, never into production
import argparse
import hashlib
import importlib.util
import json
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
_s = importlib.util.spec_from_file_location("tab1_judge", Path(__file__).with_name("tab1_judge.py"))
TB = importlib.util.module_from_spec(_s)
_s.loader.exec_module(TB)
CM, F3 = TB.CM, TB.F3

START, END = "2026-10-22", "2027-10-22"
ALPHA, CLAIM, MATERIAL, MIN_COVERAGE, SAME = 0.05, 0.95, 0.97, 0.90, 0.005
WINDOW, REALIZED_H, FUNDING_GAP_H = 120, 31, 12                         # a label is realized 31 h after its open
HOME, OUT = Path("data/conf1"), Path("results/vols")
FROZEN = HOME / "frozen"


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def report(stage: str) -> Path:
    return OUT / f"conf1_{stage}.json"


def read_candles(path) -> pd.DataFrame:
    raw = pd.read_parquet(path)
    raw["open_time"] = pd.to_datetime(raw["open_time"], utc=True)
    return raw.sort_values("open_time").reset_index(drop=True)


# The network's window ends one bar before the label: the trees are held to the same bar.
def lagged(har: pd.DataFrame) -> pd.DataFrame:
    return har.assign(**{c: har[c].shift(1) for c in F3.HAR_C_COLS}).dropna(subset=F3.HAR_C_COLS)


def tree_inputs(X, names, n_dyn, raw, har, t) -> np.ndarray:
    rv = TB.rv_features(pd.Series(raw["close"].astype(float).values, index=raw["open_time"].dt.tz_localize(None)))
    return np.column_stack([TB.window_features(X, names, n_dyn)[0], rv.join(har[F3.HAR_C_COLS]).shift(1).reindex(t).values])


def freeze() -> dict:
    import platform                                                     # noqa: PLC0415
    import joblib                                                       # noqa: PLC0415
    import sklearn                                                      # noqa: PLC0415
    import torch                                                        # noqa: PLC0415
    from sklearn.ensemble import HistGradientBoostingRegressor          # noqa: PLC0415
    from quantsys.utils import load_config                              # noqa: PLC0415
    src, net = CM.SANDBOX / "none" / "models" / "itransformer", FROZEN / "network"
    nn = CM.members("none", "test").mean(axis=0)                        # stops if a member is missing
    net.mkdir(parents=True, exist_ok=True)
    for f in [*src.glob("best_model*.pt"), src / "config.json", src / "pipeline_state.pkl"]:
        shutil.copy2(f, net / f.name)
    har, d, t = F3.load()
    names, n_dyn = [str(x) for x in d["feature_names"]], int(d["n_dynamic_features"][0])
    k = np.asarray(t["train"] >= TB.FIRST)
    tr = t["train"][k]
    X = tree_inputs(d["X_train"][k], names, n_dyn, read_candles("data/raw_candles.parquet"), har, tr)
    ratio = np.exp(har.loc[tr, "y"].values - F3.refit_har(lagged(har), tr)["wls"].loc[tr].values)
    n = json.loads(TB.report("fit").read_text(encoding="utf-8"))["trees"]["G2"]
    joblib.dump([HistGradientBoostingRegressor(loss="gamma", max_iter=n, random_state=s, **TB.KW).fit(X, ratio) for s in range(TB.SEEDS)],
                FROZEN / "g2_trees.joblib")
    ref = pd.read_parquet(TB.DATA).loc[t["test"]]
    pd.DataFrame({"y": har.loc[t["test"], "y"].values, "wls": ref["wls"].values, "g2": ref["G2"].values, "nn": nn,
                  "g3": (ref["G2"].values + nn) / 2}, index=t["test"]).to_parquet(FROZEN / "reference.parquet")
    c = load_config("config/default.yaml")
    f = c["features"]
    kw = {k: f[k] for k in ("vp_bins", "vp_lookback", "windows", "lag_periods")}
    kw |= {"vp_stride": f.get("vp_stride", 1), "frac_diff_d": f.get("frac_diff_d", 0.0), "forecast_horizon": F3.H,
           "use_revin": bool(c["model"].get("use_revin", False)), "use_har_cj": bool(f.get("har_cj", False))}
    (FROZEN / "layout.json").write_text(json.dumps({"features": names, "n_dynamic": n_dyn, "n_macro": d["X_macro_test"].shape[1], "builder": kw}),
                                        encoding="utf-8")
    return {"verdict": "FROZEN", "versions": {"python": platform.python_version(), "torch": torch.__version__, "sklearn": sklearn.__version__,
                                              "numpy": np.__version__, "pandas": pd.__version__},
            "files": {p.relative_to(FROZEN).as_posix(): sha(p) for p in sorted(FROZEN.rglob("*")) if p.is_file()}}


# Every frozen file must still be the one whose hash is in the committed report.
def assert_frozen(folder: Path = FROZEN, ref: dict | None = None):
    ref = ref if ref is not None else json.loads(report("freeze").read_text(encoding="utf-8"))["files"]
    bad = [n for n, h in ref.items() if not (folder / n).exists() or sha(folder / n) != h]
    if bad:
        raise SystemExit(f"frozen files changed or missing: {bad[:5]}")


# Labels whose window and 30-bar target cross no hole in the candles.
def whole(times: pd.DatetimeIndex, t: pd.DatetimeIndex) -> np.ndarray:
    i, n = times.get_indexer(t), len(times)
    ok = (i >= WINDOW) & (i + F3.H < n)
    j = np.where(ok, i, WINDOW)
    return ok & np.asarray(times[np.minimum(j + F3.H, n - 1)] - times[j - WINDOW] == pd.Timedelta(hours=WINDOW + F3.H))


# Windows of the 120 bars before each label, scaled with the state saved in training; second output:
# which labels have a complete window (a candle with zero volume leaves some features undefined).
def windows(raw: pd.DataFrame, funding: pd.DataFrame, lay: dict, t: pd.DatetimeIndex) -> tuple[np.ndarray, np.ndarray]:
    from quantsys.features import FeatureBuilder                        # noqa: PLC0415
    from quantsys.utils import PipelineState                            # noqa: PLC0415
    ps = PipelineState.load(str(FROZEN / "network" / "pipeline_state.pkl"))
    fb = FeatureBuilder(interval_minutes=ps.interval_minutes, **lay["builder"])
    fb.scaler, fb._scale_cols, fb.scalers = ps.scaler, list(ps.scale_cols), dict(ps.price_scaler_state)
    fb.clip_lo_, fb.clip_hi_ = ps.clip_lo_, ps.clip_hi_
    fb.feature_cols, fb.n_dynamic_features = list(ps.feature_cols), ps.n_dynamic_features
    feat = fb.build(raw, fit=False, normalize=True, funding_df=funding, keep_unlabeled=True)
    at = pd.DatetimeIndex(pd.to_datetime(feat["open_time"], utc=True)).tz_localize(None)
    v, i = feat[lay["features"]].values.astype(np.float32), at.get_indexer(t)
    ok = i >= WINDOW
    j = np.where(ok, i, WINDOW)
    ok &= np.asarray(at[j] - at[j - WINDOW] == pd.Timedelta(hours=WINDOW))
    X = v[j[:, None] + np.arange(-WINDOW, 0)]
    return X, ok & np.isfinite(X).all(axis=(1, 2))


def network(X: np.ndarray, n_macro: int) -> np.ndarray:
    import torch                                                        # noqa: PLC0415
    from quantsys.model.ensemble import EnsembleModel                   # noqa: PLC0415
    from quantsys.utils import PipelineState                            # noqa: PLC0415
    ps = PipelineState.load(str(FROZEN / "network" / "pipeline_state.pkl"))
    i, dev = ps.scale_cols.index("target_ret"), torch.device("cuda" if torch.cuda.is_available() else "cpu")
    ens = EnsembleModel.load(str(FROZEN / "network"), dev)
    if len(ens._models) != CM.SEEDS:
        raise SystemExit(f"{len(ens._models)} members loaded")
    x = torch.from_numpy(X).to(dev)
    xm = torch.zeros((len(x), n_macro), device=dev)                     # as in training: this arm never saw macro
    with torch.inference_mode():
        mu = np.mean([torch.cat([m(x[a:a + 512], xm[a:a + 512])[0][:, 2] for a in range(0, len(x), 512)]).cpu().numpy().astype(float)
                      for m in ens._models], axis=0)
    return mu * float(ps.scaler.scale_[i]) + float(ps.scaler.center_[i])


# Log forecasts of every model for the usable labels among t, from candles and funding only.
def forecasts(raw: pd.DataFrame, funding: pd.DataFrame, t: pd.DatetimeIndex) -> pd.DataFrame:
    import joblib                                                       # noqa: PLC0415
    lay = json.loads((FROZEN / "layout.json").read_text(encoding="utf-8"))
    har = F3.build_har_cj_frame(raw, F3.H, 24)
    t = t[whole(raw["open_time"].dt.tz_localize(None).pipe(pd.DatetimeIndex), t)].intersection(har.index)
    X, ok = windows(raw, funding, lay, t)
    X, t = X[ok], t[ok]
    lag = F3.refit_har(lagged(har), t)["wls"].loc[t].values
    Xt = tree_inputs(X, lay["features"], lay["n_dynamic"], raw, har, t)
    f = pd.DataFrame({"y": har.loc[t, "y"].values, "wls": F3.refit_har(har, t)["wls"].loc[t].values,
                      "g2": np.log(np.mean([m.predict(Xt) for m in joblib.load(FROZEN / "g2_trees.joblib")], axis=0)) + lag,
                      "nn": network(X, lay["n_macro"])}, index=t)
    f["g3"] = (f["g2"] + f["nn"]) / 2
    if not np.isfinite(f.values).all():                                 # a missing value would read as a FAIL
        raise SystemExit("some forecasts are not finite")
    return f


# Rebuild the reference forecasts, on labels already read by TAB1.
def rebuild(raw: pd.DataFrame, funding: pd.DataFrame) -> dict:
    ref = pd.read_parquet(FROZEN / "reference.parquet")
    f = forecasts(raw, funding, ref.index)
    q = {k: [float(F3.qlike(np.exp(x["y"]), np.exp(x[k]))) for x in (f, ref)] for k in ("wls", "g2", "nn", "g3")}
    ok = len(f) == len(ref) and all(abs(a / b - 1) <= SAME for a, b in q.values())
    return {"verdict": "REPRODUCED" if ok else "NOT_REPRODUCED", "n": len(f), "qlike_rebuilt_and_reference": q,
            "max_abs_log_gap": {k: float((f[k] - ref[k]).abs().max()) for k in q}}


# The old candles are only the starting point of the update; funding is downloaded whole, because the
# local copy has holes left by the old incremental update. Production files are not written.
def download() -> tuple[pd.DataFrame, pd.DataFrame]:
    from quantsys.data import fetch_funding_rate, fetch_klines_incremental  # noqa: PLC0415
    shutil.copy2("data/raw_candles.parquet", HOME / "raw_candles.parquet")
    (HOME / "funding_rate.parquet").unlink(missing_ok=True)             # our own file from the previous run
    raw = fetch_klines_incremental(str(HOME / "raw_candles.parquet"), "BTCUSDT", "1h")
    raw["open_time"] = pd.to_datetime(raw["open_time"], utc=True)
    return raw.sort_values("open_time").reset_index(drop=True), fetch_funding_rate("BTCUSDT", "2019-01-01", str(HOME))


# Funding is carried forward by the feature code: a source that stopped would go unnoticed.
def assert_funding(funding: pd.DataFrame, start, end):
    a, b = pd.Timestamp(start, tz="UTC"), pd.Timestamp(end, tz="UTC")
    x = pd.DatetimeIndex(pd.to_datetime(funding["open_time"], utc=True)).sort_values()
    x = x[(x >= a - pd.Timedelta(days=10)) & (x < b)]
    gap = pd.Series([a - pd.Timedelta(days=10), *x, b]).diff().max()
    if gap > pd.Timedelta(hours=FUNDING_GAP_H):
        raise SystemExit(f"funding has a gap of {gap}: fix the source and rerun, nothing has been read")


def rehearse() -> dict:
    assert_frozen()
    raw, funding = download()
    now, cut = pd.Timestamp.now(tz="UTC"), pd.Timestamp(START, tz="UTC")
    if now - raw["open_time"].iloc[-1] > pd.Timedelta(hours=3):
        raise SystemExit("the candle source stops before today")
    assert_funding(funding, START, now.floor("D").tz_localize(None))
    return {"date": str(now.date()), **rebuild(raw[raw["open_time"] < cut].reset_index(drop=True), funding[funding["open_time"] < cut])}


def check() -> dict:
    assert_frozen()
    raw = read_candles("data/raw_candles.parquet")
    return rebuild(raw[raw["open_time"] < pd.Timestamp(START, tz="UTC")], pd.read_parquet("data/funding_rate.parquet"))


# Off gate: same comparison after giving both forecasts the right mean level on this sample.
def level_free(y, a, b) -> float:
    fix = lambda f: f + np.log(np.mean(np.exp(y - f)))                  # noqa: E731
    return F3.compare(y, fix(a), fix(b))["ratio"]


# Off gate: t of the same loss gap with a longer HAC window.
def t_lag(y, a, b, lag: int) -> float:
    q = [F3.qlike_series(np.exp(y), np.exp(v)) for v in (a, b)]
    return float(F3.diebold_mariano(*q, h=F3.H, lag=lag)["dm_hln"])


# Off gate: p of the same gap with the test calibrated for overlapping targets. The rule stays the frozen one, but a PASS
# that this p does not confirm must be reported as such (note of 2026-12-24 in STATUS.md).
def p_calibrated(y, a, b) -> float:
    from quantsys.model.vol_metrics import cosine_test                  # noqa: PLC0415
    return cosine_test(np.subtract(*(F3.qlike_series(np.exp(y), np.exp(v)) for v in (a, b))))["p_one_sided"]


TESTS = {"H1": ("g3", "wls", CLAIM), "H2": ("g3", "nn", MATERIAL), "H3": ("nn", "wls", CLAIM)}


def judge(f: pd.DataFrame) -> dict:
    y, res, alive = f["y"].values, {"n": len(f)}, True
    for h, (a, b, top) in TESTS.items():
        r = F3.compare(y, f[a].values, f[b].values)
        ok = r["ratio"] <= top and r["p_one_sided"] <= ALPHA
        res[h] = {**r, "outcome": ("PASS" if ok else "FAIL") if alive else "NOT_TESTED", "level_free_ratio": level_free(y, f[a].values, f[b].values),
                  "t_hac_120": t_lag(y, f[a].values, f[b].values, 120), "p_calibrated": p_calibrated(y, f[a].values, f[b].values)}
        alive = alive and ok
    month = f.index.to_period("M").astype(str)
    q = lambda g, k: float(F3.qlike(np.exp(g["y"]), np.exp(g[k])))      # noqa: E731
    return {"verdict": res["H1"]["outcome"], **res,
            "off_gate": {"g2_vs_wls": F3.compare(y, f["g2"].values, f["wls"].values),
                         "bias_log": {k: float((f["y"] - f[k]).mean()) for k in ("g3", "nn", "g2", "wls")},
                         "vs_wls_by_month": {m: {k: q(g, k) / q(g, "wls") for k in ("g3", "nn")} for m, g in f.groupby(month)}}}


# Off gate: which hours were dropped, as [first, last, count]. A missing candle removes 151 labels, and
# candles go missing in crashes: the reader must see it.
def dropped(grid: pd.DatetimeIndex, used: pd.DatetimeIndex) -> list:
    m = pd.Series(grid.difference(used))
    return [[str(g.iloc[0]), str(g.iloc[-1]), len(g)] for _, g in m.groupby((m.diff() != pd.Timedelta(hours=1)).cumsum())]


def due(now: pd.Timestamp) -> bool:
    return now >= pd.Timestamp(END, tz="UTC") + pd.Timedelta(hours=REALIZED_H)


def confirm() -> dict:
    if not due(pd.Timestamp.now(tz="UTC")):
        raise SystemExit(f"the reading opens {REALIZED_H} hours after {END}: the sample is still reserved")
    assert_frozen()
    raw, funding = download()
    raw = raw[raw["open_time"] < pd.Timestamp(END, tz="UTC") + pd.Timedelta(hours=F3.H)].reset_index(drop=True)
    assert_funding(funding, START, END)
    ctrl = rebuild(raw, funding)
    if ctrl["verdict"] != "REPRODUCED":                                 # nothing reserved has been scored yet: fix and rerun
        raise SystemExit(f"today's downloads do not reproduce the reference: {ctrl}")
    grid = pd.date_range(START, END, freq="h", inclusive="left")
    f = forecasts(raw, funding, grid)
    if len(f) < MIN_COVERAGE * len(grid):
        raise SystemExit(f"only {len(f)} usable labels out of {len(grid)}")
    f.to_parquet(HOME / "forecasts.parquet")
    return {**judge(f), "coverage": len(f) / len(grid), "dropped": dropped(grid, f.index), "control": ctrl}


def main() -> int:
    ap = argparse.ArgumentParser(description="CONF1: frozen confirmation on the reserved sample")
    ap.add_argument("stage", choices=["freeze", "check", "rehearse", "read"])
    stage = ap.parse_args().stage
    if report(stage).exists() and stage != "rehearse":
        raise SystemExit(f"{report(stage)} already exists: the stage is run once")
    res = {"freeze": freeze, "check": check, "rehearse": rehearse, "read": confirm}[stage]()
    report(stage).write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k != "files"}, indent=1))
    return 0


if __name__ == "__main__":
    for _st in (sys.stdout, sys.stderr):
        _st.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
