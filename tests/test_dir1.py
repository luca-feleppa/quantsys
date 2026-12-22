# DIR1 (pre-reg 2026-12-22): frozen constants, inputs that never read the future, trade
# accounting, stage order.
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import torch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts" / "research"))
import dir1_features as DF  # noqa: E402
import dir1_judge as J  # noqa: E402
import dir1_models as DM  # noqa: E402


def test_preregistered_constants():
    assert DF.HORIZONS == (15, 30, 60) and (DF.TICK, DF.HMM_DAYS, DF.HMM_K, DF.ANCHOR_SKIP) == (15, 180, 3, 60)
    assert (J.COST, J.MAKER, J.TOP_Q, J.GATE_T, J.GATE_GROSS_BPS) == (10e-4, 4e-4, 0.95, 2.0, 4.0)
    assert (J.M_FAMILY, J.ALPHA, J.MIN_TRADES, J.NW_LAG, J.PLANT_IC, J.PLANT_SEED) == (21, 0.05, 200, 5, (0.13, 0.10, 0.07), 1)
    assert (J.VOL_TRAIN, J.VOL_TRADE, J.H_MIN) == (40e-4, 83e-4, 30)
    assert len(J.EVERY) == len(set(J.EVERY)) == J.M_FAMILY and DM.COST == J.COST and len(DM.SEEDS) == 5
    assert J.SPLIT["val"][2:] == ("2024-01-01", "2025-01-01") and J.SPLIT["test"][2:] == ("2025-01-01", "2026-10-22")


def _coins(n, seed=0):
    g, idx = np.random.default_rng(seed), pd.date_range("2021-03-01", periods=n, freq="min")
    out, common = {}, g.standard_t(4, n) * 4e-4
    for k, c in enumerate(DF.COINS):
        p = 100 * np.exp(np.cumsum(common + g.normal(0, 3e-4, n)))
        v = g.gamma(2, 5, n) + 0.1
        out[c] = pd.DataFrame({"open": p, "high": p * 1.0004, "low": p * 0.9996, "close": p, "volume": v, "quote_vol": v * p,
                               "trades": 10.0, "taker_buy_vol": v * g.uniform(0, 1, n), "taker_buy_quote_vol": v * p / 2}, idx)
    return out


@pytest.fixture()
def small(monkeypatch):
    monkeypatch.setattr(DF, "HMM_DAYS", 10)
    monkeypatch.setattr(DF, "macro", lambda t: pd.DataFrame(0.0, index=range(len(t)), columns=["vix", "spx_5d", "dxy_5d"]))
    return _coins(1440 * 105)


def test_inputs_do_not_change_when_the_future_is_cut(small):
    full = DF.build(small, start="2021-03-20")
    cut = pd.Timestamp("2021-06-10 13:45")                             # after a monthly refit, inside a Rome day
    part = DF.build({c: d[d.index < cut] for c, d in small.items()}, start="2021-03-20")
    assert part.index[-1] == cut
    cols = [c for c in full.columns if not c.startswith(("y_", "rvfut_"))]
    a, b = full.loc[part.index, cols], part[cols]
    assert b.iloc[-1].notna().all()
    np.testing.assert_allclose(a.values, b.values, rtol=1e-5, atol=1e-6)


def test_target_starts_one_minute_after_the_tick(small):
    f = DF.build(small, with_hmm=False, start="2021-03-20")
    c, t = np.log(small["BTCUSDT"]["close"]), f.index[500]
    # the bar labelled t closes at t+1min: entry there, exit h minutes later
    assert f.loc[t, "y_30"] == pytest.approx(c[t + pd.Timedelta(minutes=30)] - c[t])
    r2 = c.diff() ** 2
    w = r2[(r2.index > t) & (r2.index <= t + pd.Timedelta(minutes=30))]
    assert len(w) == 30 and np.exp(f.loc[t, "rvfut_30"]) == pytest.approx(w.sum(), rel=1e-5)


