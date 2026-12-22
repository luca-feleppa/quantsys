# WIN1 (pre-reg 2026-12-22): the training windows end one bar before the label bar. The target covers
# bars t+1..t+30 and bar t is already closed, so the network ignores one known hour, and the live window
# (which does end on the last bar) is shifted by one bar from training. Does closing the gap help?
# Arms of CM1 without macro, 20 paired seeds each: "none" (as published) and "fresh" (window ends on t).
#   python scripts/vol/win1_judge.py val | test      reports in results/vols/win1_<split>.json
import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np

_s = importlib.util.spec_from_file_location("cm1_judge", Path(__file__).with_name("cm1_judge.py"))
CM = importlib.util.module_from_spec(_s)
_s.loader.exec_module(CM)
F3 = CM.F3
SCREEN, ALPHA = 0.99, 0.05
OUT = Path("results/vols")


# Jackknife variance of the QLIKE gap over seeds shared by the two arms.
def paired_seed_var(y, a, b) -> float:
    m, q = len(a), lambda f, i: F3.qlike(np.exp(y), np.exp(np.delete(f, i, axis=0).mean(axis=0)))
    d = np.array([q(a, i) - q(b, i) for i in range(m)])
    return float((m - 1) / m * ((d - d.mean()) ** 2).sum())


def read(split: str) -> dict:
    har, _, t = F3.load()
    y = har.loc[t[split], "y"].values
    f = {a: CM.members(a, split) for a in ("fresh", "none")}
    wls = F3.refit_har(har, t[split])["wls"].loc[t[split]].values
    main_ = F3.compare(y, f["fresh"].mean(axis=0), f["none"].mean(axis=0), extra_var=paired_seed_var(y, f["fresh"], f["none"]))
    if split == "val":
        v = "ADVANCE" if main_["ratio"] <= SCREEN else "NOT_SHOWN"
    else:
        v = "PASS" if main_["ratio"] < 1 and main_["p_one_sided"] <= ALPHA else "NOT_SHOWN"
    return {"verdict": v, "main": main_, "vs_wls": {a: F3.compare(y, x.mean(axis=0), wls) for a, x in f.items()},
            "group_ratios": [F3.compare(y, a, b)["ratio"] for a, b in zip(CM.groups(f["fresh"]), CM.groups(f["none"]))]}


def report(split: str) -> Path:
    return OUT / f"win1_{split}.json"


def main() -> int:
    ap = argparse.ArgumentParser(description="WIN1: input window ending on the label bar")
    ap.add_argument("split", choices=["val", "test"])
    split = ap.parse_args().split
    if report(split).exists():
        raise SystemExit(f"{report(split)} already exists: the split is read once")
    if split == "test" and (not report("val").exists() or json.loads(report("val").read_text(encoding="utf-8"))["verdict"] != "ADVANCE"):
        raise SystemExit("the aligned window did not advance on val, the test is not read")
    try:
        res = read(split)
    except F3.NoConclusion as e:
        res = {"verdict": "NO_CONCLUSION", "failed_control": str(e)}
    report(split).write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    for _st in (sys.stdout, sys.stderr):
        _st.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
