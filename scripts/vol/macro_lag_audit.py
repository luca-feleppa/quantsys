# MACRO LAG AUDIT (2026-12-22). fetch_yfinance gave the close of day D to every bar of day D,
# up to 24 hours before it existed. This script re-evaluates the canonical model, weights
# unchanged, with those columns lagged by one day, against the daily WLS HAR-C (FAM3 P1),
# and repeats the ENC2 regressions. The lagged evaluation is the published claim.
#   python scripts/vol/macro_lag_audit.py   -> results/vols/macro_lag_audit.json
import importlib.util
import json
import pickle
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


F3, E2 = _load("fam3_judge"), _load("enc2_strat1_judge")
MODEL, FIRST_MARKET = Path("models/canonical_1h_vols"), "vix"
OUT = Path("results/vols/macro_lag_audit.json")


# X_macro as scripts/01b_download_macro.py builds it, market columns lagged by `lag` days.
def macro_block(mf: pd.DataFrame, cols: list, scaler, t: pd.DatetimeIndex, lag: int) -> np.ndarray:
    m = mf[cols].copy()
    mkt = cols[cols.index(FIRST_MARKET):]
    m[mkt] = m[mkt].shift(lag)
    day = t.normalize()
    x = m.reindex(m.index.union(day.unique())).ffill().loc[day].fillna(0.0).values.astype(np.float32)
    return np.clip(scaler.transform(x), -5, 5).astype(np.float32)


def main() -> int:
    import torch                                                       # noqa: PLC0415
    from quantsys.model.ensemble import EnsembleModel                  # noqa: PLC0415
    from quantsys.utils import PipelineState                           # noqa: PLC0415
    har, d, t = F3.load()
    wls = F3.refit_har(har, t["val"].append(t["test"]))["wls"]
    mf = pd.read_parquet("data/macro_features.parquet")
    mf.index = pd.to_datetime(mf.index).tz_localize(None).normalize()
    cols = [str(c) for c in d["macro_feature_names"]]
    with open("data/macro_normalizer.pkl", "rb") as f:
        nz = pickle.load(f)
    scaler = nz["scaler"] if isinstance(nz, dict) else nz.scaler
    ps = PipelineState.load(str(MODEL / "pipeline_state.pkl"))
    i = ps.scale_cols.index("target_ret")
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    ens = EnsembleModel.load(str(MODEL), dev)

    def forecast(X, M):
        X, M = torch.from_numpy(X).float(), torch.from_numpy(M)
        with torch.inference_mode():
            mu = [torch.cat([m(X[a:a + 512].to(dev), M[a:a + 512].to(dev))[0][:, 2].cpu() for a in range(0, len(X), 512)])
                  for m in ens._models]
        return torch.stack(mu).mean(0).numpy().astype(float) * float(ps.scaler.scale_[i]) + float(ps.scaler.center_[i])

    res, causal = {"lagged_columns": cols[cols.index(FIRST_MARKET):], "band": {}}, []
    for s in ("val", "test"):
        if not np.array_equal(macro_block(mf, cols, scaler, t[s], 0), d[f"X_macro_{s}"]):
            raise SystemExit("the rebuilt macro block is not the one in the dataset")
        y, X = har.loc[t[s], "y"].values, d[f"X_{s}"]
        old, new = forecast(X, d[f"X_macro_{s}"]), forecast(X, macro_block(mf, cols, scaler, t[s], 1))
        F3.check_known(y, old, "nn", s)
        causal.append(pd.Series(new, t[s].tz_localize("UTC")))
        res["band"][s] = {"nn_vs_wls": F3.compare(y, new, wls.loc[t[s]].values), "nn_unlagged_qlike": F3.compare(y, old, new)["qlike_a"],
                          "nn_vs_frozen_harc": F3.compare(y, new, har.loc[t[s], "harc"].values), "lagged_vs_unlagged": F3.compare(y, new, old)}
    df = E2.frame()
    res["enc2"] = {}
    for k, nn in (("unlagged", None), ("lagged", pd.concat(causal))):
        e = df if nn is None else df.assign(nn=nn.reindex(df.index))
        v, q = E2.enc2_val(e), E2.enc2_test(e)
        res["enc2"][k] = {"val_verdict": v["verdict"], "val_t_nn": v["main"]["nn"]["t_hac"], "val_coef_nn": v["main"]["nn"]["coef"],
                          "test_verdict": q["verdict"], "test_ratio": q["main"]["ratio"], "test_p": q["main"]["p_one_sided"]}
    OUT.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    for _st in (sys.stdout, sys.stderr):
        _st.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
