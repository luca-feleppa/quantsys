# CONF1CAL (pre-reg in STATUS.md): do the frozen CONF1 forecasts beat a HAR-C that knows the hour of the week? Runs once
# after `conf1_guard.py after`, on the forecasts and candles of that reading: no forecast is made here.
#   K1  the network-tree average beats B*, tested only if the guard confirmed H1 of CONF1. The network alone is off gate
# B* is the corrected baseline of the published claim (claim_calendar.py): the daily WLS HAR-C times its mean error in each
# hour of the week, re-estimated every quarter on labels realized 31 hours earlier, hours with HAR-C on its floor left out.
import argparse
import importlib.util
import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def _load(name: str):
    s = importlib.util.spec_from_file_location(name, Path(__file__).with_name(f"{name}.py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


C = _load("claim_calendar")
ALPHA, CLAIM, COSINES, WARMUP_D = 0.05, 0.95, 24, 180


# f: y, wls, cal, g3, nn, g2 in logs; bad: labels with a HAR-C on its floor. A PASS must also hold without them.
def judge(f: pd.DataFrame, bad: np.ndarray, h1_confirmed: bool) -> dict:
    from quantsys.model.vol_metrics import cosine_test, qlike_series    # noqa: PLC0415
    loss = {k: qlike_series(np.exp(f["y"].values), np.exp(f[k].values)) for k in ("wls", "cal", "g3", "nn", "g2")}

    def pair(a, b, keep=slice(None)):
        x, z = loss[a][keep], loss[b][keep]
        c = cosine_test(x - z, 0.0, COSINES)
        return {"n": len(x), "ratio": float(x.mean() / z.mean()), "t": float(c["t"]), "p_one_sided": float(c["p_one_sided"])}

    def holds(r):
        return r["ratio"] <= CLAIM and r["p_one_sided"] <= ALPHA
    r, without = pair("g3", "cal"), pair("g3", "cal", ~bad) if bad.any() else None
    ok = holds(r) and (without is None or holds(without))
    return {"h1_confirmed": bool(h1_confirmed), "floor_hours": int(bad.sum()),
            "K1": {**r, "without_floor_hours": without, "outcome": ("PASS" if ok else "NOT_SHOWN") if h1_confirmed else "NOT_TESTED"},
            "off_gate": {f"{a}_vs_{b}": pair(a, b) for a, b in (("nn", "cal"), ("g2", "cal"), ("cal", "wls"), ("g3", "wls"), ("nn", "wls"))}}


def baseline(j, raw: pd.DataFrame, t: pd.DatetimeIndex) -> pd.DataFrame:
    floor = _load("pan1_judge").har_floor
    har = j.F3.build_har_cj_frame(raw, j.F3.H, 24)
    idx = har.index[(har.index >= har.index[0] + pd.Timedelta(days=WARMUP_D)) & (har.index < pd.Timestamp(j.END))]
    wls = j.F3.refit_har(har, idx)["wls"]
    low = wls <= floor(har, idx) + 1e-9
    cal = C.calendar_har(wls, har.loc[idx, "y"], low, t[0], t[-1])
    return pd.DataFrame({"y": har.loc[t, "y"], "wls": wls[t], "cal": cal[t]})


def read() -> dict:
    guard = _load("conf1_guard")
    j = guard.J
    if not j.report("after").exists():
        raise SystemExit("conf1_guard.py after has not been run: CONF1 comes first")
    done = json.loads(j.report("after").read_text(encoding="utf-8"))
    j.assert_frozen()
    f, raw = pd.read_parquet(j.HOME / "forecasts.parquet"), guard.saved(Path(done["folder"]))[0]
    raw = raw[guard.naive(raw) < guard.END + j.F3.H * guard.HOUR].reset_index(drop=True)
    b = baseline(j, raw, f.index)
    if not np.abs(b[["y", "wls"]].values - f[["y", "wls"]].values).max() <= 1e-6:      # a NaN stops here too
        raise SystemExit("target or HAR-C is not the one CONF1 read: nothing scored")
    # hours counted by the guard, the HAR-C one bar older that sits inside the trees included
    bad = f.index.isin(pd.DatetimeIndex(sum(done["floor_labels"].values(), [])))
    res = judge(f.assign(cal=b["cal"]), bad, done["H1"]["final"] == "CONFIRMED")
    for h, k in (("H1", "g3_vs_wls"), ("H3", "nn_vs_wls")):
        if not abs(res["off_gate"][k]["ratio"] - done[h]["ratio"]) <= 1e-9:
            raise SystemExit(f"{h}: these forecasts do not give the ratio of CONF1")
    return res


def main() -> int:
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="CONF1CAL: CONF1 forecasts against the calendar-corrected HAR-C, read once")
    ap.add_argument("stage", choices=["read"])
    ap.parse_args()
    path = ROOT / "results" / "vols" / "conf1_cal_read.json"
    if path.exists():
        raise SystemExit(f"{path} already exists: the sample has been read")
    res = read()
    tmp = path.with_suffix(".tmp")
    tmp.write_bytes((json.dumps(res, indent=2) + "\n").encode())
    os.replace(tmp, path)
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
