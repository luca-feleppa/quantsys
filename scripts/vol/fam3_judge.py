# FAM3 JUDGE (pre-reg 2026-12-22): three ideas, one family, Holm m = 3.
#   p1        HAR-C in levels, WLS, refitted daily on 3 years, vs the published HAR-C.
#             Adopted as the claim's baseline if the QLIKE ratio on val+test is <= 0.97.
#   p2-val    0.5/0.5 log average of TTM and canonical_1h_vols vs the model alone (<= 0.97)
#   p2-test   ratio <= 0.95 and better than the average of the model and HAR-C
#   p3-val    QLIKE as the median loss vs the retrained pinball baseline (<= 0.97)
#   p3-test   ratio <= 0.95; the standard error adds the seed variance of both arms
#   final     Holm over the three p-values; an arm stopped on val enters with p = 1
# Labels, targets and baselines are those of dev_vols_qlike.py. Every stage is read once,
# and a test stage runs only if its val stage advanced.
import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
_s = importlib.util.spec_from_file_location("enc1", Path(__file__).with_name("encompassing_judge.py"))
ENC1 = importlib.util.module_from_spec(_s)
_s.loader.exec_module(ENC1)
from quantsys.model.vol_metrics import (HAR_C_COLS, build_har_cj_frame, diebold_mariano,  # noqa: E402
                                        qlike, qlike_series)

H, WINDOW_D, EMBARGO_H = 30, 1095, 31      # bar b is realized at b+31h: 30 target bars after its close
SCREEN, MATERIAL, ALPHA, M_FAMILY = 0.97, 0.95, 0.05, 3
MIN_COVERAGE, CONTROL_T, BASE_TOL, MIN_SHIFT = 0.95, 3.0, 0.05, 0.05
KNOWN = {"harc": {"val": 0.336979, "test": 0.345843}, "nn": {"val": 0.261426, "test": 0.236367}}
SANDBOX, ARMS = Path("data/sandbox_fam3/models"), {"base": "itransformer", "cand": "itransformer_qlike"}
OUT = Path("results/vols")


class NoConclusion(Exception):
    """A control failed: the stage says nothing about the hypothesis."""


# Regressors, target and split labels, plus the frozen HAR-C of the published judge.
def load():
    raw = pd.read_parquet("data/raw_candles.parquet").sort_values("open_time").reset_index(drop=True)
    har = build_har_cj_frame(raw, H, 24)
    d = np.load("data/lstm_dataset.npz", allow_pickle=True)
    t = {s: pd.DatetimeIndex(d[f"t_{s}"]) for s in ("train", "val", "test")}
    tr = har.loc[har.index.intersection(t["train"])]
    b, *_ = np.linalg.lstsq(np.column_stack([np.ones(len(tr)), tr[HAR_C_COLS]]), tr["y"], rcond=None)
    har["harc"] = np.column_stack([np.ones(len(har)), har[HAR_C_COLS]]) @ b
    return har, d, t


# Daily refit at 00 UTC on targets realized before the refit. Returns the log of the WLS
# level forecast and, off gate, the log-OLS forecast on the same windows.
def refit_har(har: pd.DataFrame, idx: pd.DatetimeIndex) -> pd.DataFrame:
    ones = np.ones(len(har))
    lx, y = np.column_stack([ones, har[HAR_C_COLS]]), har["y"].values
    vx, rv = np.column_stack([ones, np.exp(har[HAR_C_COLS].values)]), np.exp(y)
    ts, out = har.index, []
    for day, g in pd.Series(ts.get_indexer(idx), index=idx).groupby(idx.floor("D")):
        end = day - pd.Timedelta(hours=EMBARGO_H)
        w = slice(ts.searchsorted(end - pd.Timedelta(days=WINDOW_D), "right"), ts.searchsorted(end, "right"))
        bo, *_ = np.linalg.lstsq(lx[w], y[w], rcond=None)
        k = np.exp(-(lx[w] @ bo))                                  # sqrt of the weight 1/f^2
        bw, *_ = np.linalg.lstsq(vx[w] * k[:, None], rv[w] * k, rcond=None)
        out.append(pd.DataFrame({"wls": np.log(np.maximum(vx[g.values] @ bw, rv[w].min())), "ols": lx[g.values] @ bo}, g.index))
    return pd.concat(out)


# a vs b, log forecasts. extra_var adds seed variance to the DM variance of the mean loss gap.
def compare(y, a, b, extra_var: float = 0.0) -> dict:
    from scipy import stats                                            # noqa: PLC0415
    rv = np.exp(y)
    la, lb = qlike_series(rv, np.exp(a)), qlike_series(rv, np.exp(b))
    dm = diebold_mariano(la, lb, h=H, lag=H)
    se = float(np.hypot(dm["mean_diff"] / dm["dm_hln"], np.sqrt(extra_var)))
    t = dm["mean_diff"] / se
    return {"qlike_a": float(la.mean()), "qlike_b": float(lb.mean()), "ratio": float(la.mean() / lb.mean()),
            "se": se, "t": float(t), "p_one_sided": float(stats.t.cdf(t, df=dm["n"] - 1)), "n": dm["n"]}


