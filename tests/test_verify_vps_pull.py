# The check that comes before deleting the server must fail on every kind of loss.
import importlib.util
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pytest

VPS = Path(__file__).resolve().parents[1] / "scripts" / "vps"
sys.path.insert(0, str(VPS))
_s = importlib.util.spec_from_file_location("verify_vps_pull", VPS / "verify_vps_pull.py")
V = importlib.util.module_from_spec(_s)
_s.loader.exec_module(V)
DAY = "l2_20261201.parquet"
NOW = datetime(2027, 1, 12, 12, tzinfo=timezone.utc)
JSONL = [("trades.jsonl", ("entry_ts", "settled_ts")), ("exec_diag.jsonl", ("ts",))]


def write_manifest(st, listed=NOW, state="inactive", skip=(), extra=()):
    files = [p for p in sorted(st.rglob("*")) if p.is_file() and p.name not in {"manifest.txt", *skip}]
    lines = [f"#listed {listed.isoformat()}", f"#unit quantsys-iv.service {state}"]
    lines += [f"{p.stat().st_size} /srv/x/{p.relative_to(st).as_posix()}" for p in files]
    (st / "manifest.txt").write_text("\n".join([*lines, *extra]) + "\n", encoding="utf-8")


@pytest.fixture
def world(tmp_path):
    st, home = tmp_path / "staging", tmp_path / "home"
    x = pd.DataFrame({"timestamp": pd.date_range("2026-12-01", periods=5, freq="s", tz="UTC"), "symbol": "BTCUSDT",
                      "v": [0.5, 1.5, np.nan, 3.5, 4.5], "n": range(5), "px": [np.arange(3.0) + i for i in range(5)]})
    f = pd.DataFrame({"candle_ts": pd.date_range("2026-12-01", periods=3, freq="h", tz="UTC"), "y": [1.0, 2.0, 3.0]})
    for r in (st, home):
        for d in ("book", "vol_paper", "iv"):
            (r / d).mkdir(parents=True)
        x.to_parquet(r / "book" / DAY)
        x[["timestamp", "v"]].to_parquet(r / "iv" / "dvol.parquet")
        f.to_parquet(r / "vol_paper" / "forecasts.parquet")
        (r / "vol_paper" / "trades.jsonl").write_text('{"entry_ts": "a", "settled_ts": "b", "pnl": NaN}\n', encoding="utf-8")
        (r / "vol_paper" / "exec_diag.jsonl").write_text('{"ts": "1", "v": 1}\n', encoding="utf-8")
    write_manifest(st)

    def run(**kw):
        return V.verify(st, [(st / "iv" / "dvol.parquet", home / "iv" / "dvol.parquet", ["timestamp"], "timestamp")],
                        [(st / "book", home / "book", ["timestamp", "symbol"], "timestamp")],
                        (st / "vol_paper", home / "vol_paper", JSONL), ["position.json", "hedge_state.json"], now=NOW, **kw)
    return st, home, x, run


def test_complete_copy_passes_even_if_home_has_more(world):
    _, home, x, run = world
    more = pd.concat([x, x.assign(timestamp=x["timestamp"] + pd.Timedelta("1min"))])
    more.assign(only_home=1).to_parquet(home / "book" / DAY)
    assert run() == []


def test_same_values_in_another_form_are_equal(world):
    _, home, x, run = world
    y = x.assign(timestamp=x["timestamp"].dt.as_unit("ns"), n=x["n"].astype(float))
    pd.concat([y, y.iloc[:2]])[["px", "n", "v", "symbol", "timestamp"]].iloc[::-1].to_parquet(home / "book" / DAY)
    assert run() == []


def test_missing_rows_and_files_are_seen(world):
    _, home, x, run = world
    x.iloc[1:].to_parquet(home / "book" / DAY)
    (home / "vol_paper" / "trades.jsonl").write_text("", encoding="utf-8")
    assert run() == [f"book/{DAY}: 1 of 5 rows are not at home", "vol_paper/trades.jsonl: 1 of 1 rows are not at home"]
    (home / "book" / DAY).rename(home / "book" / "elsewhere.parquet")
    assert f"book/{DAY}: 5 of 5 rows are not at home" in run()


@pytest.mark.parametrize("damage", [lambda x: x.assign(v=np.nan), lambda x: x[["timestamp", "symbol"]],
                                    lambda x: x.assign(px=[p + 1 for p in x["px"]])])
def test_right_keys_with_lost_values_are_seen_apart_from_missing_rows(world, damage):
    _, home, x, run = world
    damage(x).to_parquet(home / "book" / DAY)
    p = run()
    assert "differ" in p[0] and "not at home" not in p[0] and "archive" in p[1]


