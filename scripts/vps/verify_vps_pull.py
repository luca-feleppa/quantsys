# BEFORE DELETING ANYTHING ON THE VPS: proves that home holds every row the server holds.
#   .\scripts\vps\pull_vps_data.ps1 -Days 400            (last pull and merge, collectors stopped)
#   .\scripts\vps\pull_vps_data.ps1 -Days 400 -NoMerge   (fresh copy of the server, left in staging)
#   python scripts/archive_data.py data/vps_staging --to <other drive>/server_final
#   python scripts/vps/verify_vps_pull.py --archived <other drive>/server_final   (exit 0 = COMPLETE)
# The pull writes staging/manifest.txt AFTER the copies: "<bytes> <path>" of every data file on
# the server, whatever -Days, plus "#listed <UTC>" and "#unit <name> <state>" lines. Checks:
#   1. the list is recent and whole, every service is stopped, the book is flat;
#   2. every listed file arrived with the listed size (a file that grew meanwhile fails here);
#   3. every staged row is at home with the same VALUES, not only the same key.
# A row whose key is at home with other values is counted apart ("differ"): the merge keeps
# home's version of the collector rows, so somebody has to look. It stops blocking only when the
# server's own file is, byte for byte, in the archive given with --archived. Read-only.
import argparse
import filecmp
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import merge_vps_data as mv                                             # noqa: E402

MANIFEST = "manifest.txt"
FULL_PULL = "run pull_vps_data.ps1 -Days 400 -NoMerge"
MAX_AGE_H = 24
# the server has all of these: a list without one of them is not whole.
REQUIRED_VOL = ("forecasts.parquet", "trades.jsonl", "exec_diag.jsonl")


# One hash per row. Same value = same hash, whatever the time unit (ns/us/ms), int or float
# after a concat, None or NaN; list cells are hashed by content.
def row_hash(d: pd.DataFrame) -> np.ndarray:
    out = {}
    for c in d.columns:
        s = d[c]
        if isinstance(s.dtype, pd.DatetimeTZDtype):
            s = s.dt.tz_convert("UTC").dt.as_unit("ns")
        elif pd.api.types.is_numeric_dtype(s):
            s = s.astype("float64") + 0.0                               # -0.0 == 0.0
        else:
            s = s.astype(object)
            s = pd.Series([v.tobytes().hex() if isinstance(v, np.ndarray) else "" if v is None or v is pd.NA or v != v
                           else str(v) for v in s], index=d.index, dtype=object)
        out[c] = s
    return pd.util.hash_pandas_object(pd.DataFrame(out), index=False).to_numpy()


# (rows whose key is not at home, rows at home with other values, rows). Home may hold more
# rows and more columns; a column it lacks counts as empty.
def compare_rows(staged: Path, canon: Path, keys: list) -> tuple[int, int, int]:
    a = pd.read_parquet(staged)
    if not canon.exists():
        return len(a), 0, len(a)
    b = pd.read_parquet(canon).reindex(columns=a.columns)
    no_key = ~np.isin(row_hash(a[keys]), row_hash(b[keys]))
    no_row = ~np.isin(row_hash(a), row_hash(b))
    return int(no_key.sum()), int((no_row & ~no_key).sum()), len(a)


# Same for a jsonl. Counts matter: two equal events in one second are two events.
def compare_jsonl(staged: Path, canon: Path, keys: tuple) -> tuple[int, int, int]:
    def key(r):
        return tuple(str(r.get(c)) for c in keys)
    a, home = mv.read_jsonl(staged), mv.read_jsonl(canon)
    have, left = {key(r) for r in home}, Counter(mv.record(r) for r in home)
    miss = differ = 0
    for r in a:
        t = mv.record(r)
        if left[t]:
            left[t] -= 1
        elif key(r) in have:
            differ += 1
        else:
            miss += 1
    return miss, differ, len(a)


def compare(job: tuple) -> tuple:
    name, staged, canon, keys = job
    try:
        return name, *(compare_jsonl if staged.suffix == ".jsonl" else compare_rows)(staged, canon, keys), ""
    except Exception as e:
        return name, 0, 0, 0, f"cannot be compared, unreadable here or in staging ({type(e).__name__})"


# archive_data.py keeps the project's relative paths: <archive>/data/vps_staging/...
def in_archive(staged: Path, staging: Path, archived: Path) -> bool:
    copy = archived / "data" / staging.name / staged.relative_to(staging)
    return copy.exists() and filecmp.cmp(staged, copy, shallow=False)


