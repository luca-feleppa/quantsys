# The scripts that write the production dataset must fail before writing, not after: a wrong scaler,
# a partial candle or a missing column leaves no trace downstream. Everything here runs in tmp_path
# with the network stubbed.
import ast
import importlib.util
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pandas as pd
import pytest

import quantsys.data as D
from quantsys.utils import PipelineState, scaler_fingerprint

ROOT = Path(__file__).resolve().parents[1]
HOUR = pd.Timedelta(hours=1)


def _load(name):
    s = importlib.util.spec_from_file_location("ds_" + Path(name).stem, ROOT / "scripts" / name)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def _candles(n):
    rng = np.random.default_rng(1)
    c = 100 * np.exp(np.cumsum(rng.normal(0, .005, n)))
    o, v = np.r_[c[0], c[:-1]], rng.uniform(1, 2, n)
    t = pd.date_range("2024-01-01", periods=n, freq="1h", tz="UTC")
    return pd.DataFrame({"open_time": t, "close_time": t + HOUR - pd.Timedelta("1ms"), "open": o,
                         "high": np.maximum(o, c) * 1.001, "low": np.minimum(o, c) * .999, "close": c,
                         "volume": v, "quote_vol": v * c, "trades": 10, "taker_buy_vol": v / 2,
                         "taker_buy_quote_vol": v * c / 2})


def _files(root="."):
    return {p: p.read_bytes() for p in Path(root).rglob("*") if p.is_file() and "logs" not in p.parts}


# ---- 01_update / 01_download: canonical state and funding ----------------------------------------

# A dataset script in tmp_path, with 1,000 candles on disk and 1,100 available from the "exchange".
@pytest.fixture
def dataset_script(tmp_path, monkeypatch):
    # The default file alone: load_config would also merge the private one next to it.
    import yaml
    cfg = yaml.safe_load((ROOT / "config" / "default.yaml").read_text(encoding="utf-8"))
    cfg["data"].update(interval="1h", output_dir="data", raw_path="data/raw_candles.parquet")
    cfg["model"]["window_size"] = 24
    cfg["training"].pop("holdout_start", None)
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("QUANTSYS_ARCH", "itransformer")
    (tmp_path / "data").mkdir()
    (tmp_path / "models").mkdir()
    raw = _candles(1100)
    raw.iloc[:1000].to_parquet("data/raw_candles.parquet", index=False)

    def prepare(name, funding):
        m = _load(name)
        monkeypatch.setattr(m, "load_config", lambda *a, **k: cfg)
        monkeypatch.setattr(m, "fetch_funding_rate", funding)
        monkeypatch.setattr(m, "fetch_klines" if "download" in name else "fetch_klines_incremental",
                            lambda *a, **k: raw.copy())
        monkeypatch.setattr(sys, "argv", [name])
        return m
    return prepare


def test_full_update_keeps_the_canonical_state_in_step_with_the_npz(dataset_script):
    old = PipelineState()
    old.save("models/pipeline_state.pkl")
    t = _candles(1100)["open_time"][::8]
    funding = pd.DataFrame({"open_time": t, "funding_rate": np.linspace(-1e-4, 1e-4, len(t))})
    dataset_script("01_update_data.py", lambda **k: funding).main()
    arch, canon = (PipelineState.load(p) for p in ("models/itransformer/pipeline_state.pkl", "models/pipeline_state.pkl"))
    assert scaler_fingerprint(canon) == scaler_fingerprint(arch) != scaler_fingerprint(old)
    with np.load("data/lstm_dataset.npz") as z:
        assert canon.n_train_samples == len(z["y_train"])


def _down(**k):
    raise ConnectionError("source down")


@pytest.mark.parametrize("funding", [_down, lambda **k: pd.DataFrame(columns=["open_time", "funding_rate"])],
                         ids=["error", "empty"])
@pytest.mark.parametrize("script", ["01_update_data.py", "01_download_data.py"])
def test_lost_funding_stops_before_the_first_write(dataset_script, script, funding):
    np.savez("data/lstm_dataset.npz", feature_names=np.array(["log_ret", "funding_rate", "funding_rate_1d"]))
    before = _files()
    with pytest.raises(RuntimeError, match="Funding rate non disponibile"):
        dataset_script(script, funding).main()
    assert _files() == before


# Best effort survives where funding was never used: first build, or a dataset without it.
@pytest.mark.parametrize("previous", [None, ["log_ret"]], ids=["first_build", "never_had_it"])
def test_funding_stays_optional_when_nothing_is_lost(dataset_script, previous):
    if previous:
        np.savez("data/lstm_dataset.npz", feature_names=np.array(previous))
    dataset_script("01_download_data.py", _down).main()
    with np.load("data/lstm_dataset.npz") as z:
        assert len(z["y_train"]) and not [c for c in z["feature_names"] if c.startswith("funding_rate")]