def test_rome_vwap_is_anchored_at_local_midnight(small):
    f, b = DF.build(small, with_hmm=False, start="2021-03-20"), small["BTCUSDT"]
    for t, start in (("2021-03-25 12:00", "2021-03-24 23:00"), ("2021-04-02 12:00", "2021-04-01 22:00")):  # before and after DST
        d = b[(b.index >= start) & (b.index < t)]
        lp = np.log(b["close"])
        rv = (lp.diff() ** 2)[d.index].sum()
        z = (lp[d.index[-1]] - np.log(d["quote_vol"].sum() / d["volume"].sum())) / np.sqrt(rv)
        assert f.loc[t, "vwap_rome_z"] == pytest.approx(z, rel=1e-6)
        assert f.loc[t, "vwap_rome_up1"] == float(z > 1)


def test_filter_bank_reads_only_the_past():
    net = DM.FilterBankGRU(3, 4).eval()
    x = torch.randn(2, DM.SEQ, 3)
    y = x.clone()
    y[:, 120:] = 9.0
    a, b = net.details(x), net.details(y)
    kept = net.at < 120
    assert torch.equal(a[:, kept], b[:, kept]) and not torch.equal(a[:, ~kept], b[:, ~kept])


def test_trade_accounting():
    idx = pd.date_range("2024-01-01", periods=96 * 30, freq="15min")
    ret = np.random.default_rng(0).normal(0, 1e-3, len(idx))
    pos = np.where(np.arange(len(idx)) % 7 == 0, np.sign(ret), 0)
    v = J.pnl(pos, ret, idx, 60)
    on = pos != 0
    assert v["trades"] == on.sum() and v["gross_bps"] == pytest.approx(np.abs(ret[on]).mean() * 1e4)
    assert v["net_ann"] == pytest.approx((np.abs(ret[on]) - 10e-4).sum() / 4 / 30 * 365)
    assert J.pnl(np.zeros(len(idx)), ret, idx, 60)["p"] == 1.0


def test_threshold_uses_the_holdout_and_the_forecast_vol():
    s = np.linspace(-1, 1, 1001)
    pos = J.model_position(s, np.array([0.99, 0.99, -0.99]), np.ones(1001), np.array([1.0, 0.5, 1.0]))
    assert pos.tolist() == [1, 0, -1]                                  # same score, low forecast vol: no trade


def test_holm_over_the_whole_family():
    p = {k: 1.0 for k in J.EVERY}
    assert not any(J.holm({**p, "M1_15": 0.0024}).values()) and J.holm({**p, "M1_15": 0.0023})["M1_15"]


def test_specialist_trades_always_and_only_in_high_volatility():
    n = 400
    g = np.random.default_rng(0)
    p = object.__new__(J.Panel)
    p.sig, z = g.uniform(20e-4, 150e-4, (n, 3)), g.normal(size=n)
    p.f, p.ret = pd.DataFrame({"vwap_rome_z": z}), -np.sign(z)[:, None] * p.sig   # pure reversal
    p.both, p.out = np.arange(300), np.arange(300, n)
    pos, s, note = J.specialist(p, "H3", 2)
    on = p.sig[p.out, 2] >= 83e-4
    assert note == "reversal" and np.array_equal(pos != 0, on) and np.array_equal(np.isfinite(s), on)
    assert np.array_equal(pos[on], -np.sign(z[p.out][on]))


def test_a_failed_control_blocks_only_the_rules_of_that_model():
    out = [k for k in J.EVERY if not J.usable(k, ["M1"])]
    assert out == ["M2_15", "M2_30", "M2_60", "M3_15", "M3_30", "M3_60", "H2_30", "H2_60"]


def test_stage_order(tmp_path, monkeypatch):
    monkeypatch.setattr(J, "OUT", tmp_path)

    def run(stage):
        monkeypatch.setattr("sys.argv", ["x", stage])
        J.main()
    with pytest.raises(SystemExit, match="run controls first"):
        run("val")
    J.report("controls").write_text(json.dumps({"verdict": "PARTIAL", "sound": ["M1"]}))
    J.report("val").write_text(json.dumps({"verdict": "FAIL", "advanced": []}))
    with pytest.raises(SystemExit, match="test is not read"):
        run("test")
    with pytest.raises(SystemExit, match="read once"):
        run("controls")