# The server's own list against what arrived.
def check_manifest(staging: Path, dirs: dict, required: list, now: datetime) -> tuple[list, dict]:
    if not (staging / MANIFEST).exists():
        return [f"no manifest, the last pull did not finish: {FULL_PULL}"], {}
    listed, units, files = None, {}, {}
    for line in (staging / MANIFEST).read_text(encoding="utf-8-sig").splitlines():
        if line.startswith("#listed "):
            listed = datetime.fromisoformat(line.split()[1])
        elif line.startswith("#unit "):
            units[line.split()[1]] = line.split()[2]
        elif line.strip():
            size, remote = line.strip().split(" ", 1)
            files["/".join(remote.rsplit("/", 2)[-2:])] = int(size)
    problems = []
    if listed is None or not units:
        problems.append(f"manifest without date or services, not written by this pull: {FULL_PULL}")
    elif (age := (now - listed).total_seconds() / 3600) > MAX_AGE_H:
        problems.append(f"the server's list is {age:.0f} h old: {FULL_PULL}")
    else:
        print(f"state of the server at {listed:%Y-%m-%d %H:%M} UTC")
    problems += [f"{u} is {s}: stop it, then pull again (the server is still writing)"
                 for u, s in units.items() if s not in ("inactive", "failed")]
    problems += [f"{d}: the server listed no file" for d in dirs if not any(f.startswith(d + "/") for f in files)]
    problems += [f"{f}: not in the server's list" for f in required if f not in files]
    absent = []
    for f, size in files.items():
        folder, name = f.split("/")
        p = dirs[folder] / name if folder in dirs else None
        if p is None:
            problems.append(f"{f}: listed, but its folder is not one this check knows")
        elif not p.exists():
            absent.append(f)
        elif p.stat().st_size != size:
            problems.append(f"{f}: {p.stat().st_size} bytes arrived, {size} listed (cut short, or still being written)")
    if absent:
        problems.append(f"{len(absent)} listed files were not downloaded (first {absent[0]}, last {absent[-1]}): {FULL_PULL}")
    return problems, files


def verify(staging: Path, single: list, daily: list, vol: tuple, mirror: list = (),
           now: datetime | None = None, workers: int = 4, archived: Path | None = None) -> list:
    vs, vc, jsonl = vol
    dirs = {s.parent.name: s.parent for s, *_ in single} | {s.name: s for s, *_ in daily} | {vs.name: vs}
    required = [f"{s.parent.name}/{s.name}" for s, *_ in single] + [f"{vs.name}/{f}" for f in REQUIRED_VOL]
    problems, files = check_manifest(staging, dirs, required, now or datetime.now(timezone.utc))

    jobs = [(f"{s.parent.name}/{s.name}", s, c, k) for s, c, k, _ in single]
    jobs += [(f"{s.name}/{f.name}", f, c / f.name, k) for s, c, k, _ in daily for f in sorted(s.glob("*.parquet"))]
    jobs.append((f"{vs.name}/forecasts.parquet", vs / "forecasts.parquet", vc / "forecasts.parquet", ["candle_ts"]))
    jobs += [(f"{vs.name}/{name}", vs / name, vc / name, k) for name, k in jsonl]
    jobs = [j for j in jobs if j[1].exists()]
    if len(jobs) > 8:
        with ProcessPoolExecutor(workers) as ex:
            res = list(ex.map(compare, jobs))
    else:
        res = [compare(j) for j in jobs]
    staged_at, unresolved = {j[0]: j[1] for j in jobs}, False
    for name, miss, differ, rows, err in res:
        if err:
            problems.append(f"{name}: {err}")
        if miss:
            problems.append(f"{name}: {miss} of {rows} rows are not at home")
        if differ and archived and in_archive(staged_at[name], staging, archived):
            print(f"{name}: {differ} rows differ, the server's file is in the archive")
        elif differ:
            unresolved = True
            problems.append(f"{name}: {differ} of {rows} rows are at home with other values (differ)")
    if unresolved:
        problems.append("rows that differ: home keeps its own version; to keep the server's too, archive data/vps_staging "
                        "with scripts/archive_data.py and give that folder with --archived")

    if (vs / "position.json").exists():
        problems.append("a position is still open on the server: shutdown_vps.ps1 -Settle, then pull again")
    for name in mirror:
        if name != "position.json" and (vs / name).exists() and (
                not (vc / name).exists() or (vs / name).read_bytes() != (vc / name).read_bytes()):
            problems.append(f"{vs.name}/{name}: home does not hold the same file")
    print(f"{len(files)} files listed by the server, {len(res)} compared, {sum(r[3] for r in res):,} rows: "
          f"{sum(r[1] for r in res):,} not at home, {sum(r[2] for r in res):,} differ")
    return problems


def main() -> int:
    for st in (sys.stdout, sys.stderr):
        st.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Is every row of the server at home?")
    ap.add_argument("--archived", type=Path, help="archive that holds a copy of data/vps_staging")
    a = ap.parse_args()
    problems = verify(mv.STAGING, mv.SINGLE_FILES, mv.DAILY_DIRS, (mv.VP_STAGING, mv.VP_CANON, mv.VP_JSONL), mv.VP_MIRROR,
                      archived=a.archived)
    print("\n".join(problems + ["NOT COMPLETE: do not delete anything on the server"]) if problems
          else "COMPLETE: every row of the server is at home, same values")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
