# Invariants whose violation leaves every number plausible. Each test was seen failing
# on a mutated copy of the code it protects. Real entry points are called, on synthetic
# data and in a temporary folder, so a script that stops applying a rule fails here.
import ast
import importlib.util
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest
import torch
import yaml

from quantsys.features import FeatureBuilder, create_windows, walk_forward_folds
from quantsys.model import vol_forecaster as V
from quantsys.model.ensemble import EnsembleModel
from quantsys.trading import DistributionParams, RiskManager, Side
from quantsys.utils import PipelineState, assert_model_dataset_scaler
from quantsys.utils.atomic_save import atomic_save_pkl
from tests.test_live_window_is_current import _candles

ROOT = Path(__file__).resolve().parents[1]
H = 30


@pytest.fixture(scope="module")
def built():
    raw = _candles(600)
    fb = FeatureBuilder(windows=[5, 10, 20, 60], forecast_horizon=H, interval_minutes=60, target_type="log_rv")
    return raw, fb.build(raw, normalize=False, fit=False)


# The target at bar t is the variance of bars t+1..t+h: bar t itself is not in it.
def test_log_rv_target_starts_at_the_next_bar(built):
    raw, df = built
    r2 = np.diff(np.log(raw["close"].to_numpy()), prepend=np.nan) ** 2
    pos = raw["open_time"].searchsorted(df["open_time"])
    want = np.array([np.log(r2[p + 1:p + 1 + H].sum() + 1e-12) for p in pos])
    np.testing.assert_allclose(df["target_ret"], want, rtol=1e-6)


# create_windows pairs each window with the target of the bar at its own timestamp.
def test_label_belongs_to_the_timestamp_of_its_window(built):
    _, df = built
    _, y, t = create_windows(df, ["log_ret", "body_ratio"], window_size=48)
    want = df.set_index("open_time")["target_ret"].reindex(pd.to_datetime(t, utc=True))
    np.testing.assert_allclose(np.ravel(y), want.to_numpy(np.float32), rtol=1e-6)


# z -> log-RV needs scale AND centre: without the centre the variance is ~1000x too big.
def test_live_forecast_inverts_scale_and_centre(monkeypatch):
    raw = _candles(200)
    f = object.__new__(V.VolForecaster)
    f.candles, f.funding, f.window_size, f._canonical = raw, None, 48, ["close"]
    f.ps, f.cfg, f.h, f.s, f.c = SimpleNamespace(interval_minutes=60), {"data": {}}, H, 1.5, -7.0
    f.symbol, f._refresh_candles, f.device, f.xm = "X", lambda: None, "cpu", None
    f.fb = SimpleNamespace(build=lambda c, **k: c.copy())
    f.model = lambda x: (torch.tensor([0.4]), None, None)
    monkeypatch.setattr(V, "fetch_funding_rate", lambda *a: None)
    assert f.forecast()["rv_pred"] == pytest.approx(np.exp(0.4 * 1.5 - 7.0), rel=1e-5)


@pytest.mark.parametrize("interval,centre,horizon,err,msg", [
    ("1m", -7.0, 30, RuntimeError, "interval mismatch"), ("1h", 0.0, 30, AssertionError, "log-RV"),
    ("1h", -7.0, 15, RuntimeError, "forecast_horizon mismatch")])
def test_live_forecaster_refuses_a_state_that_is_not_its_own(monkeypatch, interval, centre, horizon, err, msg):
    ps = SimpleNamespace(interval=interval, scale_cols=["target_ret"], forecast_horizon=horizon,
                         scaler=SimpleNamespace(center_=np.array([centre]), scale_=np.array([1.0])))
    monkeypatch.setattr(V.PipelineState, "load", classmethod(lambda cls, p: ps))
    with pytest.raises(err, match=msg):
        V.VolForecaster({"data": {"interval": "1h"}, "features": {}, "model": {}}, "cpu")


def _script(name):
    spec = importlib.util.spec_from_file_location("s" + name[:2], ROOT / "scripts" / name)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def _state(horizon=H, interval="1h", scale=0.01):
    ps = PipelineState()
    ps.scaler, ps.scale_cols = SimpleNamespace(scale_=np.array([scale])), ["target_ret"]
    ps.training_config, ps.interval = {"features": {"forecast_horizon": horizon}}, interval
    return ps


