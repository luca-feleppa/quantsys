# PHASE1 monitor: the trades exported are those of the engine, and nothing from 2023 on can be written.
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).parents[1] / "scripts" / "research"))
import phase1_engine as E  # noqa: E402
import phase1_monitor as M  # noqa: E402


@pytest.fixture(scope="module", params=[0, 1])
def market(request):
    g, n, m = np.random.default_rng(request.param), 4000, 40
    o = 100 * np.exp(np.cumsum(g.normal(0, .01, n)))
    o[500:560] = o[500]                                                 # prices that do not move: the side must still be known
    ret = np.zeros(n)
    ret[:-2] = o[2:] / o[1:-1] - 1
    sig = np.cumsum(g.normal(0, .3, (3, n)), 1) % 4 - 2                 # rough signals in [-2, 2], with holes
    sig[:, g.random(n) < .02] = np.nan
    gate = np.ones((3, 3, n), np.bool_)
    gate[1:] = g.random((2, 3, n)) < .7
    ci = np.stack([g.integers(3, size=m), g.integers(3, size=m), g.integers(3, size=m), np.where(np.arange(m) % 2, 1, -1), g.choice((3, 12, 24), m), g.integers(2, size=m)], 1)
    cf = np.stack([g.uniform(0, 1.5, m), g.uniform(-.5, .3, m), g.choice((1., 2., 99.), m)], 1)
    return o, ret, (sig, gate, g.uniform(.005, .02, n)), ci.astype(np.int64), cf


@pytest.mark.parametrize("cost,carry", [(0., 0.), (7e-4, 0.), (3e-4, 1e-5)])
def test_trades_add_up_to_the_engine(market, cost, carry):
    o, ret, (sig, gate, vol), ci, cf = market
    n = len(ret)
    T, net, gross = M.trades(sig, gate, vol, ret, ret, ci, cf, cost, carry, .002)
    day = np.arange(n) // 24                                            # the engine as the gate calls it, with real days
    R, turn = E.run(sig, gate, vol, ret, day, np.array([0, n]), ci, cf, cost, carry, .002, day[-1] + 1)
    assert sum(len(t["a"]) for t in T) > 1000
    for r, t in enumerate(T):
        assert abs(t["net"].sum() - R[r].sum()) < 1e-9
        assert np.allclose(np.bincount(day, net[r]), R[r], atol=1e-12)
        shut = t["b"] + 2 < n - 1                                       # a trade still open at the end has not paid its exit
        assert abs((t["size"] * (1 + shut)).sum() - turn[r]) < 1e-9
        for a, b, side, size, v, paid in zip(*(t[c] for c in ("a", "b", "side", "size", "net")), 1 + shut):  # from the prices alone
            x = o[a + 1:b + 3]
            assert abs(side * size * (x[1:] / x[:-1] - 1).sum() - size * (cost * paid + carry * (b - a + 1)) - v) < 1e-9
        assert abs(gross[r].sum() - E.run(sig, gate, vol, ret, day, np.array([0, n]), ci[r:r + 1], cf[r:r + 1], 0., 0., .002, day[-1] + 1)[0].sum()) < 1e-9


def test_trades_never_overlap_and_take_the_side_of_the_signal(market):
    _, ret, (sig, gate, vol), ci, cf = market
    T, _, _ = M.trades(sig, gate, vol, ret, ret, ci, cf, 0., 0., .002)
    for r, t in enumerate(T):
        a, b = t["a"] + 1, t["b"] + 2                                   # bars of entry and exit
        assert (b > a).all() and (a[1:] > b[:-1]).all()
        assert (t["side"] == np.sign(ci[r, 3] * sig[ci[r, 0], t["a"]])).all()
        assert (t["b"] - t["a"] + 1 <= ci[r, 4]).all() and (t["size"] > 0).all()


def test_nothing_from_2023_on():
    ok = pd.date_range("2022-12-31 20:00", periods=4, freq="h", tz="UTC")
    assert M.only_dev(ok)[-1] == 1672527600
    with pytest.raises(ValueError):
        M.only_dev(ok.append(pd.DatetimeIndex(["2023-01-01"], tz="UTC")))


def test_other_end_dates_are_refused(monkeypatch, tmp_path):
    monkeypatch.setattr(M, "DEST", tmp_path / "out")
    for argv in (["crypto", "--end", "2024-01-01"], ["nothing"]):
        monkeypatch.setattr(sys, "argv", ["phase1_monitor.py", *argv])
        with pytest.raises(SystemExit) as e:
            M.main()
        assert e.value.code == 2
    assert not (tmp_path / "out").exists()


def test_arrays_and_index_survive_the_round_trip(monkeypatch, tmp_path):
    x = np.array([1, -2, 70000])
    assert (M.unb64(M.b64(x, "i4"), "i4") == x).all() and M.unb64(M.b64([1.5], "f4"), "f4")[0] == 1.5
    monkeypatch.setattr(M, "DEST", tmp_path)
    for k in ("fx", "crypto"):                                          # exporting one group keeps the others, in a fixed order
        (tmp_path / f"g_{k}.json").write_text(json.dumps({"id": k}), encoding="utf-8")
        M.index()
    s = (tmp_path / "index.js").read_text(encoding="utf-8")
    assert [g["id"] for g in json.loads(s[len("window.MON = "):-2])["groups"]] == ["crypto", "fx"]
