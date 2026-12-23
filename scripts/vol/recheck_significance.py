# Errata of 2026-12-24: the closed gates of the variance line, scored again with the test calibrated for overlapping
# targets (vol_metrics.cosine_test) next to the lag-30 one they were decided with. Samples already read, no new choice.
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
_s = importlib.util.spec_from_file_location("pan1_judge", Path(__file__).with_name("pan1_judge.py"))
P = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P)
from quantsys.model.vol_metrics import cosine_test  # noqa: E402

TB, F3 = P.TB, P.F3
OUT = Path("results/vols/recheck_significance.json")


def both(la: np.ndarray, lb: np.ndarray, seed_var: float) -> dict:
    from scipy import stats                                             # noqa: PLC0415
    dm = F3.diebold_mariano(la, lb, h=F3.H, lag=F3.H)
    t = dm["mean_diff"] / np.hypot(dm["mean_diff"] / dm["dm_hln"], np.sqrt(seed_var))
    new = cosine_test(la - lb, seed_var)
    return {"ratio": float(la.mean() / lb.mean()), "t_lag30": float(t), "p_lag30": float(stats.t.cdf(t, dm["n"] - 1)),
            "t_calibrated": new["t"], "p_calibrated": new["p_one_sided"], "n": new["n"]}


def main() -> int:
    har, _, t = F3.load()
    trees, out = pd.read_parquet(TB.DATA), {}
    for s in ("val", "test"):
        y, x, nets = har.loc[t[s], "y"].values, trees.loc[t[s]], TB.CM.members("pit", s)
        loss = lambda f: F3.qlike_series(np.exp(y), np.exp(f))          # noqa: B023,E731
        nn, sv = nets.mean(axis=0), F3.seed_var(y, nets)
        g3 = (x["G2"].values + nn) / 2
        out[s] = {"CM1 network/HAR-C": both(loss(nn), loss(x["wls"].values), sv), "TAB1 average/network": both(loss(g3), loss(nn), sv),
                  "TAB1 average/HAR-C": both(loss(g3), loss(x["wls"].values), sv)}
    f = pd.read_parquet(P.HOME / "forecasts.parquet")
    fr = {c: f.loc[c] for c in P.COINS}
    for s in ("val", "test"):
        u = P.common(fr, P.SPLITS[s])
        out[s]["PAN1 pooled/own trees"] = both(P.panel_loss(fr, "pool", u), P.panel_loss(fr, "own", u), P.seed_var(fr, "pool", u) + P.seed_var(fr, "own", u))
    OUT.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps(out, indent=1))
    return 0


if __name__ == "__main__":
    for _st in (sys.stdout, sys.stderr):
        _st.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