# Tracked config only (never the local overrides), at 1h, every output under tmp_path.
def _cfg(tmp_path):
    cfg = yaml.safe_load((ROOT / "config" / "default.yaml").read_text(encoding="utf-8"))
    cfg["data"]["interval"], cfg["features"]["forecast_horizon"] = "1h", H
    cfg["training"]["output_dir"] = str(tmp_path / "models" / "lstm")
    cfg["backtest"]["output_dir"] = str(tmp_path / "results")
    return cfg


# 04: both branches of the real _predict, the ensemble one and the MC-dropout one.
@pytest.mark.parametrize("dropout", [False, True])
def test_live_directional_path_returns_raw_units(dropout):
    class Net:
        def __call__(self, x):
            return tuple(torch.tensor([v]) for v in (2.0, 1.0, 5.0))
    if dropout:
        Net.predict_with_uncertainty = lambda self, x, xm, n_samples: {
            "mu": 2.0, "sigma": 1.0, "nu": 5.0, "confidence_score": 1.0}
    e = object.__new__(_script("04_live_signals.py").LiveEngine)
    e.use_model, e.model, e.device, e.pipeline_state = True, Net(), "cpu", _state()
    assert e._predict(np.zeros((4, 104))) == pytest.approx((0.02, 0.01, 5.0))


OTHER_MODEL = [(15, "1h", "forecast_horizon mismatch"), (H, "1m", "interval mismatch")]


# 04: the engine stops while loading, before any thread or socket.
@pytest.mark.parametrize("horizon,interval,msg", OTHER_MODEL)
def test_live_engine_refuses_a_model_of_another_horizon_or_interval(tmp_path, monkeypatch, horizon, interval, msg):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "models" / "lstm").mkdir(parents=True)
    _state(horizon, interval).save(str(tmp_path / "models" / "lstm" / "pipeline_state.pkl"))
    with pytest.raises(RuntimeError, match=msg):
        _script("04_live_signals.py").LiveEngine(_cfg(tmp_path), torch.device("cpu"))


# 04: weights without their own state stop the engine, even if the dataset's canonical one exists;
# without weights it still starts on rolling statistics.
@pytest.mark.parametrize("weights", [True, False])
def test_live_engine_never_runs_a_network_without_its_state(tmp_path, monkeypatch, weights):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "models" / "lstm").mkdir(parents=True)
    _state().save(str(tmp_path / "models" / "pipeline_state.pkl"))
    m = _script("04_live_signals.py")

    def load(*a):
        if not weights:
            raise FileNotFoundError
        return SimpleNamespace(n_members=1)
    monkeypatch.setattr(m.EnsembleModel, "load", load)
    monkeypatch.setattr("quantsys.model.ensemble.get_distillation_archs", lambda cfg: [])
    monkeypatch.setattr("quantsys.data.fetch_funding_rate", lambda **k: pd.DataFrame())
    if weights:
        with pytest.raises(RuntimeError, match="non trovato"):
            m.LiveEngine(_cfg(tmp_path), torch.device("cpu"))
    else:
        assert m.LiveEngine(_cfg(tmp_path), torch.device("cpu")).use_model is False
    assert not (tmp_path / "models" / "lstm" / "pipeline_state.pkl").exists()


def test_live_engine_stops_on_an_unreadable_state(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "models" / "lstm").mkdir(parents=True)
    (tmp_path / "models" / "lstm" / "pipeline_state.pkl").write_bytes(b"cut")
    with pytest.raises(Exception, match="(?i)pickle|truncated|load key|opcode"):
        _script("04_live_signals.py").LiveEngine(_cfg(tmp_path), torch.device("cpu"))


