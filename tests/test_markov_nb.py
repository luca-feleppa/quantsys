# Compiled regime fit: same model as statsmodels, no collapsed state, stable labels, off by default.
import warnings

import numpy as np
import pytest

from quantsys.macro.regime import RegimeMarkovSwitching

pytest.importorskip("numba")
from quantsys.macro.markov_nb import MIN_VAR, fit  # noqa: E402


def _series(n=2500, seed=0):
    g = np.random.default_rng(seed)
    P, s, out = np.array([[.96, .03, .01], [.03, .94, .03], [.01, .05, .94]]), 0, np.empty(n)
    for t in range(n):
        s = g.choice(3, p=P[s])
        out[t] = g.normal([0.1, 0.0, -0.2][s], [0.3, 1.0, 2.5][s])
    return out


def test_statsmodels_stays_the_default():
    assert RegimeMarkovSwitching().fit_backend == "statsmodels"


def test_same_likelihood_parameters_and_filter_as_statsmodels():
    from statsmodels.tsa.regime_switching.markov_regression import MarkovRegression
    x = _series()
    r = fit(x, 3)
    names = [f"p[{i}->{j}]" for j in range(2) for i in range(3)] + [f"const[{i}]" for i in range(3)] + [f"sigma2[{i}]" for i in range(3)]
    mod = MarkovRegression(x, k_regimes=3, trend="c", switching_variance=True)
    assert mod.param_names == names
    p = np.r_[r["trans"][0], r["trans"][1], r["means"], r["variances"]]
    ref = mod.filter(p)
    assert ref.llf == pytest.approx(r["llf"], abs=1e-3)                # same likelihood function
    np.testing.assert_allclose(ref.filtered_marginal_probabilities, r["filtered"], atol=1e-6)
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        assert mod.fit(start_params=p, disp=False).llf < r["llf"] + 0.05   # nothing left to gain nearby


def test_states_are_ordered_by_variance_and_never_collapse():
    x = _series(seed=1)
    x[::40] = -5.0                                                     # clipped values: an infinite-likelihood trap
    v = fit(x, 3)["variances"]
    assert (np.diff(v) > 0).all() and v[0] >= MIN_VAR * x.var()


def test_checkpoint_keeps_the_engine_of_its_chain(tmp_path, monkeypatch):
    import pickle

    import pandas as pd

    from quantsys.macro.regime import RegimeMarkovBTC
    seen = {}
    for backend in ("numba", None):                                    # None: checkpoint written before the option
        m = RegimeMarkovBTC(n_regimes=3)
        m._engine.fit_backend = backend or "statsmodels"
        idx = pd.date_range("2021-01-01", periods=10, freq="h", tz="UTC")
        ck = m.build_wf_checkpoint({"n_bars": 10}, idx[-1])
        assert ck["fit_backend"] == m._engine.fit_backend
        if backend is None:
            del ck["fit_backend"]
        (tmp_path / "c.pkl").write_bytes(pickle.dumps(ck))
        n = RegimeMarkovBTC(n_regimes=3)
        n._engine.fit_backend = "other"
        monkeypatch.setattr(n, "_build_btc_hourly_df", lambda: pd.DataFrame({"a": range(10)}, idx))
        monkeypatch.setattr(n._engine, "continue_walkforward", lambda df, chain: df.iloc[:0])
        n.continue_from_checkpoint(str(tmp_path / "c.pkl"))
        seen[backend] = n._engine.fit_backend
    assert seen == {"numba": "numba", None: "statsmodels"}


def test_engine_accepts_the_compiled_result():
    e = RegimeMarkovSwitching(n_regimes=3, n_pca=1)
    e.fit_backend = "numba"
    p = e._extract_params(e._fit_single(_series()))
    np.testing.assert_allclose(p["trans"].sum(0), 1.0)
    assert np.isclose(e._hamilton_filter_step(0.1, p, np.full(3, 1 / 3)).sum(), 1.0)
