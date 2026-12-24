# NULL2: candles are coherent, the oracle is the recursion, tree inputs stop where they should, the statistic sees the future only.
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("null2_pipeline", ROOT / "scripts" / "research" / "null2_pipeline.py")
N = importlib.util.module_from_spec(_s)
_s.loader.exec_module(N)

PAR = {"b": [2.5e-4, 1.1, 0.3, 0.04], "nu": 3.0, "mean_r2": 6.8e-5, "week": [1.0] * 168}


def test_candles_are_coherent():
    s = N.N1.simulate(PAR, 5000, np.random.default_rng(0))
    raw, funding = N.candles(s, np.random.default_rng(1))
    assert (raw["high"] >= raw[["open", "close"]].max(axis=1) * (1 - 1e-12)).all() and (raw["low"] <= raw[["open", "close"]].min(axis=1) * (1 + 1e-12)).all()
    assert np.allclose(np.log(raw["close"] / raw["open"]), s["r"]) and (raw["taker_buy_vol"] < raw["volume"]).all()
    assert np.corrcoef(np.log(raw["volume"]), np.log(np.abs(s["r"])))[0, 1] > 0.2          # a leak of volume would be a leak of returns
    assert funding["open_time"].isin(raw["open_time"]).all()


# With the true shocks replayed, the oracle must return the variances that the simulation went through.
def test_oracle_is_the_recursion_run_forward(monkeypatch):
    s = N.N1.simulate(PAR, 4000, np.random.default_rng(2))
    at, step = np.array([800, 1500, 3900]), iter(range(1, 31))
    monkeypatch.setattr(N, "shocks", lambda par, g, size: np.broadcast_to((s["r"] / s["sd"])[at + next(step)][:, None], size))
    v = np.array([(s["sd"][i + 1:i + 31] ** 2).sum() for i in at])
    assert np.allclose(N.oracle(PAR, s["r"], at, None, paths=2), v, rtol=1e-6)


def test_shocks_are_those_of_the_simulation():
    flat = {**PAR, "b": [30.0, 0, 0, 0], "mean_r2": 1.0}
    r = N.N1.simulate(flat, 200_000, np.random.default_rng(3))["r"]
    e = N.shocks(flat, np.random.default_rng(4), (200_000,))
    assert np.allclose(np.quantile(r, (.05, .25, .75, .95)), np.quantile(e, (.05, .25, .75, .95)), atol=0.02)


# Any two functions of the past score zero, also a better and a worse one; one that knows the outcome scores below zero.
def test_foresight_is_zero_for_the_past_and_negative_for_the_future():
    g, n = np.random.default_rng(5), 200_000
    v = np.exp(g.normal(size=n))
    rv = v * g.gamma(4, 1 / 4, n)
    f = pd.DataFrame({"y": np.log(rv), "oracle": np.log(v * g.gamma(100, 1 / 100, n)), "best": np.log(v),
                      "biased": np.log(v) + 0.3 + 0.3 * g.normal(size=n), "flat": 0.0, "leak": 0.9 * np.log(v) + 0.1 * np.log(rv)})
    assert all(abs(N.foresight(f, k, "best")) < 0.015 for k in ("biased", "flat")) and N.foresight(f, "leak", "best") < -0.02


# Changing every candle from hour s on must not move the inputs of the labels up to s; the label after s must move.
# The rows of `ahead` see one bar of the target.
@pytest.mark.skipif(not (N.C1.FROZEN / "layout.json").exists(), reason="the frozen layout is not in the repository")
def test_inputs_stop_one_bar_before_the_label(monkeypatch):
    monkeypatch.setattr(N.W, "refit", lambda har, idx, cols: har.loc[idx, cols[0]])
    monkeypatch.setattr(N.W, "SPAN", ("2019-08-01", "2019-10-01"))
    n, s = 24 * 260, 24 * 230
    sim = N.N1.simulate(PAR, n, np.random.default_rng(6))
    raw, funding = N.candles(sim, np.random.default_rng(7))
    lay = json.loads((N.C1.FROZEN / "layout.json").read_text(encoding="utf-8"))
    a = N.W.base_frame(raw, funding, lay)
    other = raw.copy()
    k, late = np.exp(np.random.default_rng(8).normal(size=(n - s, 1))), other.index >= s
    other.loc[late, ["open", "high", "low", "close"]] *= k
    other.loc[late, ["volume", "quote_vol", "taker_buy_vol", "taker_buy_quote_vol"]] *= k[::-1]
    b = N.W.base_frame(other, funding, lay)
    cols, t = N.W.input_cols(a), pd.Timestamp("2019-01-01") + pd.Timedelta(hours=s)
    pd.testing.assert_frame_equal(a.loc[:t, cols], b.loc[:t, cols])
    assert not np.allclose(a.loc[t + pd.Timedelta(hours=1), cols], b.loc[t + pd.Timedelta(hours=1), cols], equal_nan=True)
    r2 = np.log(sim["r"] ** 2 + 1e-12)
    assert N.arm_inputs(a, "full").loc[t, "lrv_1"] == pytest.approx(r2[s - 1], abs=1e-3)
    assert N.arm_inputs(a, "ahead").loc[t, "lrv_1"] == pytest.approx(r2[s + 1], abs=1e-3)
    assert N.arm_inputs(a, "levels").shape[1] == 12 and N.arm_inputs(a, "full").shape[1] > 200


def test_verdict_rule():
    x = np.random.default_rng(9).normal(size=50)
    x = (x - x.mean()) / x.std(ddof=1)
    assert N.verdict(-0.03 + 0.01 * x)["outcome"] == "ALARM" and N.verdict(0.01 * x)["outcome"] == "CLEAR"
    assert N.verdict(-0.005 + 0.001 * x)["outcome"] == "CLEAR" and N.verdict(0.1 * x)["outcome"] == "NO_CONCLUSION"
    assert (N.REPS, N.LEVEL, N.GAIN, N.SEEDS, N.PATHS) == (50, 0.01, 0.99, 2, 100)


# Planted replications: only `ahead` knows the outcome, `full` has merely more noise than `levels`.
def test_report_reads_the_control_and_the_verdict(tmp_path, monkeypatch):
    monkeypatch.setattr(N, "HOME", tmp_path)
    monkeypatch.setattr(N, "REPS", 12)
    (tmp_path / "reps").mkdir()
    for i in range(12):
        g, n = np.random.default_rng([10, i]), 20_000
        o = g.normal(size=n)
        y = o + np.log(g.gamma(4, 1 / 4, n))
        d = {"y": y, "oracle": o, "wls": o + 0.05 * g.normal(size=n), "wls_lag": o + 0.05 * g.normal(size=n)}
        d |= {f"{k}_{j}": o + s * g.normal(size=n) + w * (y - o) for k, s, w in (("full", .12, 0), ("levels", .1, 0), ("ahead", .1, .1)) for j in range(2)}
        pd.DataFrame(d).to_parquet(tmp_path / "reps" / f"{i:04d}.parquet")
    r = N.summary()
    assert r["control_detected"] and r["verdict"] == "CLEAR" and r["against_har"] == "CLEAR"
    assert r["ratios"]["oracle/wls"]["ratio"] < 1 and "outcome" not in r["ratios"]["oracle/wls"]
    monkeypatch.setattr(N, "foresight", lambda f, a, b: 0.0 if a == "ahead" else -1.0)
    assert N.summary()["verdict"] == "NO_CONCLUSION"
