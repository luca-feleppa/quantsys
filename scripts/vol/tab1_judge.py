# TAB1 (pre-reg 2026-12-22): can a tree model that trains in seconds on a CPU match or beat the network
# on the 30h log-RV target? Same dataset, same split, no macro inputs.
#   G1  boosting on log RV (squared error)
#   G2  boosting on RV / daily WLS HAR-C with gamma deviance, which is QLIKE up to a constant
#   G3  log average of G2 and the network
# The network is the 20-seed point-in-time ensemble of CM1. Holm m = 3 against it. Amended before any
# reading: the network's window ends one bar before the label, so the trees are held to the same bar.
#   python scripts/vol/tab1_judge.py fit    -> data/tab1/forecasts.parquet (no outcome is printed)
#   python scripts/vol/tab1_judge.py val | test
import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
_s = importlib.util.spec_from_file_location("cm1_judge", Path(__file__).with_name("cm1_judge.py"))
CM = importlib.util.module_from_spec(_s)
_s.loader.exec_module(CM)
F3 = CM.F3

LEVELS = {"open", "high", "low", "close", "volume", "quote_vol", "trades", "taker_buy_vol", "taker_buy_quote_vol",
          "vwap", "vwap_20", "vwap_60", "cvd_raw"}          # not stationary: a tree would memorize the date
RV_H, MEANS = (1, 3, 6, 12, 24, 48, 120, 240, 720), (24, 120)
HOLD_M, EMBARGO_H, SEEDS = 12, 150, 5
KW = dict(learning_rate=0.03, max_leaf_nodes=15, min_samples_leaf=500, l2_regularization=10.0, max_features=0.3, early_stopping=False)
MAX_ITER, FIRST = 600, "2021-01-01"
RULES, M_FAMILY, SCREEN, MATERIAL, ALPHA, EQUIV = ("G1", "G2", "G3"), 3, 0.97, 0.95, 0.05, 1.02
DATA, OUT = Path("data/tab1/forecasts.parquet"), Path("results/vols")


# Log mean squared return over the last k bars, ending on the label bar.
def rv_features(close: pd.Series) -> pd.DataFrame:
    r2 = np.log(close / close.shift(1)) ** 2
    return pd.DataFrame({f"lrv_{k}": np.log(r2.rolling(k).mean() + 1e-12) for k in RV_H})


# Last bar of the window plus means over the last 24 and 120 bars, stationary columns only.
def window_features(X: np.ndarray, names: list, n_dyn: int) -> tuple[np.ndarray, list]:
    keep = [i for i, n in enumerate(names) if n not in LEVELS]
    dyn = [i for i in keep if i < n_dyn]
    parts, cols = [X[:, -1, keep]], [names[i] for i in keep]
    for k in MEANS:
        parts.append(X[:, -k:, dyn].mean(axis=1))
        cols += [f"{names[i]}_m{k}" for i in dyn]
    return np.concatenate(parts, axis=1).astype(np.float32), cols


# Number of trees chosen on the last 12 months of training, then refit on all of it, 5 seeds.
def fit_predict(X, y, t, out, loss: str) -> tuple[np.ndarray, int]:
    from sklearn.ensemble import HistGradientBoostingRegressor          # noqa: PLC0415
    cut = t[-1] - pd.DateOffset(months=HOLD_M)
    a, b = np.asarray(t < cut - pd.Timedelta(hours=EMBARGO_H)), np.asarray(t >= cut)
    new = lambda it, s: HistGradientBoostingRegressor(loss=loss, max_iter=it, random_state=s, **KW)  # noqa: E731
    score = (lambda p: ((p - y[b]) ** 2).mean()) if loss == "squared_error" else (lambda p: (y[b] / p + np.log(p)).mean())
    it = int(np.argmin([score(p) for p in new(MAX_ITER, 0).fit(X[a], y[a]).staged_predict(X[b])])) + 1
    return np.mean([new(it, s).fit(X, y).predict(out) for s in range(SEEDS)], axis=0), it


