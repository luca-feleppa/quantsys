# CM1 (pre-reg 2026-12-22): the canonical recipe retrained on causal macro inputs, 20 seeds per arm.
#   build      sandbox datasets: "pit" = macro values from the day after publication and macro scaler
#              fitted on training days only; "none" = macro block set to zero; "fresh" = "none" with
#              the input window ending on the label bar (WIN1). Everything else is unchanged.
#              Amended before any reading: the first version lagged market closes only.
#   band       ratio to the daily WLS HAR-C on val and test, over four disjoint 5-seed ensembles.
#              Published whatever it says; the superiority claim falls if a mean ratio exceeds 0.95.
#   macro-val  does the macro block earn its place? causal / none <= 0.97 to go on
#   macro-test ratio < 1 with one-sided p <= 0.05, seed variance included
# Train: QUANTSYS_GPU_DATA=1 QUANTSYS_DATASET_NPZ=data/sandbox_cm1/<arm>/lstm_dataset.npz
#        QUANTSYS_MODELS_ROOT=data/sandbox_cm1/<arm>/models QUANTSYS_ARCH=itransformer
#        python scripts/02_train.py --n-ensemble 20
import argparse
import importlib.util
import json
import pickle
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def _load(name):
    s = importlib.util.spec_from_file_location(name, Path(__file__).with_name(f"{name}.py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


F3, LAG = _load("fam3_judge"), _load("macro_lag_audit")
SANDBOX, ARMS = Path("data/sandbox_cm1"), ("pit", "none")
SEEDS, GROUP, CLAIM, SCREEN, ALPHA = 20, 5, 0.95, 0.97, 0.05
CLIP = 5.0
OUT = Path("results/vols")


# Robust scaler of the daily macro rows, fitted on the days seen by training only.
def fit_scaler(m: pd.DataFrame, last_train_day: pd.Timestamp):
    from sklearn.preprocessing import RobustScaler                      # noqa: PLC0415
    rows = m[m.index <= last_train_day].fillna(0.0).values.astype(np.float32)
    return RobustScaler().fit(np.clip(rows, -1e6, 1e6))


# Daily macro features from the raw series; `shift` moves the market closes, stored on their own day.
def macro_frame(fred: str, shift: int) -> pd.DataFrame:
    from quantsys.macro import MacroFeatureBuilder                      # noqa: PLC0415
    yf = pd.read_parquet("data/macro_yfinance.parquet")
    yf.index = yf.index + pd.Timedelta(days=shift)
    fr = pd.read_parquet(fred)
    m = MacroFeatureBuilder().build(fr, yf.reindex(fr.index).ffill())
    m.index = pd.to_datetime(m.index).tz_localize(None).normalize()
    return m


# Same rows and targets, window one bar later: row i takes the window of row i+1, across splits.
# A row whose successor is not one bar later (3 in training, plus the last one) keeps its own.
def align_windows(X: dict) -> dict:
    out, names = {}, list(X)
    for i, s in enumerate(names):
        nxt = X[names[i + 1]][:1] if i + 1 < len(names) else X[s][-1:]
        out[s] = np.concatenate([X[s][1:], nxt])
        stays = np.flatnonzero((out[s][:, :-1] != X[s][:, 1:]).any(axis=(1, 2)))
        if len(stays) > (3 if s == "train" else 0) + (i + 1 == len(names)):
            raise SystemExit(f"windows of {s} do not advance one row at a time: {len(stays)} breaks")
        out[s][stays] = X[s][stays]
    return out


def build() -> dict:
    d = np.load("data/lstm_dataset.npz", allow_pickle=True)
    cols = [str(c) for c in d["macro_feature_names"]]
    mf = pd.read_parquet("data/macro_features.parquet")
    mf.index = pd.to_datetime(mf.index).tz_localize(None).normalize()
    t = {s: pd.DatetimeIndex(d[f"t_{s}"]) for s in ("train", "val", "test")}
    with open("data/macro_normalizer.pkl", "rb") as f:
        nz = pickle.load(f)
    old = nz["scaler"] if isinstance(nz, dict) else nz.scaler
    for s in t:                                                         # the builder must reproduce the dataset at lag 0
        if not np.array_equal(LAG.macro_block(mf, cols, old, t[s], 0), d[f"X_macro_{s}"]):
            raise SystemExit("the rebuilt macro block is not the one in the dataset")
    same = macro_frame("data/macro_fred.parquet", 0)[cols]              # and the feature code the stored features
    if not np.allclose(same.values, mf.loc[same.index, cols].values, rtol=1e-9, atol=1e-9, equal_nan=True):
        raise SystemExit("the macro features are not reproduced from the raw series")
    m = macro_frame("data/sandbox_cm1/macro_fred_pit.parquet", 1)[cols]
    fresh = align_windows({s: d[f"X_{s}"] for s in t})
    scaler = fit_scaler(m, t["train"].max().normalize())
    info = {}
    for arm in (*ARMS, "fresh"):
        if (SANDBOX / arm / "lstm_dataset.npz").exists():
            continue                                                    # never replace the data of a trained arm
        out = {k: d[k] for k in d.files}
        for s in t:
            x = LAG.macro_block(m, cols, scaler, t[s], 0)
            out[f"X_macro_{s}"] = x if arm == "pit" else np.zeros_like(x)
            if arm == "fresh":
                out[f"X_{s}"] = fresh[s]
            info[f"{arm}_{s}_share_at_clip"] = float((np.abs(out[f"X_macro_{s}"]) >= CLIP).mean())
        dst = SANDBOX / arm / "models" / "itransformer"
        dst.mkdir(parents=True, exist_ok=True)
        np.savez(SANDBOX / arm / "lstm_dataset.npz", **out)
        shutil.copy2("models/canonical_1h_vols/pipeline_state.pkl", dst / "pipeline_state.pkl")
    with open(SANDBOX / "macro_scaler_train_only.pkl", "wb") as f:
        pickle.dump({"scaler": scaler, "feature_cols": cols, "last_day": str(t["train"].max().date())}, f)
    return info


# Log forecasts, one row per seed; the scaler and macro guards check the sandbox dataset.
def members(arm: str, split: str) -> np.ndarray:
    import logging                                                      # noqa: PLC0415
    import torch                                                        # noqa: PLC0415
    from quantsys.model.ensemble import EnsembleModel                   # noqa: PLC0415
    from quantsys.utils import PipelineState, assert_model_dataset_scaler  # noqa: PLC0415
    mdir, npz = SANDBOX / arm / "models" / "itransformer", SANDBOX / arm / "lstm_dataset.npz"
    if len(list(mdir.glob("best_model_*.pt"))) != SEEDS:                # training not finished: stop without writing a report
        raise SystemExit(f"arm {arm} does not have its {SEEDS} members yet")
    d = np.load(npz, allow_pickle=True)
    ps = PipelineState.load(str(mdir / "pipeline_state.pkl"))
    assert_model_dataset_scaler(ps, model_dir=mdir, arch="itransformer", npz=npz, allow_mismatch=False,
                                npz_arrays=d, allow_macro_mismatch=False, logger=logging.getLogger("cm1"))
    i = ps.scale_cols.index("target_ret")
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    ens = EnsembleModel.load(str(mdir), dev)
    X, Xm = (torch.from_numpy(d[k]).float().to(dev) for k in (f"X_{split}", f"X_macro_{split}"))
    with torch.inference_mode():
        mu = [torch.cat([m(X[a:a + 512], Xm[a:a + 512])[0][:, 2] for a in range(0, len(X), 512)]).cpu().numpy() for m in ens._models]
    f = np.stack(mu).astype(float) * float(ps.scaler.scale_[i]) + float(ps.scaler.center_[i])
    F3.require(len(f) == SEEDS and np.isfinite(f).all(), f"{SEEDS} finite members in arm {arm}")
    return f


# The four disjoint 5-seed ensembles: what one run of the published recipe can give.
def groups(f: np.ndarray) -> list:
    return [f[i:i + GROUP].mean(axis=0) for i in range(0, len(f), GROUP)]


def band() -> dict:
    har, _, t = F3.load()
    wls = F3.refit_har(har, t["val"].append(t["test"]))["wls"]
    res = {}
    for s in ("val", "test"):
        y, w = har.loc[t[s], "y"].values, wls.loc[t[s]].values
        F3.check_known(y, har.loc[t[s], "harc"].values, "harc", s)
        f = members("pit", s)
        g = [F3.compare(y, x, w) for x in groups(f)]
        r = np.array([x["ratio"] for x in g])
        res[s] = {"ratio_mean": float(r.mean()), "ratio_min": float(r.min()), "ratio_max": float(r.max()),
                  "p_max": max(x["p_one_sided"] for x in g), "groups": g, "all_20": F3.compare(y, f.mean(axis=0), w),
                  "member_qlike": [float(F3.qlike(np.exp(y), np.exp(v))) for v in f], "seed_se_20": F3.seed_var(y, f) ** .5}
    ok = all(res[s]["ratio_mean"] <= CLAIM for s in res)
    return {"verdict": "CLAIM_HOLDS" if ok else "CLAIM_WITHDRAWN", "band": res}


def macro(split: str) -> dict:
    har, _, t = F3.load()
    y = har.loc[t[split], "y"].values
    f = {a: members(a, split) for a in ARMS}
    main_ = F3.compare(y, f["pit"].mean(axis=0), f["none"].mean(axis=0), extra_var=sum(F3.seed_var(y, v) for v in f.values()))
    if split == "val":
        v = "ADVANCE" if main_["ratio"] <= SCREEN else "NOT_SHOWN"
    else:
        v = "PASS" if main_["ratio"] < 1 and main_["p_one_sided"] <= ALPHA else "NOT_SHOWN"
    pairs = [F3.compare(y, a, b)["ratio"] for a, b in zip(groups(f["pit"]), groups(f["none"]))]
    return {"verdict": v, "main": main_, "group_ratios": pairs, "seed_se": {a: F3.seed_var(y, v_) ** .5 for a, v_ in f.items()}}


STAGES = {"build": build, "band": band, "macro-val": lambda: macro("val"), "macro-test": lambda: macro("test")}


def report(stage: str) -> Path:
    return OUT / f"cm1_{stage}.json"


def main() -> int:
    ap = argparse.ArgumentParser(description="CM1: canonical recipe on point-in-time macro, 20 seeds per arm")
    ap.add_argument("stage", choices=list(STAGES))
    stage = ap.parse_args().stage
    if report(stage).exists():
        raise SystemExit(f"{report(stage)} already exists: the stage is read once")
    if stage == "macro-test":
        v = report("macro-val")
        if not v.exists() or json.loads(v.read_text(encoding="utf-8"))["verdict"] != "ADVANCE":
            raise SystemExit("macro did not advance on val, the test is not read")
    try:
        res = STAGES[stage]()
    except F3.NoConclusion as e:
        res = {"verdict": "NO_CONCLUSION", "failed_control": str(e)}
    report(stage).write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    for _st in (sys.stdout, sys.stderr):
        _st.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
