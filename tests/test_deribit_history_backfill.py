# Pagination must neither lose nor duplicate trades that share a timestamp across
# pages, and an empty or failing archive must never produce a "complete" day.
import importlib.util
from pathlib import Path

import pandas as pd
import pytest

_p = Path(__file__).resolve().parents[1] / "scripts" / "vol" / "deribit_history_backfill.py"
_s = importlib.util.spec_from_file_location("hist_backfill", _p)
H = importlib.util.module_from_spec(_s)
_s.loader.exec_module(H)
DAY = pd.Timestamp("2025-01-23", tz="UTC")
T0 = int(DAY.timestamp() * 1000)


def _archive(stamps, page):
    trades = [{"trade_id": str(i), "timestamp": T0 + s, "instrument_name": "BTC-24JAN25-1-C", "iv": 50.0}
              for i, s in enumerate(stamps)]

    class R:
        def __init__(self, p):
            m = [t for t in trades if p["start_timestamp"] <= t["timestamp"] <= p["end_timestamp"]]
            self.p = {"result": {"trades": m[:page], "has_more": len(m) > page}}

        def raise_for_status(self):
            pass

        def json(self):
            return self.p
    return lambda url, params, timeout: R(params)


def test_same_timestamp_across_pages_is_neither_lost_nor_duplicated():
    df = H.fetch_day(DAY, _archive([0, 1, 1, 1, 2, 3, 3], page=4))
    assert sorted(df["trade_id"]) == [str(i) for i in range(7)]


def test_no_progress_raises_instead_of_looping():
    with pytest.raises(RuntimeError, match="no progress"):
        H.fetch_day(DAY, _archive([0, 0, 0, 0], page=2))


def test_empty_day_is_not_written(tmp_path, monkeypatch):
    monkeypatch.setattr(H, "OUT", tmp_path)
    monkeypatch.setattr(H, "fetch_day", lambda d: pd.DataFrame(columns=H.COLS))
    assert H.run_day(DAY) == 0 and not list(tmp_path.iterdir())