# ---- fetch_klines: closed candles only -----------------------------------------------------------

# Raw exchange rows up to now, the candle in progress included, as the real endpoint returns them.
@pytest.fixture
def exchange(monkeypatch):
    calls = []

    def rows(symbol, interval, start_time=None, limit=None):
        calls.append(start_time)
        last = pd.Timestamp.now(tz="UTC").floor("h")
        first = pd.Timestamp(start_time, tz="UTC") if start_time else last - (limit - 1) * HOUR
        return [[int(t.timestamp() * 1000), 1., 2., .5, 1.5, 3., int((t + HOUR).timestamp() * 1000) - 1,
                 4., 5, 1., 2., 0] for t in pd.date_range(first, last, freq="1h")]
    monkeypatch.setattr(D, "_fetch_via_binance_lib", rows)
    monkeypatch.setattr(D, "_fetch_via_requests", rows)
    return calls


@pytest.mark.parametrize("kw", [{"limit": 5}, {"limit": 0, "start_time": "2026-01-01"}])
def test_open_candle_is_not_returned(exchange, kw):
    df = D.fetch_klines("X", "1h", **kw)
    now = pd.Timestamp.now(tz="UTC")
    assert now - 2 * HOUR < df["close_time"].iloc[-1] < now


# missing = closed bars absent from disk; exactly one used to be reported as "up to date".
@pytest.mark.parametrize("missing", [0, 1, 2, 5])
def test_incremental_update_fetches_every_closed_bar(exchange, tmp_path, missing):
    last_closed = pd.Timestamp.now(tz="UTC").floor("h") - HOUR
    held = D.fetch_klines("X", "1h", limit=0, start_time=(last_closed - 20 * HOUR).strftime("%Y-%m-%d %H:%M:%S"))
    held = held[held["open_time"] <= last_closed]
    p = tmp_path / "raw.parquet"
    held.iloc[:len(held) - missing].to_parquet(p, index=False)
    exchange.clear()
    out = D.fetch_klines_incremental(str(p), "X", "1h")
    assert out["open_time"].iloc[-1] == last_closed and len(exchange) == (missing > 0)
    pd.testing.assert_frame_equal(out, held)


def test_a_halted_exchange_gives_no_new_bars_and_no_crash(monkeypatch, tmp_path):
    monkeypatch.setattr(D, "_fetch_via_binance_lib", lambda *a, **k: [])
    _candles(50).to_parquet(tmp_path / "raw.parquet", index=False)
    out = D.fetch_klines_incremental(str(tmp_path / "raw.parquet"), "X", "1h")
    assert len(out) == 50 and out["open_time"].dt.tz is not None


# ---- 02_train: the state saved with the weights --------------------------------------------------

def _state(scale, n_train=100):
    s = PipelineState()
    s.scale_cols = ["target_ret"]
    s.scaler = SimpleNamespace(center_=np.array([-7.]), scale_=np.array([scale]))
    s.n_train_samples = n_train
    return s


def test_state_of_another_dataset_is_replaced_by_the_canonical(tmp_path):
    from quantsys.utils import canonical_state_for, state_of_dataset
    p = tmp_path / "pipeline_state.pkl"
    assert canonical_state_for(100, p) is None                           # clean clone: unchanged
    _state(1.42).save(str(p))
    stale, same, canon = _state(1.43), _state(1.42), canonical_state_for(100, p)
    assert state_of_dataset(stale, canon) is canon
    assert state_of_dataset(same, canon) is same                         # keeps its macro normalizer
    assert state_of_dataset(stale, None) is stale
    assert canonical_state_for(101, p) is None                           # canonical of another npz


# The canonical is read next to the npz, before training: one read at the end may be newer.
def test_training_reads_the_canonical_with_the_npz_and_never_in_a_sandbox():
    src = (ROOT / "scripts" / "02_train.py").read_text(encoding="utf-8")
    names = [n.func.id for n in ast.walk(ast.parse(src)) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name)]
    assert names.count("canonical_state_for") == 1 and names.count("state_of_dataset") == 2
    load, read, train, replace, save = (src.index(s) for s in (
        "data  = np.load(str(_npz)", "canonical_state_for(len(y_tr)", "n_ensemble = tcfg.get(",
        "state = state_of_dataset(state, _canon_state", "state.save(str(_ps_path))"))
    assert load < read < train < replace < save
    guard = src[:read].rsplit("\n    if ", 1)[1]
    assert guard.startswith("not (") and "QUANTSYS_MODELS_ROOT" in guard and "QUANTSYS_DATASET_NPZ" in guard


# ---- 01b_download_macro --------------------------------------------------------------------------

