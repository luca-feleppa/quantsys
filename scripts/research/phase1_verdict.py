# PHASE1: freezes the two families once every validation is read, then gives the verdict once every test is read.
#   family    lists what passed 2023 in all the admitted groups; without this file no test starts
#   verdict   Holm at 5%, one-sided, inside each family, over the number of hypotheses frozen before
import argparse
import json
import sys
from pathlib import Path

from scipy.stats import t as student

OUT = Path("results/vols")
LEVEL, LEAST_D, MERIT = .05, .04, 1.645
FAMILY = OUT / "phase1_family.json"
load = lambda p: json.loads(Path(p).read_text(encoding="utf-8"))        # noqa: E731


def ok(c) -> bool:
    return bool(c["D"] > 0) if c["family"] == "phase" else bool(c["sharpe"] > 0 and c["t_alpha"] > 0)


def family() -> dict:
    if FAMILY.exists():
        raise SystemExit("the family is already frozen")
    if list(OUT.glob("phase1_*test_*")):
        raise SystemExit("a test was read before the family was frozen")
    dev = {p.stem.replace("dev_", ""): load(p)["enters"] for p in OUT.glob("phase1_*dev_*.json")}
    inn = sorted(k.replace("phase1_", "", 1) for k, e in dev.items() if any(e.values()))
    name = lambda g, s: OUT / (f"phase1_intraday_{s}_{g[9:]}.json" if g.startswith("intraday_") else f"phase1_{s}_{g}.json")  # noqa: E731
    missing = [g for g in inn if not name(g, "val").exists()]
    if missing:
        raise SystemExit(f"validation still to read: {missing}")
    members = [[g, n, c["family"]] for g in inn for n, c in load(name(g, "val"))["claims"].items() if ok(c)]
    return {"groups": sorted({g for g, _, _ in members}), "members": members,
            "m": {f: sum(x[2] == f for x in members) for f in ("phase", "strategy")}}


def holm(p: list, m: int) -> list:
    out, worst = [0.] * len(p), 0.
    for k, i in enumerate(sorted(range(len(p)), key=lambda i: p[i])):
        worst = max(worst, min(1., (m - k) * p[i]))
        out[i] = worst
    return out


def verdict() -> dict:
    fam, out = load(FAMILY), {}
    name = lambda g: OUT / (f"phase1_intraday_test_{g[9:]}.json" if g.startswith("intraday_") else f"phase1_test_{g}.json")  # noqa: E731
    for f in ("phase", "strategy"):
        rows = [(g, n, load(name(g))["claims"][n]) for g, n, k in fam["members"] if k == f]
        p = [float(student.sf(c["t"], c["df"])) if c["t"] == c["t"] else 1. for _, _, c in rows]
        for (g, n, c), a, b in zip(rows, p, holm(p, fam["m"][f])):
            good = b <= LEVEL and (c["D"] >= LEAST_D if f == "phase" else c["t_alpha"] >= MERIT)
            out[f"{g}/{n}"] = c | {"p": a, "p_holm": b, "PASS": bool(good)} | ({"merit_of_phase": bool(good and c["phase"])} if f == "strategy" else {})
    return out


def main() -> int:
    ap = argparse.ArgumentParser(description="PHASE1: freeze the families, then the verdict")
    ap.add_argument("step", choices=["family", "verdict"])
    a = ap.parse_args()
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    res, path = (family(), FAMILY) if a.step == "family" else (verdict(), OUT / "phase1_verdict.json")
    path.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
