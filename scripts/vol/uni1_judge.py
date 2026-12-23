# UNI1 (pre-reg 2026-12-23): does the common tree model of PAN1 work on coins it was never trained on?
#   H1  the common model beats each new coin's own daily WLS HAR-C
#   H2  the common model beats trees trained on the coin itself
# Fixed order, 5% one-sided each, H2 only if H1 passes. One reading over the whole period, the days of
# the October 2025 crash included: nothing is selected here, so there is no val split.
# The model is PAN1's, refitted with the same rows and seeds; it must return PAN1's forecasts exactly.
#   download | prepare | fit | read
# Inputs and recipe are those of pan1_judge.py; files go to data/pan1 next to the first ten coins.
import argparse
import importlib.util
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
_s = importlib.util.spec_from_file_location("pan1_judge", Path(__file__).with_name("pan1_judge.py"))
P = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P)
C1, F3 = P.C1, P.F3

NEW = ("DOTUSDT", "BCHUSDT", "FILUSDT", "SANDUSDT", "NEARUSDT", "AXSUSDT", "ATOMUSDT", "MANAUSDT", "TRXUSDT", "CRVUSDT")
SPAN = (P.SPLITS["val"][0], P.SPLITS["test"][1])                        # crash days included
PAIRS = {"H1": ("pool", "wls"), "H2": ("pool", "own")}
MIN_COINS = 9                                                           # one candle missing in one coin must not remove the hour for all
MATERIAL, ALPHA, MAX_GAP_H, MAX_FLOOR = {"H1": 0.97, "H2": 0.98}, 0.05, 48, 0.001
FORECASTS = P.HOME / "uni1_forecasts.parquet"


def report(stage: str) -> Path:
    return P.OUT / f"uni1_{stage}.json"


def download() -> dict:
    with ThreadPoolExecutor(8) as ex:
        res = dict(zip(NEW, ex.map(P.fetch, NEW)))
    for s in NEW:                                                       # a long hole can hide a different coin under the same ticker
        gap = C1.read_candles(P.HOME / f"{s}_candles.parquet")["open_time"].diff().max()
        if gap > pd.Timedelta(hours=MAX_GAP_H):
            raise SystemExit(f"{s}: candles stop for {gap}")
    return res


def prepare_one(sym: str) -> str:                                       # top level: child processes must find it by name
    return P.prepare_one(sym)


def prepare() -> dict:
    with ProcessPoolExecutor(5) as ex:
        return dict(zip(NEW, ex.map(prepare_one, NEW)))


# A coin's own trees, or the common model of PAN1 applied to the new coins and, as a control, to ETH.
def fit_task(task: str) -> tuple[dict, int, int]:
    if task != "pool":
        return P.fit_task(task)
    X, r, t = [], [], []
    for s in (P.BTC, *P.COINS):
        d = P.load(s)[0]
        u = P.train_index(d.index[~d["on_floor"].values])
        X.append(d.loc[u, P.input_cols(d)].values)
        r.append(np.exp(d.loc[u, "y"] - d.loc[u, "wls_lag"]).values)
        t.append(u.values)
    outs = {}
    for s in (*NEW, P.COINS[0]):
        d = P.load(s)[0]
        outs[s] = d.loc[P.eval_index(d.index), P.input_cols(d)].values
    p, n = P.trees(np.concatenate(X), np.concatenate(r), pd.DatetimeIndex(np.concatenate(t)), outs)
    return p, n, sum(map(len, r))


def start_fit(threads: int, procs: int) -> ProcessPoolExecutor:
    os.environ["OMP_NUM_THREADS"] = str(threads)                        # read by the children when they start
    ex = ProcessPoolExecutor(procs)
    list(ex.map(abs, range(procs * 4)))                                 # start them now, with this setting
    return ex


