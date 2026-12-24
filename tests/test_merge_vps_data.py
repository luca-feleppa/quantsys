# The merge writes into data that cannot be collected again: whatever the overlap, no row
# may be lost, and one broken file must not stop or corrupt the others.
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

_s = importlib.util.spec_from_file_location("merge_vps_data", Path(__file__).resolve().parents[1] / "scripts" / "vps" / "merge_vps_data.py")
M = importlib.util.module_from_spec(_s)
_s.loader.exec_module(M)
T0 = pd.Timestamp("2026-12-01", tz="UTC")
K = ["timestamp", "symbol"]


def frame(ids, side, unit="us"):
    t = pd.DatetimeIndex([T0 + pd.Timedelta(seconds=int(i)) for i in ids], tz="UTC").as_unit(unit)
    return pd.DataFrame({"timestamp": t, "symbol": "B", "v": [f"{side}{j}" for j in range(len(ids))]})


def rows(d):
    return [(t.value, v) for t, v in zip(d["timestamp"].dt.as_unit("ns"), d["v"])]


@pytest.mark.parametrize("seed", range(40))
def test_no_row_is_ever_lost(tmp_path, seed):
    rng = np.random.default_rng(seed)
    home = frame(np.sort(rng.integers(0, 12, rng.integers(0, 15))), "h", "ns")    # duplicates included
    server = frame(rng.permutation(20)[:rng.integers(1, 20)], "s")
    home.to_parquet(tmp_path / "home.parquet")
    server.to_parquet(tmp_path / "server.parquet")
    M.merge_one(tmp_path / "server.parquet", tmp_path / "home.parquet", K, "timestamp")
    out = pd.read_parquet(tmp_path / "home.parquet")
    at_home = {t for t, _ in rows(home)}
    want = rows(home) + [r for r in rows(server) if r[0] not in at_home]
    assert sorted(rows(out)) == sorted(want) and out["timestamp"].is_monotonic_increasing
    before = (tmp_path / "home.parquet").stat().st_mtime_ns
    M.merge_one(tmp_path / "server.parquet", tmp_path / "home.parquet", K, "timestamp")
    assert (tmp_path / "home.parquet").stat().st_mtime_ns == before               # nothing new, nothing written


def test_duplicates_at_home_do_not_hide_new_rows(tmp_path):
    x = frame(range(12), "s")
    pd.concat([x[:10], x[:2]]).to_parquet(tmp_path / "home.parquet")
    x.to_parquet(tmp_path / "server.parquet")
    assert M.merge_one(tmp_path / "server.parquet", tmp_path / "home.parquet", K, "timestamp") == (12, 14)


def test_dvol_hour_merged_while_in_progress_is_completed_later(tmp_path):
    frame([0, 1], "partial").to_parquet(tmp_path / "dvol.parquet")
    (tmp_path / "iv").mkdir()
    server = frame([1, 2], "final")
    server.to_parquet(tmp_path / "iv" / "dvol.parquet")
    M.merge_all([(tmp_path / "iv" / "dvol.parquet", tmp_path / "dvol.parquet", ["timestamp"], "timestamp")], [],
                tmp_path / "vs", tmp_path / "vc", [])
    assert list(pd.read_parquet(tmp_path / "dvol.parquet")["v"]) == ["partial0", "final0", "final1"]


def read(p):
    return [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines()]


def jsonl(p, recs):
    p.write_text("".join(json.dumps(r) + "\n" for r in recs), encoding="utf-8")


def test_jsonl_takes_the_server_version_and_keeps_every_event(tmp_path):
    h, s = tmp_path / "h.jsonl", tmp_path / "s.jsonl"
    jsonl(h, [{"ts": "1", "v": 1}, {"ts": "2", "e": "a"}, {"ts": "2", "e": "b"}, {"ts": "3", "only": "home"}])
    jsonl(s, [{"ts": "1", "v": 2}, {"ts": "2", "e": "a"}, {"ts": "4", "e": "x"}, {"ts": "4", "e": "y"}])
    M.merge_jsonl(s, h, ("ts",))
    assert read(h) == [{"ts": "1", "v": 2}, {"ts": "2", "e": "a"}, {"ts": "2", "e": "b"},
                               {"ts": "3", "only": "home"}, {"ts": "4", "e": "x"}, {"ts": "4", "e": "y"}]


@pytest.mark.parametrize("seed", range(20))
def test_no_jsonl_event_is_ever_lost(tmp_path, seed):
    rng = np.random.default_rng(seed)
    pool = [{"ts": str(i // 3), "e": i} for i in range(30)]                       # three events per second
    h, s = ([pool[i] for i in sorted(rng.permutation(30)[:n])] for n in rng.integers(1, 30, 2))
    jsonl(tmp_path / "h", h)
    jsonl(tmp_path / "s", s)
    M.merge_jsonl(tmp_path / "s", tmp_path / "h", ("ts",))
    out = [r["e"] for r in read(tmp_path / "h")]
    assert {r["e"] for r in s} <= set(out) and len(out) == len(set(out))
    count = lambda q, k: sum(r["ts"] == k for r in q)                             # noqa: E731
    lost = [r for r in h if r["e"] not in out]
    # only a server that holds at least as many events for that second replaces home's.
    assert all(count(s, r["ts"]) >= count(h, r["ts"]) for r in lost)


def test_one_corrupt_home_file_is_left_alone_and_the_others_are_merged(tmp_path, monkeypatch):
    st, home = tmp_path / "st", tmp_path / "home"
    for r in (st, home):
        (r / "book").mkdir(parents=True)
        (r / "vp").mkdir()
    for n in ("a", "b", "c"):
        frame(range(4), "s").to_parquet(st / "book" / f"{n}.parquet")
    frame(range(2), "s").to_parquet(home / "book" / "a.parquet")
    (home / "book" / "b.parquet").write_bytes(b"broken")
    jsonl(st / "vp" / "t.jsonl", [{"ts": "1"}])
    (home / "vp" / "t.jsonl").write_text('{"ts": "0"}\n{"ts"', encoding="utf-8")
    monkeypatch.setattr(M, "STAGING", st)
    monkeypatch.setattr(M, "SINGLE_FILES", [])
    monkeypatch.setattr(M, "DAILY_DIRS", [(st / "book", home / "book", K, "timestamp")])
    monkeypatch.setattr(M, "VP_STAGING", st / "vp")
    monkeypatch.setattr(M, "VP_CANON", home / "vp")
    monkeypatch.setattr(M, "VP_JSONL", [("t.jsonl", ("ts",))])
    monkeypatch.setattr("sys.argv", ["merge"])
    assert M.main() == 1
    assert len(pd.read_parquet(home / "book" / "a.parquet")) == len(pd.read_parquet(home / "book" / "c.parquet")) == 4
    assert (home / "book" / "b.parquet").read_bytes() == b"broken" and (home / "vp" / "t.jsonl").read_text().endswith('{"ts"')
    assert (st / "book" / "b.parquet").exists()                                   # staging kept
