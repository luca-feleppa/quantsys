# VPS DATA MERGE → CANONICAL COPY (home side). Reconciles the files pulled
# by pull_vps_data.ps1 (data/vps_staging/) into data/iv/ and data/orderbook/:
#   - atm_30h / atm_greeks.parquet : union on timestamp + sort; dvol: same, server's row wins
#   - iv/chain/*.parquet (dailies): dedup on (snapshot_ts, instrument_name)
#   - orderbook/*.parquet (dailies): dedup on (timestamp, symbol)
#   - deribit_trades/*.parquet (dailies): dedup on trade_id
# Dual polling (home on + VPS) duplicates ticks by design: dedup IS the
# merge semantics, not a workaround. Atomic writes (atomic_save_parquet:
# tmp + os.replace — THEORY.md §12.5 safety net).
# A file that cannot be read is left alone, the others are merged, exit code 1.
# HEARTBEAT: warns when the latest VPS tick (staging file, NOT the merged
# one) is older than --stale-hours → collector down on the VPS.
import argparse
import json
import logging
import os
import shutil
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
from quantsys.utils import setup_logging                      # noqa: E402
from quantsys.utils.atomic_save import atomic_save_parquet    # noqa: E402

setup_logging()
log = logging.getLogger("quantsys.script.vps_merge")

# project root (scripts/vps/ → 2 levels up); CWD-independent paths.
ROOT = Path(__file__).resolve().parents[2]
STAGING = ROOT / "data" / "vps_staging"

# merge map — (staging, canonical, dedup keys, time column for sorting).
SINGLE_FILES = [
    (STAGING / "iv" / "atm_30h.parquet", ROOT / "data" / "iv" / "atm_30h.parquet",
     ["timestamp"], "timestamp"),
    (STAGING / "iv" / "dvol.parquet", ROOT / "data" / "iv" / "dvol.parquet",
     ["timestamp"], "timestamp"),
    # C4 (2026-07-18) — ATM ~30h straddle greeks (01c --greeks): 1 row/tick.
    (STAGING / "iv" / "atm_greeks.parquet", ROOT / "data" / "iv" / "atm_greeks.parquet",
     ["timestamp"], "timestamp"),
]
DAILY_DIRS = [
    (STAGING / "iv" / "chain", ROOT / "data" / "iv" / "chain",
     ["snapshot_ts", "instrument_name"], "snapshot_ts"),
    (STAGING / "orderbook", ROOT / "data" / "orderbook",
     ["timestamp", "symbol"], "timestamp"),
    # Deribit option trades (01e): trade_id is the venue's natural key.
    (STAGING / "deribit_trades", ROOT / "data" / "deribit_trades",
     ["trade_id"], "timestamp"),
]


# Files where the server's row replaces home's on the same key. dvol: the poller rewrites the
# hour in progress until it closes, so a home row merged mid-hour would stay unfinished forever.
SERVER_WINS = {"dvol.parquet", "forecasts.parquet"}


def merge_one(staged: Path, canon: Path, keys: list[str], ts_col: str,
              server_wins: bool = False) -> tuple[int, int]:
    # merges ONE staged file into the canonical one: home's rows stay as they are, the staged
    # rows with a key home lacks are added (with server_wins they also replace home's).
    # What decides is the keys, not the row counts: duplicates at home could offset new rows.
    # Returns (canonical rows before, after) for logging.
    new = pd.read_parquet(staged).drop_duplicates(subset=keys, keep="last" if server_wins else "first")
    if not canon.exists():
        n_before, merged = 0, new
    else:
        old = pd.read_parquet(canon)
        n_before = len(old)
        if server_wins:
            old = old[~has_key(old, new, keys)]
        else:
            new = new[~has_key(new, old, keys)]
            if new.empty:
                return n_before, n_before
        merged = pd.concat([old, new], ignore_index=True)
    merged = merged.sort_values(ts_col, kind="stable").reset_index(drop=True)
    canon.parent.mkdir(parents=True, exist_ok=True)
    atomic_save_parquet(merged, canon, index=False)
    return n_before, len(merged)


# For each row of `a`: is its key in `b`?
def has_key(a: pd.DataFrame, b: pd.DataFrame, keys: list[str]) -> np.ndarray:
    m = a[keys].merge(b[keys].drop_duplicates(), on=keys, how="left", indicator=True)
    return (m["_merge"] == "both").to_numpy()