def test_destroyed_bytes_at_home_are_seen(world):
    _, home, _, run = world
    p = home / "book" / DAY
    m = pq.ParquetFile(p).metadata.row_group(0).column(2)
    b, o = bytearray(p.read_bytes()), m.dictionary_page_offset or m.data_page_offset
    for i in range(o, o + m.total_compressed_size):
        b[i] ^= 0x5A
    p.write_bytes(bytes(b))
    assert len(run()) >= 1


def test_events_collapsed_or_changed_in_a_jsonl_are_seen(world):
    st, home, _, run = world
    d = st / "vol_paper" / "exec_diag.jsonl"
    d.write_text('{"ts": "1", "v": 1}\n{"v": 1, "ts": "1"}\n', encoding="utf-8")        # two equal events
    write_manifest(st)
    assert "1 of 2 rows are at home with other values" in run()[0]
    d.write_text('{"ts": "1", "v": 2}\n', encoding="utf-8")
    write_manifest(st)
    assert "1 of 1 rows are at home with other values" in run()[0]


@pytest.mark.parametrize("name", ["vol_paper/trades.jsonl", "vol_paper/exec_diag.jsonl", "iv/dvol.parquet", f"book/{DAY}"])
def test_listed_file_that_never_arrived_is_seen(world, name):
    st, _, _, run = world
    (st / name).rename(st / "lost")
    assert any(name in p and "not downloaded" in p and "-Days 400 -NoMerge" in p for p in run())


def test_stale_staging_copy_or_file_still_growing_is_seen(world):
    st, _, _, run = world
    with open(st / "vol_paper" / "exec_diag.jsonl", "a", encoding="utf-8") as f:
        f.write('{"ts": "1", "v": 1}\n')
    write_manifest(st)
    (st / "vol_paper" / "exec_diag.jsonl").write_text('{"ts": "1", "v": 1}\n', encoding="utf-8")
    assert len(run()) == 1 and "still being written" in run()[0]


def test_a_list_that_is_old_short_or_from_a_running_server_is_not_a_pass(world):
    st, _, _, run = world
    write_manifest(st, listed=NOW - timedelta(days=3))
    assert "72 h old" in run()[0]
    write_manifest(st, state="activating")
    assert "quantsys-iv.service is activating" in run()[0]
    write_manifest(st, skip=["exec_diag.jsonl"])
    assert run() == ["vol_paper/exec_diag.jsonl: not in the server's list"]
    write_manifest(st, extra=["10 /srv/x/book/l2_20260701.parquet"])
    assert "l2_20260701" in run()[0]
    (st / "manifest.txt").write_text(f"{(st / 'book' / DAY).stat().st_size} /srv/x/book/{DAY}\n", encoding="utf-8")
    assert "without date" in run()[0]
    (st / "manifest.txt").rename(st / "old.txt")
    assert "no manifest" in run()[0]


def test_open_position_and_stale_mirror_are_seen(world):
    st, home, _, run = world
    (st / "vol_paper" / "position.json").write_text(json.dumps({"expiry_ms": 1}), encoding="utf-8")
    (st / "vol_paper" / "hedge_state.json").write_text("{}", encoding="utf-8")
    write_manifest(st)
    p = run()
    assert len(p) == 2 and "still open" in p[0] and "hedge_state.json" in p[1]


def test_unreadable_home_file_is_a_problem_not_a_crash(world):
    _, home, _, run = world
    (home / "book" / DAY).write_bytes(b"")
    (home / "vol_paper" / "exec_diag.jsonl").write_text('{"ts": "1"', encoding="utf-8")
    assert len(run()) == 2


# A second observation under the same key is accepted only if the server's own bytes are kept.
def test_differing_rows_pass_only_with_the_servers_file_archived(world, tmp_path):
    st, home, x, run = world
    x.assign(v=x["v"] + 1).to_parquet(home / "book" / DAY)
    copy = tmp_path / "arch" / "data" / "staging" / "book" / DAY
    assert any("differ" in p for p in run(archived=tmp_path / "arch"))
    copy.parent.mkdir(parents=True)
    copy.write_bytes((st / "book" / DAY).read_bytes())
    assert run(archived=tmp_path / "arch") == []
    copy.write_bytes((home / "book" / DAY).read_bytes())
    assert any("differ" in p for p in run(archived=tmp_path / "arch"))
    x.iloc[1:].to_parquet(home / "book" / DAY)                          # a missing row is never excused
    copy.write_bytes((st / "book" / DAY).read_bytes())
    assert run(archived=tmp_path / "arch") == [f"book/{DAY}: 1 of 5 rows are not at home"]
