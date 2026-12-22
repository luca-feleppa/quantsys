# Regression: on 2026-10-11 the testnet never published the delivery price and 04b
# waited 72 days on an expired position. Real client methods on a paged fake feed.
import importlib.util
import json
from pathlib import Path

import pandas as pd
import pytest

_p = Path(__file__).resolve().parents[1] / "scripts" / "04b_vol_paper.py"
_s = importlib.util.spec_from_file_location("vp_skip", _p)
vp = importlib.util.module_from_spec(_s)
_s.loader.exec_module(vp)

EXP = int(pd.Timestamp("2026-10-11 08:00", tz="UTC").timestamp() * 1000)


class Feed(vp.DeribitTestnet):
    def __init__(self, last, missing=()):
        days = pd.date_range(end=last, periods=60, freq="D")[::-1]
        self.rows = [{"date": f"{d:%Y-%m-%d}", "delivery_price": 80000.0 + d.day}
                     for d in days if f"{d:%Y-%m-%d}" not in missing]

    def get(self, path, params, private=False):
        o = params.get("offset", 0)
        return {"data": self.rows[o:o + params["count"]]}


@pytest.mark.parametrize("last,missing,price,skipped", [
    ("2026-10-11", (), 80011.0, False),                 # published on time
    ("2026-10-10", (), None, False),                    # not yet published: keep waiting
    ("2026-10-12", ("2026-10-11",), None, True),        # skipped, provable the day after
    ("2026-11-08", (), 80011.0, False),                 # published, beyond the first page
    ("2026-11-08", ("2026-10-11",), None, True),        # skipped, beyond the first page
])
def test_scan(last, missing, price, skipped):
    db = Feed(last, missing)
    assert (db.delivery_price(EXP), db.delivery_skipped(EXP)) == (price, skipped)


@pytest.fixture
def pos(tmp_path, monkeypatch):
    monkeypatch.setattr(vp, "TRADES_PATH", tmp_path / "t.jsonl")
    monkeypatch.setattr(vp, "POSITION_PATH", tmp_path / "p.json")
    d = {"side": 1, "strike": 82500.0, "expiry_ms": EXP, "amount": 1.0, "prem_call": 0.0055,
         "prem_put": 0.002, "fee_btc": 0.00055}
    vp.POSITION_PATH.write_text(json.dumps(d), encoding="utf-8")
    return d


def _rec():
    return json.loads(vp.TRADES_PATH.read_text(encoding="utf-8"))


def test_skipped_expiry_settles_on_mainnet_and_says_so(pos, monkeypatch):
    monkeypatch.setattr(vp, "mainnet_delivery_price", lambda ms: 82952.11)
    assert vp.maybe_settle(Feed("2026-10-12", ("2026-10-11",)), pos)
    r = _rec()
    assert r["delivery_source"] == "mainnet_fallback" and not vp.POSITION_PATH.exists()
    assert r["pnl_btc"] == pytest.approx(452.11 / 82952.11 - 0.0075 - 0.00055)


def test_published_expiry_never_touches_mainnet(pos, monkeypatch):
    monkeypatch.setattr(vp, "mainnet_delivery_price", lambda ms: pytest.fail("mainnet called"))
    assert vp.maybe_settle(Feed("2026-10-11"), pos) and "delivery_source" not in _rec()


def test_unpublished_or_unavailable_keeps_the_position(pos, monkeypatch):
    monkeypatch.setattr(vp, "mainnet_delivery_price", lambda ms: None)
    assert not vp.maybe_settle(Feed("2026-10-10"), pos)
    assert not vp.maybe_settle(Feed("2026-10-12", ("2026-10-11",)), pos)
    assert vp.POSITION_PATH.exists() and not vp.TRADES_PATH.exists()
