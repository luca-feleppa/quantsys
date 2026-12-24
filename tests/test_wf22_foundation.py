import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

_p = Path(__file__).resolve().parents[1] / "scripts" / "vol" / "wf22_foundation.py"
_s = importlib.util.spec_from_file_location("wf22_foundation", _p)
W = importlib.util.module_from_spec(_s)
_s.loader.exec_module(W)

ORIGIN = pd.Timestamp("2022-04-01")
LEVELS = np.array([0.001, 0.1, 0.5, 0.9, 0.999])


@pytest.fixture(scope="module")
def frame() -> pd.DataFrame:
    t, rng = pd.date_range("2021-01-01", "2022-07-31 23:00", freq="h"), np.random.default_rng(0)
    d = pd.DataFrame(rng.normal(size=(len(t), len(W.COLUMNS))), index=t, columns=list(W.COLUMNS))
    return d.assign(y=rng.normal(-8, 1, len(t)), wls=-8.0, wls_lag=rng.normal(-8, 0.5, len(t)), on_floor=False)


@pytest.fixture(scope="module")
def candles() -> pd.DataFrame:
    t, rng = pd.date_range("2021-01-01", periods=4000, freq="h", tz="UTC"), np.random.default_rng(1)
    raw = pd.DataFrame({"open_time": t, "close": 100 * np.exp(np.cumsum(rng.normal(0, 0.01, len(t))))})
    return raw.drop(index=[3000, 3001]).reset_index(drop=True)


# Stand-ins that depend on every value they receive.
def fake_tabular(x, y, z, phase):
    return (z.sum(axis=1) * 1e-3 + (x.sum() + y.sum()) * 1e-3)[:, None] + LEVELS + phase * 1e-3


def fake_series(h):
    return np.nansum(h, axis=1)[:, None] * LEVELS, LEVELS


def test_choices_fixed_before_any_reading():
    assert len(W.COLUMNS) == len(set(W.COLUMNS)) == 57
    assert not any(c.startswith("spread_proxy") for c in W.COLUMNS)     # raw units, not stationary
    assert (W.STEP, W.VIEWS, W.CONTEXT_H, W.CORRECTION_M) == (5, 2, 2048, 12)


def test_tabicl_ignores_targets_not_realized_and_later_rows(frame):
    a = W.tabicl_quarter(frame, ORIGIN, fake_tabular)
    late = frame.copy()
    late.loc[late.index > ORIGIN - pd.Timedelta(hours=31), "y"] = 99.0
    late.loc[late.index >= ORIGIN + pd.DateOffset(months=3), [*W.COLUMNS, "y", "wls_lag"]] = 99.0
    pd.testing.assert_series_equal(a, W.tabicl_quarter(late, ORIGIN, fake_tabular))
    last = frame.copy()
    last.loc[ORIGIN - pd.Timedelta(hours=31), "y"] = 99.0               # the last realized one does count
    assert not np.allclose(a, W.tabicl_quarter(last, ORIGIN, fake_tabular))


def test_tabicl_covers_the_evaluation_rows(frame):
    assert W.tabicl_quarter(frame, ORIGIN, fake_tabular).index.equals(W.J.eval_rows(frame, ORIGIN))


def test_phases_split_the_training_rows_and_meet_every_hour_of_the_week(frame):
    parts = [W.context_rows(frame, ORIGIN, k) for k in range(W.STEP)]
    assert parts[0].append(parts[1:]).sort_values().equals(W.J.train_rows(frame, ORIGIN))
    assert all(len(set(p.dayofweek * 24 + p.hour)) == 168 for p in parts)


def test_chronos_reads_nothing_from_bar_t_on(candles):
    t = pd.date_range("2021-05-01", periods=200, freq="h")
    full = W.chronos_raw(W.squared_returns(candles), t, fake_series)
    assert full.index.equals(t)
    cut = candles.copy()
    cut.loc[cut["open_time"] >= t[-1].tz_localize("UTC"), "close"] = 1e6
    pd.testing.assert_series_equal(full, W.chronos_raw(W.squared_returns(cut), t, fake_series))
    cut.loc[cut["open_time"] == t[-1].tz_localize("UTC") - pd.Timedelta(hours=1), "close"] = 1e6
    assert not np.isclose(full.iloc[-1], W.chronos_raw(W.squared_returns(cut), t, fake_series).iloc[-1])


def test_history_ends_one_bar_before_the_label_and_keeps_missing_bars(candles):
    r2 = W.squared_returns(candles)
    t = pd.DatetimeIndex(["2021-05-06 03:00"])
    h = W.histories(r2, t)[0]
    assert len(h) == W.CONTEXT_H and h[-1] == np.float32(r2[t[0] - pd.Timedelta(hours=1)])
    assert int(np.isnan(h).sum()) == 2


def test_mean_of_a_quantile_forecast():
    u = np.concatenate([[0.001, 0.005], np.arange(0.01, 0.995, 0.01), [0.995, 0.999]])
    assert W.mean_of(u[None], u)[0] == pytest.approx(0.5, abs=1e-5)
    assert W.mean_of(-np.log(1 - u)[None], u)[0] == pytest.approx(1.0, abs=5e-3)


def test_level_correction_uses_only_realized_labels():
    t = pd.date_range("2021-01-01", "2022-06-30 23:00", freq="h")
    raw = pd.Series(np.random.default_rng(2).normal(size=len(t)), index=t)
    y, o = raw + np.log(2.0), pd.DatetimeIndex(["2022-01-01", "2022-04-01"])
    f = W.corrected(raw, y, o)
    assert f.index.equals(t[t >= o[0]])
    np.testing.assert_allclose(f, raw[f.index] + np.log(2.0))           # a constant level error is removed exactly
    y[y.index > o[1] - pd.Timedelta(hours=31)] = 50.0
    pd.testing.assert_series_equal(f, W.corrected(raw, y, o))


# ---- with the real weights, only where the separate environment and the downloaded files exist ---------------

def _real(name: str, make):
    pytest.importorskip("tabicl" if name == "tabicl" else "chronos")
    try:
        W.weights(name)
    except Exception:                                                   # noqa: BLE001
        pytest.skip(f"{name}: weights not downloaded")
    import torch
    return make("cuda" if torch.cuda.is_available() else "cpu")


def test_chronos_forecast_does_not_depend_on_its_batch():
    q, rng = _real("chronos", W.chronos_model), np.random.default_rng(3)
    h = rng.standard_t(4, size=(6, W.CONTEXT_H)).astype(np.float32) ** 2
    alone, among = q(h[:1])[0][0], q(np.concatenate([h[:1], 1e3 * h[1:]]))[0][0]
    np.testing.assert_allclose(alone, among, rtol=1e-3, atol=1e-3 * alone.max())


def test_tabicl_forecast_does_not_depend_on_the_other_test_rows():
    q, rng = _real("tabicl", W.tabicl_model), np.random.default_rng(4)
    x, z = rng.normal(size=(400, 10)), rng.normal(size=(20, 10))
    y = x[:, 0] + rng.normal(size=400)
    np.testing.assert_allclose(q(x, y, z[:3], 0), q(x, y, np.concatenate([z[:3], 50 * z[3:]]), 0)[:3], atol=2e-3)