def fit() -> dict:
    har, d, t = F3.load()
    names, n_dyn = [str(x) for x in d["feature_names"]], int(d["n_dynamic_features"][0])
    raw = pd.read_parquet("data/raw_candles.parquet").sort_values("open_time")
    rv = rv_features(pd.Series(raw["close"].astype(float).values, index=pd.to_datetime(raw["open_time"], utc=True).dt.tz_localize(None)))
    extra = rv.join(har[F3.HAR_C_COLS])
    extra = extra.shift(1)
    lag = har.assign(**{c: har[c].shift(1) for c in F3.HAR_C_COLS}).dropna(subset=F3.HAR_C_COLS)
    X = {s: np.column_stack([window_features(d[f"X_{s}"], names, n_dyn)[0], extra.reindex(t[s]).values]) for s in t}
    k = np.asarray(t["train"] >= FIRST)
    tr, eval_t = t["train"][k], t["val"].append(t["test"])
    y, out = har.loc[tr, "y"].values, np.concatenate([X["val"], X["test"]])
    wls, claim = F3.refit_har(lag, tr.append(eval_t))["wls"], F3.refit_har(har, eval_t)["wls"]
    g1, n1 = fit_predict(X["train"][k], y, tr, out, "squared_error")
    g2, n2 = fit_predict(X["train"][k], np.exp(y - wls.loc[tr].values), tr, out, "gamma")
    DATA.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"G1": g1, "G2": np.log(g2) + wls.loc[eval_t].values, "wls": claim.loc[eval_t].values,
                  "wls_lag": wls.loc[eval_t].values}, index=eval_t).to_parquet(DATA)
    return {"features": X["train"].shape[1], "train_rows": int(k.sum()), "trees": {"G1": n1, "G2": n2}}


def read(split: str, wanted) -> dict:
    har, _, t = F3.load()
    y, f = har.loc[t[split], "y"].values, pd.read_parquet(DATA).loc[t[split]]
    nn20 = CM.members("pit", split)
    nn, sv = nn20.mean(axis=0), F3.seed_var(y, nn20)
    F3.require(np.isfinite(f.values).all(), "missing forecasts")
    f["G3"] = (f["G2"].values + nn) / 2
    res = {"nn_vs_wls": F3.compare(y, nn, f["wls"].values), "G2_vs_its_har": F3.compare(y, f["G2"].values, f["wls_lag"].values)}
    for r in wanted:
        res[r] = {**F3.compare(y, f[r].values, nn, extra_var=sv), "vs_wls": F3.compare(y, f[r].values, f["wls"].values)}
    return res


def report(stage: str) -> Path:
    return OUT / f"tab1_{stage}.json"


def judge(stage: str) -> dict:
    if stage == "val":
        res = read("val", RULES)
        F3.require(res["G2_vs_its_har"]["ratio"] < 1.05, "G2 does not even follow the HAR it corrects")
        adv = [r for r in RULES if res[r]["ratio"] <= SCREEN]
        same = [r for r in ("G1", "G2") if res[r]["ratio"] <= EQUIV]
        return {"verdict": "ADVANCE" if adv or same else "STOP", "advanced": adv, "as_good_as_network": same, **res}
    v = json.loads(report("val").read_text(encoding="utf-8"))
    wanted = [r for r in RULES if r in v.get("advanced", []) + v.get("as_good_as_network", [])]
    if not wanted:
        raise SystemExit("no rule advanced on val, the test is not read")
    res = read("test", wanted)
    p = {r: res[r]["p_one_sided"] if r in v["advanced"] else 1.0 for r in wanted}
    sig, alive = {}, True
    for i, r in enumerate(sorted(p, key=p.get)):
        alive = alive and p[r] <= ALPHA / (M_FAMILY - i)
        sig[r] = bool(alive)
    better = [r for r in wanted if sig[r] and res[r]["ratio"] <= MATERIAL]
    same = [r for r in v["as_good_as_network"] if res[r]["ratio"] <= EQUIV]
    return {"verdict": "PASS" if better else "FAIL", "better": better, "as_good_as_network": same, "holm": sig, **res}


def main() -> int:
    ap = argparse.ArgumentParser(description="TAB1: tree models against the network on 30h log-RV")
    ap.add_argument("stage", choices=["fit", "val", "test"])
    stage = ap.parse_args().stage
    band = CM.report("band")
    if stage != "fit" and (not band.exists() or json.loads(band.read_text(encoding="utf-8"))["verdict"] == "NO_CONCLUSION"):
        raise SystemExit("TAB1 is read only after CM1 has a band")
    if report(stage).exists():
        raise SystemExit(f"{report(stage)} already exists: the stage is read once")
    try:
        res = fit() if stage == "fit" else judge(stage)
    except F3.NoConclusion as e:
        res = {"verdict": "NO_CONCLUSION", "failed_control": str(e)}
    report(stage).write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    for _st in (sys.stdout, sys.stderr):
        _st.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
