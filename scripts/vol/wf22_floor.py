# WF22, amendment 1 (STATUS.md): hours in which a daily WLS HAR-C sits on its floor, the smallest variance of its
# estimation window. A few such hours inflate that model's loss and could hand a PASS to its opponent.
#   count   after fit, before read: how many judged hours, no loss computed
#   apply   after read: the outcomes of the judge with the amendment. It can only withdraw a PASS, never give one
# Per hypothesis: 0 hours, unchanged; up to 0.1% of its hours, a PASS must also hold without them; more, no conclusion.
import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

_s = importlib.util.spec_from_file_location("wf22_judge", Path(__file__).with_name("wf22_judge.py"))
W = importlib.util.module_from_spec(_s)
_s.loader.exec_module(W)

MAX_FLOOR = 0.001
WLS = ("wls", "wls5", "wls_iv")


# The floor of each daily refit, on the same estimation rows as the judge: those where all its regressors exist.
def floors(coin: str, t: pd.DatetimeIndex) -> pd.DataFrame:
    raw = W.candles(coin)[0]
    har = W.F3.build_har_cj_frame(raw[raw["open_time"] < W.P.RESERVED].reset_index(drop=True), W.F3.H, 24)
    out = {"wls": W.P.har_floor(har, t)}
    out["wls5"] = out["wls"]                                            # same targets and same rows
    if (W.HOME / f"iv_{coin}.parquet").exists():
        h = har[W.ingredient("iv", coin)["iv_30h"].reindex(har.index).notna()]
        out["wls_iv"] = W.P.har_floor(h, t.intersection(h.index))
    return pd.DataFrame(out).reindex(t)


def on_floor(f: pd.DataFrame, low: pd.DataFrame) -> pd.DataFrame:
    gap = pd.DataFrame({k: f[k] - low[k] for k in WLS if k in f and k in low})
    if (gap < -1e-9).any().any():
        raise SystemExit("a forecast below its own floor: the floor is not the one of the refit")
    return gap <= 1e-9


def forecasts(coin: str) -> pd.DataFrame:
    path = W.HOME / f"forecasts_{coin}.parquet"
    if W.C1.sha(path) != json.loads(W.report("fit", coin).read_text(encoding="utf-8"))["sha256"]:
        raise SystemExit("the forecasts are not the ones written by fit")
    return pd.read_parquet(path)


def count(coin: str) -> dict:
    f = forecasts(coin)
    bad = on_floor(f, floors(coin, f.index))
    return {"hours": len(f), "on_floor": {k: [str(t) for t in bad.index[bad[k]]] for k in bad}}


# One family at a time. The larger p of the two readings enters Holm, whose size does not change.
def amend(f: pd.DataFrame, family: dict, bad: pd.DataFrame) -> dict:
    out, p = {}, {}
    for h, v in family.items():
        a, b = v["pair"].split("/")
        t, _ = W.pair_index(f, a, b)
        hit = bad[[k for k in (a, b) if k in bad]].any(axis=1).reindex(t, fill_value=False).values
        p[h], out[h] = v["p_one_sided"], {"floor_hours": int(hit.sum()), "judge": v["outcome"]}
        ok = "ratio" in v and v["ratio"] <= W.MATERIAL[h]
        if hit.any() and hit.mean() <= MAX_FLOOR and "ratio" in v:
            r = W.compare(f, a, b, t[~hit])
            p[h], ok = max(p[h], r["p_one_sided"]), ok and r["ratio"] <= W.MATERIAL[h]
            out[h] |= {"ratio_without": r["ratio"], "p_without": r["p_one_sided"]}
        elif hit.any():
            p[h], ok = 1.0, False
        out[h]["material"] = bool(ok)
    sig = W.holm(p)
    for h, v in out.items():
        many = v["floor_hours"] and "ratio_without" not in v and v["judge"] != "NOT_TESTED"
        v["outcome"] = "NO_CONCLUSION" if many else "PASS" if v["judge"] == "PASS" and sig[h] and v["material"] else "NOT_TESTED" if v["judge"] == "NOT_TESTED" else "NOT_SHOWN"
    return out


def apply(coin: str) -> dict:
    f, res = forecasts(coin), json.loads(W.report("read", coin).read_text(encoding="utf-8"))
    hours = json.loads(W.report("floor", coin).read_text(encoding="utf-8"))["on_floor"]
    bad = pd.DataFrame({k: f.index.isin(pd.DatetimeIndex(v)) for k, v in hours.items()}, index=f.index)
    return {k: amend(f, res[k], bad) for k in ("A", "B", "replication") if k in res}


def main() -> int:
    ap = argparse.ArgumentParser(description="WF22 amendment 1: HAR-C on its floor")
    ap.add_argument("stage", choices=("count", "apply"))
    ap.add_argument("--coin", choices=list(W.CANDLES), default="btc")
    a = ap.parse_args()
    if a.stage == "count" and W.report("read", a.coin).exists():
        raise SystemExit("the count comes before the reading")
    res = {"count": count, "apply": apply}[a.stage](a.coin)
    W.report("floor" if a.stage == "count" else "amended", a.coin).write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    for _st in (sys.stdout, sys.stderr):
        _st.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