def require(ok: bool, what: str):
    if not ok:
        raise NoConclusion(what)


def check_known(y, f, name, split):
    q = qlike(np.exp(y), np.exp(f))
    require(abs(q - KNOWN[name][split]) < 2e-6, f"{name} on {split}: QLIKE {q:.6f}, published {KNOWN[name][split]}")


def p1() -> dict:
    har, _, t = load()
    for s in ("val", "test"):
        e = har.loc[t[s]]
        check_known(e["y"].values, e["harc"].values, "harc", s)
    idx = t["val"].append(t["test"])
    e = har.loc[idx].join(refit_har(har, idx))
    require(np.isfinite(e[["y", "wls", "ols"]]).all(axis=1).mean() >= MIN_COVERAGE, "coverage")
    y, main_ = e["y"].values, compare(e["y"].values, e["wls"].values, e["harc"].values)
    nn = pd.read_parquet("data/iv_hist/nn_canonical_npz.parquet")["x_nn"]
    band = {}
    for s in ("val", "test"):
        v, f = e.loc[t[s]], nn.reindex(t[s].tz_localize("UTC")).values
        check_known(v["y"].values, f, "nn", s)
        band[s] = {"nn_vs_wls": compare(v["y"].values, f, v["wls"].values),
                   "wls_vs_harc": compare(v["y"].values, v["wls"].values, v["harc"].values),
                   "ols_vs_harc": compare(v["y"].values, v["ols"].values, v["harc"].values)}
    adopted = main_["ratio"] <= SCREEN
    return {"verdict": "ADOPTED" if adopted else "NOT_ADOPTED", "main": main_, "band": band,
            "claim_survives": all(b["nn_vs_wls"]["ratio"] <= MATERIAL for b in band.values()) if adopted else None,
            "readings": {"ols_vs_harc": compare(y, e["ols"].values, e["harc"].values)}}


def p2(split: str) -> dict:
    har, d, t = load()
    e = har.loc[t[split], ["y", "harc"]]
    y = e["y"].values
    # step 30 of the TTM input series is the dataset target
    x = pd.read_parquet("data/raw_candles.parquet").sort_values("open_time")
    c = pd.Series(x["close"].astype(float).values, index=pd.to_datetime(x["open_time"], utc=True).dt.tz_localize(None))
    rv = np.log((np.log(c / c.shift(1)) ** 2).rolling(H).sum() + 1e-12)
    require(np.abs(rv.reindex(t[split] + pd.Timedelta(hours=H)).values - y).max() < 1e-6, "TTM step 30 is not the target")
    nn = pd.read_parquet("data/iv_hist/nn_canonical_npz.parquet")["x_nn"].reindex(t[split].tz_localize("UTC")).values
    check_known(y, nn, "nn", split)
    ttm = pd.read_parquet("data/fam3/ttm_log_rv.parquet")["ttm"].reindex(t[split]).values
    require(np.isfinite(ttm).mean() >= MIN_COVERAGE, "coverage")
    ctrl = ENC1.ols_hac(y, np.column_stack([np.ones(len(y)), ttm]), ["const", "ttm"])["ttm"]
    if split == "val":
        require(ctrl["t_hac"] >= CONTROL_T, f"TTM alone: t {ctrl['t_hac']:.2f}")
    avg, ref = (ttm + nn) / 2, (e["harc"].values + nn) / 2
    main_, vs_ref = compare(y, avg, nn), compare(y, avg, ref)
    ok = main_["ratio"] <= SCREEN if split == "val" else main_["ratio"] <= MATERIAL and vs_ref["ratio"] < 1
    return {"verdict": ("ADVANCE" if ok else "STOP") if split == "val" else ("MATERIAL" if ok else "FAIL"),
            "main": main_, "vs_avg_with_harc": vs_ref, "control_ttm_alone": ctrl,
            "readings": {"ttm_vs_nn": compare(y, ttm, nn), "ttm_vs_harc": compare(y, ttm, e["harc"].values),
                         "avg_harc_vs_nn": compare(y, ref, nn)}}