# ── vol-paper (04b on the VPS since 2026-07-18) ──────────────────────────
# The VPS is the AUTHORITATIVE forward-test source: on duplicates the
# staging rows win (SERVER_WINS), unlike the collectors, where home's row stays.
# Jsonl files are merged by key; position/hedge_state/adaptive journal are PRESENCE-mirrored
# (absent on VPS = flat) only under the _pulled.ok marker.
VP_STAGING = STAGING / "vol_paper"
VP_CANON = ROOT / "results" / "vol_paper"
VP_JSONL = [
    ("trades.jsonl", ("entry_ts", "settled_ts")),
    ("exec_diag.jsonl", ("ts",)),
    ("hedge_ledger.jsonl", ("ts",)),
    ("adaptive.jsonl", ("ts",)),
]
VP_MIRROR = ["position.json", "hedge_state.json", "adaptive_entry_journal.json"]


def read_jsonl(p: Path) -> list:
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()] if p.exists() else []


# One record as text: NaN equals NaN and field order does not matter.
def record(r: dict) -> str:
    return json.dumps(r, sort_keys=True, default=str)


def merge_jsonl(staged: Path, canon: Path, keys: tuple) -> tuple[int, int]:
    # key-based union, sorted by key; atomic write (.tmp + os.replace, repo safety net).
    # The server's records replace home's under the same key, but a key can hold several
    # events (timestamps have one-second resolution): all of them are kept, and a server
    # that holds fewer than home never removes any.
    def groups(rows):
        out = {}
        for r in rows:
            out.setdefault(tuple(str(r.get(k)) for k in keys), []).append(r)
        return out

    old, server = read_jsonl(canon), groups(read_jsonl(staged))
    merged, replaced = groups(old), 0
    for k, rows in server.items():
        have, same = merged.get(k, []), {record(r) for r in rows}
        only_home = [r for r in have if record(r) not in same]
        fewer = len(rows) < len(have)
        merged[k] = rows + only_home if fewer else rows
        replaced += 0 if fewer else len(only_home)
    if replaced:
        log.warning(f"{canon.name}: {replaced} record di casa sostituiti dalla versione del server / "
                    f"home records replaced by the server's version")
    rows = [r for k in sorted(merged) for r in merged[k]]
    if [record(r) for r in rows] != [record(r) for r in old] or not canon.exists():
        canon.parent.mkdir(parents=True, exist_ok=True)
        tmp = canon.with_suffix(canon.suffix + ".tmp")
        tmp.write_text("".join(json.dumps(r, default=str) + "\n" for r in rows),
                       encoding="utf-8")
        os.replace(tmp, canon)
    return len(old), len(rows)


# Every staged file into its canonical copy. One unreadable file must not cost the others:
# it is left as it is (reading fails before any write), logged and returned.
def merge_all(single: list, daily: list, vp_staging: Path, vp_canon: Path, vp_jsonl: list) -> list:
    jobs = [(merge_one, s, c, k, ts, s.name in SERVER_WINS) for s, c, k, ts in single]
    jobs += [(merge_one, f, c / f.name, k, ts) for s, c, k, ts in daily for f in sorted(s.glob("*.parquet"))]
    jobs.append((merge_one, vp_staging / "forecasts.parquet", vp_canon / "forecasts.parquet",
                 ["candle_ts"], "candle_ts", True))
    jobs += [(merge_jsonl, vp_staging / name, vp_canon / name, k) for name, k in vp_jsonl]
    failed = []
    for fn, staged, canon, *rest in jobs:
        if not staged.exists():
            continue
        name = f"{canon.parent.name}/{canon.name}"
        try:
            b, a = fn(staged, canon, *rest)
        except Exception as e:
            log.error(f"merge {name} FALLITO/FAILED, copia di casa intatta / home copy untouched: "
                      f"{type(e).__name__}: {e}")
            failed.append(name)
            continue
        if a != b or canon.parent == vp_canon or staged.parent.name == "iv":
            log.info(f"merge {name}: {b} → {a} righe/rows (+{a - b})")
    return failed


def mirror_vol_paper():
    # presence mirror ONLY after a successful pull (marker): copy or delete.
    if (VP_STAGING / "_pulled.ok").exists():
        for name in VP_MIRROR:
            staged, canon = VP_STAGING / name, VP_CANON / name
            if staged.exists():
                canon.parent.mkdir(parents=True, exist_ok=True)
                shutil.copyfile(staged, canon)
            elif canon.exists():
                canon.unlink()
                log.info(f"vol_paper/{name}: assente sul VPS (flat) — rimosso in "
                         f"canonico / absent on VPS (flat) — canonical removed")


