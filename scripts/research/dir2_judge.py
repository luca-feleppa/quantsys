# DIR2 (pre-reg 2026-12-22): the DIR1 signals executed with resting orders instead of market orders.
# DIR1 found direction predictable but worth 2-5 bps gross against 10 bps of taker costs. Here the
# entry rests at the price of one minute after the decision and counts as filled only if a later bar
# trades THROUGH it, so the model is charged for adverse selection and for the winners it misses.
# Exit: resting order at the horizon, market order if it is not filled in time.
#   python scripts/research/dir2_judge.py val | test
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).parent))
import dir1_features as DF  # noqa: E402
import dir1_judge as DJ  # noqa: E402

RULES = ("M1_15", "M1_30", "M1_60", "M2_15", "M2_30", "H2_60")          # DIR1 val IC t >= 2
WAIT, TICK_SIZE = 5, 0.1                                               # minutes an order rests; price step
MAKER, TAKER = 0.0, 4e-4                                               # BTCUSDC perpetual schedule
MAKER_STD, TAKER_STD = 2e-4, 5e-4                                      # BTCUSDT base tier, off gate
GATE_T, ALPHA, M_FAMILY, MIN_FILLS = 1.5, 0.05, 6, 200
OUT = Path("results/vols")


# First bar of the WAIT bars after bar j that trades through a resting order; -1 if none does.
def fill_bar(low, high, price, j, side):
    k = j[:, None] + np.arange(1, WAIT + 1)
    hit = np.where(side[:, None] > 0, low[k] < price[:, None] - TICK_SIZE, high[k] > price[:, None] + TICK_SIZE)
    return np.where(hit.any(1), j + 1 + hit.argmax(1), -1)


# One row per signal: filled or not, gross log return, and whether each side paid the taker fee.
def execute(low, high, close, i, side, h) -> pd.DataFrame:
    j = i + 1                                                          # one minute of latency, as in DIR1
    ok = j + h + WAIT < len(close)
    j, side = j[ok], side[ok]
    entry, out = close[j], j + h
    filled = fill_bar(low, high, entry, j, side) >= 0
    limit = close[out]
    passive = fill_bar(low, high, limit, out, -side) >= 0
    px = np.where(passive, limit, close[out + WAIT])
    r = pd.DataFrame({"row": np.flatnonzero(ok), "filled": filled, "gross": side * np.log(px / entry), "exit_taker": ~passive})
    return r


def stats_of(e: pd.DataFrame, idx, h, maker, taker) -> dict:
    from scipy import stats                                            # noqa: PLC0415
    net = np.where(e["filled"], e["gross"] - maker - np.where(e["exit_taker"], taker, maker), 0.0)
    day = DJ.daily(net * DF.TICK / h, idx[e["row"].values])
    t, f = DJ.nw_t(day), e["filled"].values
    return {"net_bps": float(net[f].mean() * 1e4) if f.any() else 0.0, "t": t, "p": float(stats.norm.sf(t)),
            "net_ann": float(day.mean() * 365)}


def evaluate(bars, i, pos, idx, h) -> dict:
    on = pos != 0
    e = execute(*bars, i[on], pos[on], h)
    f = e["filled"].values
    sides = np.random.default_rng(0).choice([-1.0, 1.0], on.sum())
    z = execute(*bars, i[on], sides, h)
    r = {"signals": int(on.sum()), "fills": int(f.sum()), "fill_rate": float(f.mean()), "exit_taker_share": float(e["exit_taker"][f].mean()),
         "gross_bps_filled": float(e["gross"][f].mean() * 1e4), "gross_bps_all": float(e["gross"].mean() * 1e4),
         "random_side_gross_bps": float(z["gross"][z["filled"]].mean() * 1e4)}
    return {**r, "main": stats_of(e, idx[on], h, MAKER, TAKER), "standard_fees": stats_of(e, idx[on], h, MAKER_STD, TAKER_STD)}


def positions(p, wanted):
    out, cache = {}, {}
    for r in wanted:
        rule, h = r.split("_")
        j = DJ.HZ.index(int(h))
        if rule[0] == "H":
            out[r] = DJ.specialist(p, rule, j)[0]
            continue
        if rule not in cache:
            cache[rule] = DJ.scores(p, rule)[:2]
        sh, so = cache[rule]
        out[r] = DJ.model_position(sh[:, j], so[:, j], p.sig[p.hold, j], p.sig[p.out, j])
    return out


def report(stage: str) -> Path:
    return OUT / f"dir2_{stage}.json"


def main() -> int:
    ap = argparse.ArgumentParser(description="DIR2: DIR1 signals with resting orders")
    ap.add_argument("stage", choices=["val", "test"])
    stage = ap.parse_args().stage
    if report(stage).exists():
        raise SystemExit(f"{report(stage)} already exists: the stage is read once")
    wanted = list(RULES)
    if stage == "test":
        v = json.loads(report("val").read_text(encoding="utf-8"))
        wanted = v.get("advanced") or []
        if not wanted:
            raise SystemExit("no rule advanced on val, the test is not read")
    report(stage).write_text(json.dumps({"verdict": "STARTED"}), encoding="utf-8")
    t0, p = time.time(), DJ.Panel(stage)
    b = pd.read_parquet(DF.DATA / "BTCUSDT.parquet", columns=["low", "high", "close"])
    bars = tuple(b[c].values.astype(float) for c in ("low", "high", "close"))
    i, idx, res = p.i[p.out], p.idx[p.out], {}
    for r, pos in positions(p, wanted).items():
        res[r] = evaluate(bars, i, pos, idx, int(r.split("_")[1]))
        print(r, json.dumps(res[r]), f"{time.time() - t0:.0f}s", flush=True)
    # a resting order filled at random must not earn: if it does, the fill model is too generous
    engine = all(v["random_side_gross_bps"] <= 0.5 for v in res.values())
    if not engine:
        body = {"verdict": "NO_CONCLUSION", "failed_control": "random sides earn with this fill model"}
    elif stage == "val":
        adv = [r for r, v in res.items() if v["main"]["net_bps"] > 0 and v["main"]["t"] >= GATE_T and v["fills"] >= MIN_FILLS]
        body = {"verdict": "ADVANCE" if adv else "STOP", "advanced": adv}
    else:
        h = DJ.holm({r: v["main"]["p"] for r, v in res.items()}, M_FAMILY)
        ok = [r for r, v in res.items() if h[r] and v["main"]["net_bps"] > 0 and v["fills"] >= MIN_FILLS]
        body = {"verdict": "PASS" if ok else "FAIL", "passed": ok, "holm": h}
    report(stage).write_text(json.dumps({**body, "rules": res}, indent=2), encoding="utf-8")
    print(json.dumps(body))
    return 0


if __name__ == "__main__":
    for _st in (sys.stdout, sys.stderr):
        _st.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