# Log forecasts of every ensemble member, one row each.
def members(arm: str, d, split: str) -> np.ndarray:
    import logging                                                     # noqa: PLC0415
    import torch                                                       # noqa: PLC0415
    from quantsys.model.ensemble import EnsembleModel                  # noqa: PLC0415
    from quantsys.utils import PipelineState, assert_model_dataset_scaler  # noqa: PLC0415
    mdir = SANDBOX / ARMS[arm]
    ps = PipelineState.load(str(mdir / "pipeline_state.pkl"))
    assert_model_dataset_scaler(ps, model_dir=mdir, arch=ARMS[arm], npz=Path("data/lstm_dataset.npz"), allow_mismatch=False,
                                npz_arrays=d, allow_macro_mismatch=False, logger=logging.getLogger("fam3"))
    i = ps.scale_cols.index("target_ret")
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    ens = EnsembleModel.load(str(mdir), dev)
    X, Xm = torch.from_numpy(d[f"X_{split}"]).float().to(dev), torch.from_numpy(d[f"X_macro_{split}"]).float().to(dev)
    with torch.inference_mode():
        mu = [torch.cat([m(X[a:a + 512], Xm[a:a + 512])[0][:, 2] for a in range(0, len(X), 512)]).cpu().numpy()
              for m in ens._models]
    return np.stack(mu).astype(float) * float(ps.scaler.scale_[i]) + float(ps.scaler.center_[i])


# Jackknife variance over members of the QLIKE of the mean forecast.
def seed_var(y, f) -> float:
    m = len(f)
    q = np.array([qlike(np.exp(y), np.exp(np.delete(f, i, axis=0).mean(axis=0))) for i in range(m)])
    return float((m - 1) / m * ((q - q.mean()) ** 2).sum())


def p3(split: str) -> dict:
    har, d, t = load()
    y = har.loc[t[split], "y"].values
    f = {a: members(a, d, split) for a in ARMS}
    require(all(len(v) == 5 and np.isfinite(v).all() for v in f.values()), "five finite members per arm")
    ens = {a: v.mean(axis=0) for a, v in f.items()}
    q_base, shift = qlike(np.exp(y), np.exp(ens["base"])), float((ens["cand"] - ens["base"]).mean())
    if split == "val":
        require(abs(q_base / KNOWN["nn"]["val"] - 1) <= BASE_TOL, f"retrained baseline QLIKE {q_base:.5f}")
        require(abs(shift) >= MIN_SHIFT, f"level shift {shift:+.3f}: the lever did not act")
    sv = {a: seed_var(y, v) for a, v in f.items()}
    main_ = compare(y, ens["cand"], ens["base"], extra_var=sum(sv.values()))
    ok = main_["ratio"] <= (SCREEN if split == "val" else MATERIAL)
    return {"verdict": ("ADVANCE" if ok else "STOP") if split == "val" else ("MATERIAL" if ok else "FAIL"),
            "main": main_, "level_shift_log": shift, "seed_se": {a: v ** .5 for a, v in sv.items()},
            "readings": {"dm_only": compare(y, ens["cand"], ens["base"]),
                         "member_qlike": {a: [qlike(np.exp(y), np.exp(r)) for r in v] for a, v in f.items()},
                         "corr": {a: float(np.corrcoef(y, v)[0, 1]) for a, v in ens.items()}}}


def report(stage: str) -> Path:
    return OUT / f"fam3_{stage}.json"


def final() -> dict:
    p = {"p1": json.loads(report("p1").read_text(encoding="utf-8"))["main"]["p_one_sided"]}
    material = {}
    for a in ("p2", "p3"):
        r = report(f"{a}-test")
        res = json.loads(r.read_text(encoding="utf-8")) if r.exists() else None
        if res is None and json.loads(report(f"{a}-val").read_text(encoding="utf-8"))["verdict"] == "ADVANCE":
            raise SystemExit(f"{a} advanced on val: read its test stage first")
        done = res is not None and "main" in res
        p[a], material[a] = (res["main"]["p_one_sided"], res["verdict"] == "MATERIAL") if done else (1.0, False)
    sig, alive = {}, True
    for i, k in enumerate(sorted(p, key=p.get)):
        alive = alive and p[k] <= ALPHA / (M_FAMILY - i)
        sig[k] = alive
    return {"verdict": {k: "PASS" if material[k] and sig[k] else "FAIL" for k in material}, "p": p, "holm": sig}


STAGES = {"p1": p1, "p2-val": lambda: p2("val"), "p2-test": lambda: p2("test"),
          "p3-val": lambda: p3("val"), "p3-test": lambda: p3("test"), "final": final}


def main() -> int:
    ap = argparse.ArgumentParser(description="FAM3 judge: re-estimated HAR, TTM average, QLIKE loss")
    ap.add_argument("stage", choices=list(STAGES))
    stage = ap.parse_args().stage
    if report(stage).exists():
        raise SystemExit(f"{report(stage)} already exists: the stage is read once")
    if stage.endswith("-test"):
        v = report(stage.replace("-test", "-val"))
        if not v.exists() or json.loads(v.read_text(encoding="utf-8"))["verdict"] != "ADVANCE":
            raise SystemExit(f"{stage}: val did not advance, the test is not read")
    try:
        res = STAGES[stage]()
    except NoConclusion as e:
        res = {"verdict": "NO_CONCLUSION", "failed_control": str(e)}
    report(stage).write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    for _st in (sys.stdout, sys.stderr):
        _st.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