def fit() -> dict:
    with start_fit(4, 1) as a, start_fit(2, 2) as b:
        pool, own = a.submit(fit_task, "pool"), b.map(fit_task, NEW)
        done = dict(zip(NEW, own))
        pool = pool.result()
    ref = pd.read_parquet(P.HOME / "forecasts.parquet").loc[P.COINS[0]]
    again = pool[0][P.COINS[0]].T + ref["wls_lag"].values[:, None]
    gap = float(np.abs(again - ref[P.member_cols(ref, "pool")].values).max())
    if gap > 1e-6:
        raise SystemExit(f"the common model is not the one of PAN1: largest log gap {gap}")
    level = json.loads((P.HOME / f"{P.BTC}_scale.json").read_text(encoding="utf-8"))["median"]["lrv_24"]
    frames, floor = {}, {}
    for s in NEW:
        d, sc = P.load(s)
        t = P.eval_index(d.index)
        f = d.loc[t, ["y", "wls", "wls_lag"]].copy()
        f["naive"] = d.loc[t, "lrv_24"] - level + sc["median"]["lrv_24"] + np.log(F3.H)
        for k, p in (("own", done[s][0][s]), ("pool", pool[0][s])):
            f = f.join(pd.DataFrame(p.T + f["wls_lag"].values[:, None], index=t, columns=[f"{k}_{i}" for i in range(len(p))]))
        frames[s], floor[s] = f, float(d.loc[t, "on_floor"].mean())
    pd.concat(frames, names=["coin", "t"]).to_parquet(FORECASTS)
    return {"verdict": "FITTED", "sha256": C1.sha(FORECASTS), "gap_to_pan1": gap, "trees": {"pool": pool[1], **{k: v[1] for k, v in done.items()}},
            "share_of_labels_on_the_har_floor": floor}


def judge(fr: dict, floor: dict) -> dict:
    t = pd.date_range(*SPAN, freq="h", inclusive="left")
    F3.require(all(np.isfinite(f.values).all() for f in fr.values()), "missing forecasts")
    coins = sum(pd.Series(1, index=f.index).reindex(t, fill_value=0) for f in fr.values())
    F3.require(coins.min() >= MIN_COINS, f"only {coins.min()} coins at {coins.idxmin()}")
    F3.require(max(floor.values()) <= MAX_FLOOR, f"the HAR-C falls on its floor: {floor}")
    one = {s: {s: f} for s, f in fr.items()}
    own_t = {s: t.intersection(f.index) for s, f in fr.items()}
    har = {s: P.compare(one[s], "wls", "naive", own_t[s])["ratio"] for s in fr}
    F3.require(sum(v < 1 for v in har.values()) >= 8, f"HAR-C does not beat the last day's variance: {har}")
    res, alive = {"n": len(t), "hours_with_all_coins": int((coins == len(fr)).sum()), "har_vs_naive": har}, True
    for h, (a, b) in PAIRS.items():
        r = P.compare(fr, a, b, t)
        ok = r["ratio"] <= MATERIAL[h] and r["p_one_sided"] <= ALPHA
        res[h] = {**r, "outcome": ("PASS" if ok else "NOT_SHOWN") if alive else "NOT_TESTED",
                  "t_hac_120": P.compare(fr, a, b, t, 120)["t"], "by_coin": {s: P.compare(one[s], a, b, own_t[s])["ratio"] for s in fr}}
        alive = alive and ok
    a, b = (pd.Timestamp(x) for x in P.CRASH)
    parts = {"before": t[t < a], "crash": t[(t >= a) & (t < b)], "after": t[t >= b]}
    res["off_gate"] = {k: {"n": len(u), **{m: float(P.panel_loss(fr, m, u).mean()) for m in ("wls", "own", "pool")}} for k, u in parts.items()}
    res["off_gate"]["own_vs_wls"] = P.compare(fr, "own", "wls", t)
    return {"verdict": res["H1"]["outcome"], **res}


def read() -> dict:
    fitted = json.loads(report("fit").read_text(encoding="utf-8"))
    if C1.sha(FORECASTS) != fitted["sha256"]:
        raise SystemExit("the forecasts are not the ones written by fit")
    x = pd.read_parquet(FORECASTS)
    return judge({s: x.loc[s] for s in NEW}, fitted["share_of_labels_on_the_har_floor"])


STAGES = {"download": download, "prepare": prepare, "fit": fit, "read": read}


def main() -> int:
    ap = argparse.ArgumentParser(description="UNI1: the common model on coins it has never seen")
    ap.add_argument("stage", choices=list(STAGES))
    stage = ap.parse_args().stage
    if stage in ("fit", "read") and report(stage).exists():
        raise SystemExit(f"{report(stage)} already exists: the stage is run once")
    try:
        res = STAGES[stage]()
    except F3.NoConclusion as e:
        res = {"verdict": "NO_CONCLUSION", "failed_control": str(e)}
    if stage in ("fit", "read"):
        report(stage).write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    for _st in (sys.stdout, sys.stderr):
        _st.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
