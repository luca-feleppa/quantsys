# How much of the published claim is weekly calendar? Description on val and test, both already read: no gate, no new claim.
#   cal   the daily WLS HAR-C of the claim times its mean error in every hour of the week, estimated at each quarter start
#         on labels realized 31 hours earlier, hours with HAR-C on its floor left out: definition and code of WF22, fixed
#         before these numbers. A first run on 2026-12-24 forgot the floor hours: network / cal 0.907 on val, 0.960 on test
#   net   the CM1 network, mean of 20 seeds, and its four independent groups of 5
#   avg   its log average with the TAB1 trees, the kind of object that CONF1 confirms (there without macro inputs)
# The daily labels behind it are not in the repository; the report is results/vols/claim_calendar.json.
import argparse
import importlib.util
import io
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "results" / "vols" / "claim_calendar.json"


def load(name: str):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / "vol" / f"{name}.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


# HAR-C times its mean error by hour of the week, re-estimated every quarter on realized labels only.
def calendar_har(wls: pd.Series, y: pd.Series, low: pd.Series, first: pd.Timestamp, last: pd.Timestamp) -> pd.Series:
    def cell(i):
        return i.dayofweek * 24 + i.hour
    err, idx, out = np.exp(y - wls), wls.index, []
    for start in pd.date_range(first.to_period("Q").start_time, last, freq="QS"):
        past = idx[(idx <= start - pd.Timedelta(hours=31)) & ~low.values]
        now = idx[(idx >= start) & (idx < start + pd.DateOffset(months=3))]
        mean = err[past].groupby(cell(past)).mean()
        if len(mean) != 168:
            raise SystemExit("an hour of the week has no past label")
        out.append(wls[now] + np.log(mean.reindex(cell(now)).values))
    return pd.concat(out)


def measure() -> dict:
    from quantsys.model.vol_metrics import cosine_test
    w = load("wf22_judge")
    base, trees_lib, fam = w.P, w.TB, w.F3
    har, _, t = fam.load()
    if har.index[-1] >= pd.Timestamp("2026-10-22"):
        raise SystemExit("reserved labels in the file")
    trees = pd.read_parquet(trees_lib.DATA)
    idx = har.index[har.index >= har.index[0] + pd.Timedelta(days=w.WARMUP_D)]
    wls = fam.refit_har(har, idx)["wls"]
    low = wls <= base.har_floor(har, idx) + 1e-9
    cal, out = calendar_har(wls, har.loc[idx, "y"], low, t["val"][0], t["test"][-1]), {}
    for s in ("val", "test"):
        y, nets, x = har.loc[t[s], "y"].values, trees_lib.CM.members("pit", s), trees.loc[t[s]]
        if np.abs(x["wls"].values - wls[t[s]].values).max() > 1e-6:
            raise SystemExit("HAR-C differs from the one of the claim")

        def loss(f):
            return fam.qlike_series(np.exp(y), np.exp(f))
        k = w.COSINES if len(y) > w.SHORT else w.COSINES_SHORT
        ls = {"har": loss(x["wls"].values), "cal": loss(cal[t[s]].values), "net": loss(nets.mean(0)), "avg": loss((nets.mean(0) + x["G2"].values) / 2)}
        r = {"n": len(y), "first": str(t[s][0]), "last": str(t[s][-1])}
        for a, b in (("cal", "har"), ("net", "har"), ("net", "cal"), ("avg", "har"), ("avg", "cal")):
            c = cosine_test(ls[a] - ls[b], fam.seed_var(y, nets) if a in ("net", "avg") else 0.0, k)
            ratio = float(ls[a].mean() / ls[b].mean())
            r[f"{a}_over_{b}"] = {"ratio": ratio, "se_ratio": abs((ratio - 1) / c["t"]), "t": float(c["t"]), "p_one_sided": float(c["p_one_sided"])}
        groups = trees_lib.CM.groups(nets)
        for b in ("har", "cal"):
            g = [float(loss(v).mean() / ls[b].mean()) for v in groups]
            r[f"net_over_{b}_groups"] = {"mean": float(np.mean(g)), "each": g}
        out[s] = r
    return out


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        if isinstance(s, io.TextIOWrapper):
            s.reconfigure(encoding="utf-8", errors="replace")
    argparse.ArgumentParser(description="Share of the claim that a weekly calendar explains (description, no gate)").parse_args()
    res = measure()
    tmp = OUT.with_suffix(".tmp")
    tmp.write_bytes((json.dumps(res, indent=2) + "\n").encode())
    os.replace(tmp, OUT)
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