# 03: the real main() on a synthetic dataset, with a stub in place of the network.
@pytest.fixture
def backtest(tmp_path, monkeypatch):
    n = 60
    for k in ("QUANTSYS_ARCH", "QUANTSYS_BACKTEST_SPLIT", "QUANTSYS_SIGMA_SCALE", "QUANTSYS_MIN_EXPECTED_RET"):
        monkeypatch.delenv(k, raising=False)
    monkeypatch.chdir(tmp_path)
    (tmp_path / "models" / "lstm").mkdir(parents=True)
    (tmp_path / "data").mkdir()
    (tmp_path / "models" / "lstm" / "config.json").write_text("{}", encoding="utf-8")
    X = np.random.default_rng(0).normal(size=(n, 8, 3)).astype(np.float32)
    t = pd.date_range("2025-01-01", periods=n, freq="1h")
    np.savez(tmp_path / "data" / "lstm_dataset.npz", X_test=X, y_test=X[:, 0, 1] * 0.01, t_test=t.to_numpy())
    m, seen = _script("03_backtest.py"), []

    class Net:
        n_members = 1

        def eval(self):
            return self

        def __call__(self, x):
            return x[:, -1, 0], torch.full((len(x),), 0.5), torch.full((len(x),), 5.0)

    class Signals(m.SignalGenerator):
        def generate(self, mu, sigma, nu):
            seen.append((mu, sigma))
            return super().generate(mu, sigma, nu)

    monkeypatch.setattr(m.EnsembleModel, "load", classmethod(lambda cls, *a: Net()))
    monkeypatch.setattr(m, "SignalGenerator", Signals)
    monkeypatch.setattr(m, "load_config", lambda *a, **k: _cfg(tmp_path))
    monkeypatch.setattr(m, "setup_logging", lambda *a: None)
    monkeypatch.setattr(m, "setup_device", lambda cfg: torch.device("cpu"))
    monkeypatch.setattr("quantsys.model.set_sn_on_mu_only", lambda v: None)
    monkeypatch.setattr("sys.argv", ["03_backtest.py"])

    def run(state):
        if state is not None:
            state.save(str(tmp_path / "models" / "lstm" / "pipeline_state.pkl"))
        m.main()
        return np.array(seen)
    run.X, run.t, run.dir = X, t, tmp_path
    return run


def test_backtest_trades_on_raw_units(backtest):
    seen = backtest(_state(scale=0.01))
    want = backtest.X[:len(seen), -1, 0] * 0.01
    assert len(seen) >= len(backtest.X) - 1
    np.testing.assert_allclose(seen, np.c_[want, np.full(len(seen), 0.005)], rtol=1e-5)


@pytest.mark.parametrize("horizon,interval,msg", OTHER_MODEL)
def test_backtest_refuses_a_model_of_another_horizon_or_interval(backtest, horizon, interval, msg):
    with pytest.raises(RuntimeError, match=msg):
        backtest(_state(horizon, interval))


def test_backtest_refuses_weights_without_their_state(backtest, monkeypatch):
    _state().save(str(backtest.dir / "models" / "lstm" / "pipeline_state.pkl"))
    monkeypatch.setenv("QUANTSYS_ARCH", "itransformer")         # another model's state is not enough
    with pytest.raises(RuntimeError, match="pipeline_state.pkl non trovato"):
        backtest(None)


# The cap that catches a sigma still in z units (scale 1.0 = nothing was converted).
def test_backtest_refuses_a_sigma_left_in_z_units(backtest):
    with pytest.raises(RuntimeError, match="post-denorm"):
        backtest(_state(scale=1.0))


def test_stop_distance_has_a_floor_when_the_market_is_halted():
    sl, tp = RiskManager()._sl_tp(Side.LONG, 50_000.0, 0.0, DistributionParams(0.0, 0.0, 5.0))
    assert 50_000.0 - sl >= 5.0 and tp > 50_000.0


# A crash while writing must leave the previous file readable.
def test_interrupted_pickle_keeps_the_old_file(tmp_path):
    p = tmp_path / "state.pkl"
    atomic_save_pkl({"v": 1}, p)
    before = p.read_bytes()
    with pytest.raises(Exception):
        atomic_save_pkl([b"x" * 100_000, lambda: 0], p)
    assert p.read_bytes() == before and list(tmp_path.iterdir()) == [p]