def heartbeat(stale_hours: float) -> bool:
    # VPS staleness measured on the STAGING files (they snapshot the remote
    # collector state at pull time). True = everything fresh.
    ok = True
    now = pd.Timestamp.now(tz="UTC")
    # per-check threshold: 01e trades are written only when the market
    # prints fills → wide threshold (≥6h) against false WARNs (2026-07-16
    # audit, MINOR: without this check a dead 01e was invisible to the
    # daily pull, and the ~24h API retention makes the gap unrecoverable).
    checks = [("IV poller (atm_30h)", STAGING / "iv" / "atm_30h.parquet", "timestamp", stale_hours)]
    ob_files = sorted((STAGING / "orderbook").glob("*.parquet"))
    if ob_files:
        checks.append(("L2 recorder (orderbook)", ob_files[-1], "timestamp", stale_hours))
    tr_files = sorted((STAGING / "deribit_trades").glob("*.parquet"))
    if tr_files:
        checks.append(("Trades recorder (deribit_trades)", tr_files[-1], "timestamp",
                       max(stale_hours, 6.0)))
    # 04b (VPS since 2026-07-18): candle_ts is the tick's CLOSED candle →
    # physiological age ~1-2h; 3.5h threshold = tolerates one failed tick.
    if (VP_STAGING / "forecasts.parquet").exists():
        checks.append(("Vol-paper 04b (forecasts)", VP_STAGING / "forecasts.parquet",
                       "candle_ts", max(stale_hours, 3.5)))
    for name, path, col, thresh in checks:
        if not path.exists():
            log.warning(f"HEARTBEAT {name}: file di staging assente / staging file missing")
            ok = False
            continue
        last = pd.to_datetime(pd.read_parquet(path, columns=[col])[col].max(), utc=True)
        age_h = (now - last).total_seconds() / 3600
        if age_h > thresh:
            log.warning(f"HEARTBEAT {name}: ultimo tick VPS {age_h:.1f}h fa (> {thresh}h) "
                        f"— collector remoto probabilmente GIU' / remote collector likely DOWN")
            ok = False
        else:
            log.info(f"HEARTBEAT {name}: fresco/fresh ({age_h:.1f}h)")
    # fresh forecasts do not prove settlements advance: an expired, never-settled
    # position blocks every new entry (72 days unnoticed from 2026-10-11).
    pos_file = VP_STAGING / "position.json"
    if pos_file.exists():
        expiry = pd.Timestamp(json.loads(pos_file.read_text(encoding="utf-8"))["expiry_ms"],
                              unit="ms", tz="UTC")
        late_h = (now - expiry).total_seconds() / 3600
        if late_h > 30:
            log.warning(f"HEARTBEAT Vol-paper 04b: posizione SCADUTA da {late_h:.0f}h e non "
                        f"regolata — forward test FERMO / position EXPIRED {late_h:.0f}h ago, "
                        f"not settled — forward test STUCK")
            ok = False
    return ok


def main() -> int:
    # Windows console UTF-8 boilerplate (new-script checklist — cp1252 bug).
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")

    ap = argparse.ArgumentParser(description="Merge dati VPS → copia canonica / VPS data merge")
    ap.add_argument("--stale-hours", type=float, default=3.0,
                    help="soglia heartbeat staleness VPS (ore) / VPS staleness threshold (hours)")
    ap.add_argument("--keep-staging", action="store_true",
                    help="non pulire data/vps_staging dopo un merge sano (default: "
                         "pulito se heartbeat OK) / do not clean data/vps_staging "
                         "after a healthy merge (default: cleaned when heartbeat OK)")
    args = ap.parse_args()

    if not STAGING.exists():
        log.error(f"staging assente/missing: {STAGING} — lancia prima pull_vps_data.ps1")
        return 1

    failed = merge_all(SINGLE_FILES, DAILY_DIRS, VP_STAGING, VP_CANON, VP_JSONL)
    mirror_vol_paper()
    if failed:
        log.error(f"merge INCOMPLETO/INCOMPLETE: {len(failed)} file non uniti, staging conservato / "
                  f"files not merged, staging kept: {', '.join(failed)}")

    fresh = heartbeat(args.stale_hours)
    if failed:
        return 1
    # 2026-07-18 hygiene — staging duplicates ~40 MB already merged into the
    # canonical copies: cleaned AFTER the heartbeat (which reads it) and ONLY
    # when the heartbeat is healthy; on WARN it stays on disk as debug
    # evidence of the last pull.
    if fresh and not args.keep_staging:
        shutil.rmtree(STAGING, ignore_errors=True)
        log.info("staging pulito (ricreato al prossimo pull) / staging cleaned "
                 "(recreated at next pull)")
    log.info("merge completato / merge done" + ("" if fresh else " — CON WARNING HEARTBEAT / WITH HEARTBEAT WARNINGS"))
    return 0 if fresh else 2


if __name__ == "__main__":
    sys.exit(main())
