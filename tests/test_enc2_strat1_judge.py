# Known-answer tests for the ENC2/STRAT1 judge: no future row may move a forecast or a
# rebuilt IV, trade signs must match the payoff, constants are the pre-registered ones.
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

_D = Path(__file__).resolve().parents[1] / "scripts" / "vol"


def _load(n):
    s = importlib.util.spec_from_file_location(n, _D / f"{n}.py")
    m = importlib.util.module_from_spec(s)
    sys.modules[n] = m
    s.loader.exec_module(m)
    return m


J, IV = _load("enc2_strat1_judge"), _load("iv30_from_trades")


def test_preregistered_constants():
    assert (J.VAL, J.TEST) == (("2025-01-23 21:00", "2025-10-21 00:00"), ("2025-10-21 02:00", "2026-06-16 00:00"))
    assert (J.MIN_COVERAGE, J.CONTROL_T, J.ALPHA, J.MATERIALITY) == (0.95, 3.0, 0.05, 0.95)
    assert (J.SLIP, J.FEE_LEG, J.FEE_CAP, J.EDGE, J.DEV_T, J.WARMUP_DAYS) == (0.07, 0.0003, 0.125, 0.23, 1.0, 60)
    assert len(J.FAMILY) == 5 and J.RESERVED_FROM == pd.Timestamp("2026-10-20", tz="UTC")
    assert (IV.WINDOW_H, IV.BAND, IV.MIN_TRADES, IV.TENOR) == (3, 0.01, 3, 30.0)


def _df(n=24 * 120, seed=0):
    r = np.random.default_rng(seed)
    x = pd.Series(r.normal(size=n)).rolling(24, min_periods=1).mean().values
    return pd.DataFrame({"y": -7 + 2 * x + r.normal(0, .1, n), "iv": x},
                        index=pd.date_range("2025-01-23", periods=n, freq="1h", tz="UTC"))


def test_expanding_forecast_ignores_everything_not_yet_realized():
    a = _df()
    t = a.index[24 * 90]
    b = a.copy()
    b.loc[b.index > t - pd.Timedelta(hours=J.H), "y"] = 99.0     # targets still open at t
    fa, fb = J.expanding(a, ["iv"]), J.expanding(b, ["iv"])
    pd.testing.assert_frame_equal(fa[fa.index <= t], fb[fb.index <= t])
    assert fa.index[0] >= a.index[0] + pd.Timedelta(days=54)
    assert np.corrcoef(fa["yhat"], a["y"].reindex(fa.index))[0, 1] > 0.9


def test_iv30_recovers_flat_vol_and_never_reads_later_trades():
    t0 = pd.Timestamp("2025-03-03 02:00", tz="UTC")
    ts = pd.date_range(t0 - pd.Timedelta(hours=2), periods=40, freq="5min")
    d = pd.DataFrame({"ts": ts, "exp": t0 + pd.Timedelta(hours=30), "m": 0.002, "iv": 50.0})
    d.loc[d["ts"] > t0, "iv"] = 300.0
    assert IV.build(d, pd.DatetimeIndex([t0]))["iv30"].iloc[0] == pytest.approx(50.0)
    assert np.isnan(IV.interp_iv(np.array([100.0]), np.array([50.0])))
    # total variance is linear between the two expiries
    assert IV.interp_iv(np.array([20.0, 40.0]), np.array([60.0, 40.0])) == pytest.approx(
        np.sqrt((.36 * 20 + .16 * 40) / 2 / 30) * 100)


def test_straddle_price_and_signal_side():
    p = J.black_straddle(np.array([100.0]), np.array([100.0]), np.array([0.03]))[0]
    assert p == pytest.approx(0.03 * np.sqrt(2 / np.pi), rel=1e-3)
    ix = pd.date_range("2025-05-01 02:00", periods=3, freq="1D", tz="UTC")
    tr = pd.DataFrame({"iv": 0.0, "short": 1.0, "long": -1.0}, index=ix)
    fc = pd.DataFrame({"yhat": [-0.5, 0.0, 0.5], "s2": 0.0}, index=ix)
    r = J.signal_pnl(tr, fc)
    assert list(r) == [1.0, -1.0] and list(r.index) == [ix[0], ix[2]]


def test_stage_is_refused_twice_and_test_needs_val_pass(tmp_path, monkeypatch):
    monkeypatch.setattr(J, "OUT", tmp_path)
    (tmp_path / "enc2_enc2-val.json").write_text('{"verdict": "FAIL"}')
    with pytest.raises(SystemExit, match="read once"):
        J.run("enc2-val", Path("x"))
    with pytest.raises(SystemExit, match="not authorized"):
        J.run("enc2-test", Path("x"))
