# HV1 (pre-reg 2026-12-22): frozen constants, regressions and seasonality blind to the output period.
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts/research"))
_s = importlib.util.spec_from_file_location("hv1_judge", ROOT / "scripts/research/hv1_judge.py")
J = importlib.util.module_from_spec(_s)
_s.loader.exec_module(J)


def test_preregistered_constants():
    assert (J.SCREEN_T, J.ALPHA, J.M_FAMILY, J.ADOPT, J.MIN_N) == (-1.645, 0.05, 2, 0.95, 2000)
    assert J.SPLIT["test"] == ("2025-01-01", "2026-10-22")


def _x(n=4000):
    g = np.random.default_rng(0)
    i = pd.date_range("2023-01-01", periods=n, freq="4h")
    return pd.DataFrame(g.normal(-9, 1, (n, 3 + len(J.HARX))), columns=["y", "har", "hmm", *J.HARX], index=i)


def test_forecasts_do_not_depend_on_targets_of_the_output_period():
    a, b = _x(), _x()
    b.loc[b.index >= "2024-01-01", "y"] += 7
    fa, fb = J.forecasts(a, "2024-01-01", "2024-06-01")[0], J.forecasts(b, "2024-01-01", "2024-06-01")[0]
    pd.testing.assert_frame_equal(fa, fb)
    assert fa.index[-1] + pd.Timedelta(minutes=242) <= pd.Timestamp("2024-06-01")


def test_seasonal_mean_excludes_the_current_slot():
    y = _x(600)["y"]
    h, w = y.index.hour, y.index.dayofweek >= 5
    z = y.copy()
    z.iloc[400] += 50
    d = (J.seasonal(z, h, w) - J.seasonal(y, h, w)).fillna(0)
    assert (d.iloc[:401] == 0).all() and d.iloc[401:].max() > 0
