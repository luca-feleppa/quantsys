# TAB1 (pre-reg 2026-12-22): frozen constants, inputs that end on the label bar, no level columns.
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("tab1_judge", ROOT / "scripts/vol/tab1_judge.py")
J = importlib.util.module_from_spec(_s)
_s.loader.exec_module(J)


def test_preregistered_constants():
    assert (J.M_FAMILY, J.SCREEN, J.MATERIAL, J.ALPHA, J.EQUIV) == (3, 0.97, 0.95, 0.05, 1.02)
    assert (J.HOLD_M, J.EMBARGO_H, J.SEEDS, J.MAX_ITER, J.FIRST) == (12, 150, 5, 600, "2021-01-01")
    assert J.KW["min_samples_leaf"] == 500 and J.KW["learning_rate"] == 0.03


def test_variance_features_stop_at_the_label_bar():
    i = pd.date_range("2024-01-01", periods=900, freq="h")
    c = pd.Series(100 * np.exp(np.random.default_rng(0).normal(0, .01, 900).cumsum()), index=i)
    late = c.copy()
    late.iloc[801:] *= 2
    a, b = J.rv_features(c), J.rv_features(late)
    pd.testing.assert_frame_equal(a.iloc[:801], b.iloc[:801])
    assert (a.iloc[801] != b.iloc[801]).all()


def test_window_features_drop_levels_and_average_the_right_bars():
    X = np.arange(2 * 120 * 4, dtype=np.float32).reshape(2, 120, 4)
    f, cols = J.window_features(X, ["close", "log_ret", "vwap_dev", "hour_sin"], 3)
    assert cols == ["log_ret", "vwap_dev", "hour_sin", "log_ret_m24", "vwap_dev_m24", "log_ret_m120", "vwap_dev_m120"]
    assert np.allclose(f[0, 0], X[0, -1, 1]) and np.allclose(f[1, 3], X[1, -24:, 1].mean())


def test_gamma_fit_recovers_a_multiplicative_correction():
    g = np.random.default_rng(1)
    t = pd.date_range("2021-01-01", periods=26000, freq="h")
    X = g.normal(size=(len(t), 6)).astype(np.float32)
    truth = np.exp(0.5 * (X[:, 0] > 0))
    out = g.normal(size=(2000, 6)).astype(np.float32)
    p, it = J.fit_predict(X, truth * g.gamma(4, 1 / 4, len(t)), t, out, "gamma")
    assert 1 < it <= J.MAX_ITER and np.abs(np.log(p) - 0.5 * (out[:, 0] > 0)).mean() < 0.06
