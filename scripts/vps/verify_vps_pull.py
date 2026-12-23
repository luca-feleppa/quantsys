# BEFORE DELETING ANYTHING ON THE VPS: proves that home holds every row the server holds.
#   .\scripts\vps\pull_vps_data.ps1 -Days 400            (last pull and merge)
#   .\scripts\vps\pull_vps_data.ps1 -Days 400 -NoMerge   (fresh copy of the server, left in staging)
#   python scripts/vps/verify_vps_pull.py                (exit 0 = every row is at home)
# Two checks on every file of the server's own list (staging/manifest.txt, "<bytes> <path>"):
# it arrived with the same size, and each of its keys is in the canonical copy. Read-only.
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import merge_vps_data as mv                                             # noqa: E402

MANIFEST = "manifest.txt"


# Rows of `staged` whose key is not in `canon`. A missing canonical file misses them all.
def missing_rows(staged: Path, canon: Path, keys: list) -> tuple[int, int]:
    a = pd.read_parquet(staged, columns=keys)
    if not canon.exists():
        return len(a), len(a)
    have = pd.read_parquet(canon, columns=keys).drop_duplicates()
    m = a.merge(have, on=keys, how="left", indicator=True)
    return int((m["_merge"] == "left_only").sum()), len(a)


def read_jsonl(p: Path) -> list:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


def missing_jsonl(staged: Path, canon: Path, keys: tuple) -> tuple[int, int]:
    def key(r):
        return tuple(str(r.get(c)) for c in keys)
    a, have = read_jsonl(staged), {key(r) for r in read_jsonl(canon)}
    return sum(key(r) not in have for r in a), len(a)


# Files the server lists that did not arrive, or arrived with another size.
def not_arrived(staging: Path, dirs: dict) -> tuple[list, int]:
    lines = [x.split(" ", 1) for x in (staging / MANIFEST).read_text(encoding="utf-8-sig").splitlines() if x.strip()]
    bad = []
    for size, remote in lines:
        folder, name = remote.strip().rsplit("/", 2)[-2:]
        p = dirs[folder] / name
        if not p.exists() or p.stat().st_size != int(size):
            bad.append(f"{folder}/{name}")
    return bad, len(lines)


def verify(staging: Path, single: list, daily: list, vol: tuple) -> list:
    if not (staging / MANIFEST).exists():
        return ["no manifest: run the pull with -NoMerge first"]
    bad, n = not_arrived(staging, {s.name: s for s, *_ in daily})
    problems = [f"{p}: not arrived or different size" for p in bad]
    if n == 0:
        problems.append("the server listed no file")
    jobs = []
    for s, c, k, _ in single:
        if s.exists():
            jobs.append((s, c, k))
        else:
            problems.append(f"{s.name}: not arrived")
    for s, c, k, _ in daily:
        jobs += [(f, c / f.name, k) for f in sorted(s.glob("*.parquet"))]
    vs, vc, jsonl = vol
    if (vs / "forecasts.parquet").exists():
        jobs.append((vs / "forecasts.parquet", vc / "forecasts.parquet", ["candle_ts"]))
    else:
        problems.append("vol_paper/forecasts.parquet: not arrived")
    res = [(a.name, *missing_rows(a, c, k)) for a, c, k in jobs]
    res += [(name, *missing_jsonl(vs / name, vc / name, k)) for name, k in jsonl if (vs / name).exists()]
    problems += [f"{name}: {miss} of {rows} rows are not at home" for name, miss, rows in res if miss]
    print(f"{n} files listed by the server, {len(res)} compared, {sum(r[2] for r in res):,} rows")
    return problems


def main() -> int:
    for st in (sys.stdout, sys.stderr):
        st.reconfigure(encoding="utf-8", errors="replace")
    problems = verify(mv.STAGING, mv.SINGLE_FILES, mv.DAILY_DIRS, (mv.VP_STAGING, mv.VP_CANON, mv.VP_JSONL))
    print("\n".join(problems) if problems else "COMPLETE: every row of the server is at home")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