@pytest.fixture
def macro(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("QUANTSYS_ARCH", "lstm")
    m = _load("01b_download_macro.py")
    monkeypatch.setattr(m, "load_config", lambda *a, **k: {"data": {"output_dir": "data"}, "macro": {}})
    Path("data").mkdir()
    return m


def test_regime_only_fails_when_the_detector_fails(macro, monkeypatch):
    class Broken:
        def __init__(self, **k):
            self._engine = SimpleNamespace()

        def fit_predict_walkforward(self, *a, **k):
            raise ValueError("no convergence")
    monkeypatch.setattr(macro, "RegimeMarkovBTC", Broken)
    monkeypatch.setattr(sys, "argv", ["01b", "--regime-only"])
    Path("data/regime_probs.parquet").write_bytes(b"old")
    with pytest.raises(SystemExit) as e:
        macro.main()
    assert e.value.code not in (0, None) and Path("data/regime_probs.parquet").read_bytes() == b"old"


# The files on disk hold series a and b (FRED) and v (market); the download brings only what is passed.
def _prepare_macro(macro, monkeypatch, fred, market, *flags):
    days = pd.date_range("2024-01-01", periods=60, freq="D")

    def frame(cols):
        return pd.DataFrame({c: np.arange(60.) + i for i, c in enumerate(cols)}, index=days) if cols else pd.DataFrame()
    frame(["a", "b"]).to_parquet("data/macro_fred.parquet")
    frame(["v"]).to_parquet("data/macro_yfinance.parquet")
    frame(["a", "b", "v"]).to_parquet("data/macro_features.parquet")
    t = np.arange("2024-01-10", "2024-01-20", dtype="datetime64[h]")
    np.savez("data/lstm_dataset.npz", t_train=t, t_val=t, t_test=t, macro_feature_names=np.array(["a", "b", "v"]))
    monkeypatch.setattr(macro, "FREDDownloader", lambda **k: SimpleNamespace(fetch_all=lambda *a, **k: frame(fred)))
    monkeypatch.setattr(macro, "fetch_yfinance", lambda *a, **k: frame(market))
    monkeypatch.setattr(macro, "MacroFeatureBuilder", lambda: SimpleNamespace(build=lambda f, y: pd.concat([f, y], axis=1)))
    monkeypatch.setattr(sys, "argv", ["01b", "--skip-regime", *flags])


@pytest.mark.parametrize("fred,market", [(["a"], ["v"]), (["a", "b"], [])], ids=["fred_series", "market_data"])
def test_macro_refresh_refuses_to_lose_a_series(macro, monkeypatch, fred, market):
    _prepare_macro(macro, monkeypatch, fred, market)
    before = _files()
    with pytest.raises(SystemExit, match="allow-missing-series") as e:
        macro.main()
    assert e.value.code not in (0, None) and _files() == before


@pytest.mark.parametrize("fred,flags", [(["a", "b"], []), (["a", "b", "c"], []), (["a"], ["--allow-missing-series"])],
                         ids=["same", "one_more", "declared_loss"])
def test_macro_refresh_goes_through_when_nothing_is_lost_or_it_is_declared(macro, monkeypatch, fred, flags):
    _prepare_macro(macro, monkeypatch, fred, ["v"], *flags)
    macro.main()
    assert list(pd.read_parquet("data/macro_features.parquet").columns) == [*fred, "v"]
    assert list(pd.read_parquet("data/macro_fred.parquet").columns) == fred
    with np.load("data/lstm_dataset.npz") as z:
        assert z["macro_feature_names"].tolist() == [*fred, "v"] and z["X_macro_train"].shape[1] == len(fred) + 1


# ---- command line --------------------------------------------------------------------------------

def _cli(script, arg, cwd):
    env = {**os.environ, "PYTHONPATH": str(ROOT), "PYTHONIOENCODING": "utf-8"}
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / script), arg], cwd=cwd, env=env,
                       capture_output=True, text=True, encoding="utf-8", timeout=100)
    return r, list(Path(cwd).rglob("*"))


# In an empty folder a script that starts anyway dies on the missing configuration: never a real run.
@pytest.mark.parametrize("script", ["01_download_data.py", "02_train.py", "03_backtest.py", "04_live_signals.py",
                                    "05_analyze_signals.py", "07_verify_teacher.py"])
def test_help_prints_the_usage_and_writes_nothing(tmp_path, script):
    r, written = _cli(script, "--help", tmp_path)
    assert r.returncode == 0 and "usage:" in r.stdout and not written, r.stderr[-500:]


def test_a_typo_does_not_start_the_download(tmp_path):
    r, written = _cli("01_download_data.py", "--candles-onyl", tmp_path)
    assert r.returncode != 0 and "unrecognized arguments" in r.stderr and not written
