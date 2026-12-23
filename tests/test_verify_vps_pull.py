# The check that comes before deleting the server must fail on every kind of loss.
import importlib.util
import sys
from pathlib import Path

import pandas as pd
import pytest

VPS = Path(__file__).resolve().parents[1] / "scripts" / "vps"
sys.path.insert(0, str(VPS))
_s = importlib.util.spec_from_file_location("verify_vps_pull", VPS / "verify_vps_pull.py")
V = importlib.util.module_from_spec(_s)
_s.loader.exec_module(V)
DAY = "l2_20261201.parquet"


@pytest.fixture
def world(tmp_path):
    st, home = tmp_path / "staging", tmp_path / "home"
    x = pd.DataFrame({"timestamp": pd.date_range("2026-12-01", periods=5, freq="s", tz="UTC"), "symbol": "BTCUSDT", "v": range(5)})
    f = pd.DataFrame({"candle_ts": pd.date_range("2026-12-01", periods=3, freq="h", tz="UTC")})
    for r in (st, home):
        (r / "book").mkdir(parents=True)
        (r / "vol_paper").mkdir()
        x.to_parquet(r / "book" / DAY)
        f.to_parquet(r / "vol_paper" / "forecasts.parquet")
        (r / "vol_paper" / "trades.jsonl").write_text('{"entry_ts": "a", "settled_ts": "b"}\n', encoding="utf-8")
    (st / "manifest.txt").write_text(f"{(st / 'book' / DAY).stat().st_size} /srv/data/book/{DAY}\n", encoding="utf-8")

    def run(single=()):
        return V.verify(st, list(single), [(st / "book", home / "book", ["timestamp", "symbol"], "timestamp")],
                        (st / "vol_paper", home / "vol_paper", [("trades.jsonl", ("entry_ts", "settled_ts"))]))
    return st, home, x, run


def test_complete_copy_passes_even_if_home_has_more(world):
    _, home, x, run = world
    pd.concat([x, x.assign(timestamp=x["timestamp"] + pd.Timedelta("1min"))]).to_parquet(home / "book" / DAY)
    assert run() == []


def test_one_missing_row_is_seen(world):
    _, home, x, run = world
    x.iloc[1:].to_parquet(home / "book" / DAY)
    assert run() == [f"{DAY}: 1 of 5 rows are not at home"]


def test_missing_home_file_and_missing_trade_are_seen(world):
    _, home, _, run = world
    (home / "book" / DAY).rename(home / "book" / "elsewhere.parquet")
    (home / "vol_paper" / "trades.jsonl").write_text("", encoding="utf-8")
    assert len(run()) == 2


def test_file_never_arrived_or_cut_short_is_seen(world):
    st, home, _, run = world
    with open(st / "manifest.txt", "a", encoding="utf-8") as f:
        f.write("10 /srv/data/book/l2_20261202.parquet\n")
    assert run() == ["book/l2_20261202.parquet: not arrived or different size"]
    assert "iv.parquet: not arrived" in run([(st / "iv.parquet", home / "iv.parquet", ["timestamp"], "timestamp")])


def test_no_manifest_or_empty_manifest_is_not_a_pass(world):
    st, _, _, run = world
    (st / "manifest.txt").write_text("", encoding="utf-8")
    assert run() == ["the server listed no file"]
    (st / "manifest.txt").rename(st / "old.txt")
    assert len(run()) == 1
