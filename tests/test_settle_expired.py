# The last settlement must equal 04b's own, touch nothing else, and be unable to trade.
import importlib.util
import json
import sys
import time
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("settle_expired", ROOT / "scripts" / "vps" / "settle_expired.py")
S = importlib.util.module_from_spec(_s)
_s.loader.exec_module(S)
sys.path.insert(0, str(ROOT))
M = S.load_04b(ROOT)


class Venue:
    def __init__(self, price):
        self.price, self.orders = price, 0

    def delivery_price(self, _):
        return self.price

    def delivery_skipped(self, _):
        return False

    def market_order(self, *_):
        self.orders += 1


@pytest.fixture
def book(tmp_path, monkeypatch):
    monkeypatch.setattr(M, "POSITION_PATH", tmp_path / "position.json")
    monkeypatch.setattr(M, "TRADES_PATH", tmp_path / "trades.jsonl")

    def put(hours):
        M.save_position({"entry_ts": "x", "side": -1, "expiry_ms": int((time.time() + 3600 * hours) * 1000), "strike": 100.0,
                         "call": "C", "put": "P", "amount": 1.0, "prem_call": 0.02, "prem_put": 0.02, "fee_btc": 0.0006})
    return tmp_path, put


def test_expired_position_is_settled_once(book):
    d, put = book
    put(-1)
    v = Venue(102.0)
    assert S.settle(M, v) == 0 and S.settle(M, v) == 0
    rows = [json.loads(x) for x in (d / "trades.jsonl").read_text(encoding="utf-8").splitlines()]
    assert len(rows) == 1 and v.orders == 0 and not (d / "position.json").exists()
    assert rows[0]["pnl_btc"] == pytest.approx(-(2.0 / 102.0 - 0.04) - 0.0006)


@pytest.mark.parametrize("hours, price", [(1, 102.0), (-1, None)])
def test_live_or_unpriced_position_is_left_alone(book, hours, price):
    d, put = book
    put(hours)
    before = (d / "position.json").read_text(encoding="utf-8")
    assert S.settle(M, Venue(price)) == 1
    assert (d / "position.json").read_text(encoding="utf-8") == before and not (d / "trades.jsonl").exists()


def test_the_venue_it_uses_cannot_send_orders():
    assert not hasattr(S.DeliveryOnly(Venue(1.0)), "market_order")