# Var = E[sigma^2] + Var[mu]: members that disagree must widen the ensemble sigma.
def test_ensemble_sigma_includes_disagreement_between_members():
    def member(mu):
        return lambda *a: tuple(torch.tensor([v]) for v in (mu, 0.0, 1.0))
    e = object.__new__(EnsembleModel)
    e._models, e._weights, e._device = [member(-1.0), member(1.0)], [0.5, 0.5], torch.device("cpu")
    within = np.log(2.0) + 1e-6
    assert float(e()[1]) == pytest.approx(np.sqrt(within + 1.0), rel=1e-5)


# The two scripts that build the dataset fit the scaler on the training rows only.
@pytest.mark.parametrize("script", ["01_download_data.py", "01_update_data.py"])
def test_dataset_scripts_fit_the_scaler_on_training_rows_only(script):
    tree = ast.parse((ROOT / "scripts" / script).read_text(encoding="utf-8"))
    calls = [ast.unparse(n.args[0]) for n in ast.walk(tree)
             if isinstance(n, ast.Call) and getattr(n.func, "attr", "") == "fit_scaler_only"]
    assert calls == ["df_feat.iloc[:train_end]"]


# Price rows and predictions are paired by position: one row less shifts every later trade.
def test_backtest_refuses_prices_not_aligned_with_the_split(backtest, monkeypatch):
    bars = pd.DataFrame({"open_time": backtest.t.tz_localize("UTC"), "open": 1.0, "high": 1.0,
                         "low": 1.0, "close": 1.0, "volume": 1.0})
    bars.to_parquet(backtest.dir / "data" / "raw_candles.parquet")
    real = pd.merge_asof
    monkeypatch.setattr(pd, "merge_asof", lambda *a, **k: real(*a, **k).iloc[1:])
    with pytest.raises(RuntimeError, match="merge_asof"):
        backtest(_state())


# Weight i belongs to member i.
def test_ensemble_weights_follow_their_members():
    e = object.__new__(EnsembleModel)
    e._models = [lambda *a, v=v: tuple(torch.tensor([x]) for x in (v, 0.0, 1.0)) for v in (1.0, 5.0)]
    e._weights, e._device = [0.75, 0.25], torch.device("cpu")
    assert float(e()[0]) == pytest.approx(2.0)


# The last training or early-stopping sample is `embargo_steps` before the scored fold.
def test_walk_forward_keeps_the_embargo():
    i = np.arange(1000)
    folds = walk_forward_folds(i, i, i, n_folds=3, embargo_steps=50)
    assert folds
    for f in folds:
        assert f["t_val"].min() - max(f["t_train"].max(), f["t_val_internal"].max()) > 50


# Windows measured in minutes follow the model's interval, not a default.
def test_live_forecaster_builds_features_at_the_interval_of_the_model(monkeypatch):
    ps = SimpleNamespace(interval="1h", interval_minutes=60, forecast_horizon=30, scale_cols=["target_ret"],
                         scaler=SimpleNamespace(center_=np.array([-7.0]), scale_=np.array([1.0])))
    got = {}

    class Stop(Exception):
        pass

    def builder(**k):
        got.update(k)
        raise Stop
    monkeypatch.setattr(V.PipelineState, "load", classmethod(lambda cls, p: ps))
    monkeypatch.setattr(V, "FeatureBuilder", builder)
    with pytest.raises(Stop):
        V.VolForecaster({"data": {"interval": "1h"}, "features": {}, "model": {}}, "cpu")
    assert got["interval_minutes"] == 60


# A judge stops on a model trained under another scaler, unless the run declares it.
def test_judges_refuse_a_model_of_another_scaler(tmp_path, monkeypatch):
    canonical = tmp_path / "pipeline_state.pkl"
    _state(scale=0.01).save(str(canonical))
    monkeypatch.setattr("quantsys.utils.canonical_state_path", lambda *a, **k: canonical)
    assert assert_model_dataset_scaler(_state(scale=0.01), model_dir="m")["matches"] is True
    with pytest.raises(RuntimeError, match="SCALER MISMATCH"):
        assert_model_dataset_scaler(_state(scale=0.02), model_dir="m")
    assert assert_model_dataset_scaler(_state(scale=0.02), model_dir="m", allow_mismatch=True)["matches"] is False
