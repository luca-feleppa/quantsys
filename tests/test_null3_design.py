# NULL3: the vectorized test is the one of the judges, nesting and the null are what the plan says, the rules count right.
import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from quantsys.model.vol_metrics import cosine_test

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("null3_design", ROOT / "scripts" / "research" / "null3_design.py")
D = importlib.util.module_from_spec(_s)
_s.loader.exec_module(D)

PAR = {"b": [2.5e-4, 1.1, 0.3, 0.04], "nu": 3.0, "mean_r2": 6.8e-5, "week": [1.0] * 168, "load_steady": 1.2}


def test_cosine_se_is_the_one_of_the_judge():
    x = np.random.default_rng(0).normal(size=(3, 2500)).cumsum(axis=1)
    se = D.cosine_se(x, D.NUS)
    for i in range(3):
        for k, nu in enumerate(D.NUS):
            assert se[i, k] == pytest.approx(cosine_test(x[i], nu=nu)["se"], rel=1e-10)


# A shorter sample is the beginning of the longer one, and asking for more lengths does not move the others.
def test_lengths_are_nested_prefixes(monkeypatch):
    monkeypatch.setattr(D, "FIT_H", 3000)
    monkeypatch.setattr(D.N, "params", lambda: PAR)
    a = D.b_task((1, 59, (500, 900), [(4, 8)] * 2))
    b = D.b_task((1, 59, (900,), [(4, 8)]))
    assert a.shape == (len(D.HALF_LIVES), D.DRAWS, 2, 4)
    assert np.allclose(a[:, :, 1], b[:, :, 0])


# HAR-C is fitted on hours whose target ends before the first evaluated one.
def test_har_path_is_causal(monkeypatch):
    monkeypatch.setattr(D, "FIT_H", 3000)
    rv, h = D.har_path(np.random.default_rng(3), 400, PAR)
    real = D.N.simulate

    def later(*a, **k):
        s = real(*a, **k)
        s["r"][3050:] *= 5
        return s
    monkeypatch.setattr(D.N, "simulate", later)
    rv2, h2 = D.har_path(np.random.default_rng(3), 400, PAR)
    assert np.allclose(h[:50], h2[:50]) and np.allclose(rv[:20], rv2[:20]) and not np.allclose(h[60:], h2[60:])


# White noise: 5% of rejections under the null, 80% for a shift of 2.49 true standard errors when the variance is well known.
def test_size_and_power_on_white_noise():
    g = np.random.default_rng(4)
    d = g.normal(size=(4000, 1, 2, 1000))
    x = np.concatenate([d.mean(-1)[..., None], np.ones((4000, 1, 2, 1)), D.cosine_se(d, (8, 80))], axis=-1)
    c = D.b_cell(x, 80, 1)
    assert c["size"]["0.05"][0] == pytest.approx(0.05, abs=0.006)
    assert c["power"]["oracle80"][0] == pytest.approx(0.79, abs=0.025)
    assert D.b_cell(x, 8, 0)["power"]["oracle80"][0] < c["power"]["oracle80"][0]


def test_limit_stops_at_the_first_failure_and_ignores_720():
    size = lambda hl, n, nu: 0.20 if hl == 720 else 0.08 if nu == 24 else 0.05          # noqa: E731
    lim = D.limits({(hl, n, nu): {"size": {"0.05": [size(hl, n, nu), 0]}} for hl in D.HALF_LIVES for n in D.LENGTHS for nu in D.NUS})
    assert set(lim.values()) == {16}


def test_rule_never_passes_a_limit():
    lim = dict(zip(D.LENGTHS, (6, 12, 16, 24, 32, 50, 80, 120)))
    r = D.fit_rule(lim)
    for f in r["forms"].values():
        assert all(f["nu"][str(n)] <= v for n, v in lim.items())
    assert r["form"] in r["forms"]


def test_years_for():
    lr = np.log(D.N.STEADY_RATIO) * np.tile([-0.5, 0.0, 0.4, 0.6, 0.8], (4, 1))
    full = np.log(D.N.STEADY_RATIO)
    assert D.years_for(lr, 0.5, full) == pytest.approx(np.sqrt(6 * 12))
    assert D.years_for(lr, 0.8, full) == pytest.approx(24)
    assert np.isnan(D.years_for(lr, 0.9, full))


# Training rows end before the origin with their target realized, nested by years; scored rows start at the origin.
def test_series_and_training_rows(monkeypatch):
    monkeypatch.setattr(D.W, "refit", lambda har, idx, cols: har.loc[idx, cols[0]])
    monkeypatch.setattr(D.N, "START", D.N.START)
    monkeypatch.setattr(D.W, "SPAN", D.W.SPAN)
    d = D.series(PAR, "steady", np.random.default_rng(5), 24 * 400, 24 * 20)
    a, b = D.last_rows(d, 0.2), D.last_rows(d, 0.4)
    assert a.isin(b).all() and a[-1] == b[-1] <= D.ORIGIN - pd.Timedelta(hours=D.N.C1.REALIZED_H)
    rows = (d.index > D.ORIGIN - pd.Timedelta(hours=int(0.4 * D.YEAR_H))) & (d.index <= b[-1])
    assert len(b) == (rows & ~d["on_floor"].values).sum() and rows.sum() == pytest.approx(0.4 * D.YEAR_H, abs=40)
    assert (d.index >= D.ORIGIN).sum() == 24 * 20 and np.isfinite(d.loc[d.index >= D.ORIGIN, ["y", "wls", "wls_lag"]]).all().all()
    assert "z" in D.N.arm_cols(d, D.C_ARM["steady"]) and "z" not in D.N.arm_cols(d, D.C_ARM["flat"])
