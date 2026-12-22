# RT1 JUDGE - does a recent retrain beat the frozen model? (pre-reg 2026-12-22)
# Paired comparison on the npz test split (2025-10-21 -> 2026-06-16): same windows,
# same scaler, same recipe and seeds, only the training end moves (2025-01 -> 2025-07).
# Primary: QLIKE ratio retrained/frozen <= 0.95 and one-sided DM p <= 0.05 (HAC 30).
# Raw forecasts exp(mu*IQR+center) for both arms, no recalibration.
# Reading, off gate: expanding combination with 30h implied vol, retrained vs IV only.
# Read once: refuses to overwrite its report.
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
_s = importlib.util.spec_from_file_location("enc2", Path(__file__).with_name("enc2_strat1_judge.py"))
J = importlib.util.module_from_spec(_s)
_s.loader.exec_module(J)

SANDBOX = Path("data/sandbox_rt1")
MATERIALITY, ALPHA = 0.95, 0.05
OUT = Path("results/vols/retrain_rt1.json")


def forecast(model_dir: Path, d) -> pd.Series:
    import torch                                                       # noqa: PLC0415
    from quantsys.model.ensemble import EnsembleModel                  # noqa: PLC0415
    from quantsys.utils import PipelineState                           # noqa: PLC0415
    ps = PipelineState.load(str(model_dir / "pipeline_state.pkl"))
    i = ps.scale_cols.index("target_ret")
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    m = EnsembleModel.load(str(model_dir), dev)
    X, Xm = d["X_test"], d["X_macro_test"]
    with torch.no_grad():
        mu = [m(torch.from_numpy(X[a:a + 256]).float().to(dev), torch.from_numpy(Xm[a:a + 256]).float().to(dev))[0]
              .cpu().numpy().ravel() for a in range(0, len(X), 256)]
    return pd.Series(np.concatenate(mu) * float(ps.scaler.scale_[i]) + float(ps.scaler.center_[i]),
                     index=pd.to_datetime(d["t_test"]).tz_localize("UTC"))


# One-sided DM (a loses less than b) on level forecasts given in log.
def compare(y, a, b) -> dict:
    from scipy import stats                                            # noqa: PLC0415
    rv, fa, fb = np.exp(y), np.exp(a), np.exp(b)
    qa, qb = J.qlike(rv, fa), J.qlike(rv, fb)
    dm = J.diebold_mariano(J.qlike_series(rv, fa), J.qlike_series(rv, fb), h=J.H, lag=J.H)
    return {"qlike_a": qa, "qlike_b": qb, "ratio": qa / qb, "dm": dm,
            "p_one_sided": float(stats.t.cdf(dm["dm_hln"], df=dm["n"] - 1))}


def main() -> int:
    if OUT.exists():
        raise SystemExit(f"{OUT} already exists: the gate is read once")
    d = np.load(SANDBOX / "lstm_dataset.npz", allow_pickle=True)
    df = J.frame()
    df["new"] = forecast(SANDBOX / "models" / "itransformer", d).reindex(df.index)
    df["old"] = forecast(Path("models/canonical_1h_vols"), d).reindex(df.index)
    t = J.cut(df, J.TEST)
    e = t[np.isfinite(t[["y", "new", "old", "iv"]]).all(axis=1)]
    y = e["y"].values
    main_ = compare(y, e["new"].values, e["old"].values)
    ok = len(e) / len(t) >= J.MIN_COVERAGE
    verdict = ("PASS" if main_["ratio"] <= MATERIALITY and main_["p_one_sided"] <= ALPHA else "FAIL") if ok else "NO_CONCLUSION"
    post = df[df.index >= J.utc(J.TEST[0])]                    # out of sample for both arms
    f = {k: J.expanding(post, c) for k, c in {"iv_new": ["iv", "new"], "iv_old": ["iv", "old"], "iv": ["iv"]}.items()}
    ix = J.cut(f["iv"], J.TEST).index.intersection(e.index)
    lev = {k: (v["yhat"] + v["s2"] / 2).reindex(ix).values for k, v in f.items()}
    yy = e["y"].reindex(ix).values
    res = {"verdict": verdict, "n": len(e), "coverage": len(e) / len(t), "main": main_,
           "corr": {k: float(np.corrcoef(y, e[k])[0, 1]) for k in ("new", "old", "iv")},
           "bias_log": {k: float(np.mean(y - e[k])) for k in ("new", "old")},
           "readings": {"n": len(ix), "iv_new_vs_iv": compare(yy, lev["iv_new"], lev["iv"]),
                        "iv_old_vs_iv": compare(yy, lev["iv_old"], lev["iv"])}}
    OUT.write_text(json.dumps(res, indent=2, default=str), encoding="utf-8")
    print(json.dumps(res, indent=1, default=str))
    return 0


if __name__ == "__main__":
    for _st in (sys.stdout, sys.stderr):
        _st.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
