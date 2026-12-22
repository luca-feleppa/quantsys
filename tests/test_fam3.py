# FAM3 (pre-reg 2026-12-22): frozen constants, causal refits and contexts, val before test,
# an inert loss lever, and merged GPU batches that keep the gradient.
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import torch
import yaml

from quantsys.model import QUANTILES, quantile_loss
from quantsys.model.vol_metrics import HAR_C_COLS

ROOT = Path(__file__).resolve().parents[1]


def _load(p):
    s = importlib.util.spec_from_file_location(Path(p).stem + "_fam3", ROOT / p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


J, T = _load("scripts/vol/fam3_judge.py"), _load("scripts/vol/ttm_forecast.py")


def test_preregistered_constants():
    assert (J.H, J.WINDOW_D, J.SCREEN, J.MATERIAL, J.ALPHA, J.M_FAMILY) == (30, 1095, 0.97, 0.95, 0.05, 3)
    assert (J.MIN_COVERAGE, J.CONTROL_T, J.BASE_TOL, J.MIN_SHIFT) == (0.95, 3.0, 0.05, 0.05)
    assert J.EMBARGO_H >= 30 and (T.CONTEXT, T.STEP, T.H) == (1024, 30, 30)
    assert T.REVISION.startswith("1a382618f3c5")


def _har(n=30000, seed=0):
    g = np.random.default_rng(seed)
    x = pd.DataFrame(g.normal(-7, 1, (n, 3)), columns=HAR_C_COLS, index=pd.date_range("2020-01-01", periods=n, freq="h"))
    x["y"] = x[HAR_C_COLS].mean(axis=1) + g.normal(0, .5, n)
    return x


def test_har_refit_uses_only_realized_targets():
    har = _har()
    idx = har.index[27000:27100]
    a = J.refit_har(har, idx)
    # targets not realized at the last 00 UTC refit must not matter
    day = idx[-1].floor("D")
    late = har.copy()
    late.loc[late.index > day - pd.Timedelta(hours=31), "y"] += 5
    b = J.refit_har(late, idx)
    pd.testing.assert_frame_equal(a.loc[day:], b.loc[day:])
    # and a target realized before it must
    early = har.copy()
    early.loc[early.index <= day - pd.Timedelta(hours=31), "y"] += 5
    assert (J.refit_har(early, idx).loc[day:, "ols"] - a.loc[day:, "ols"]).min() > 1


def test_ttm_context_ends_on_the_origin():
    x = pd.Series(np.random.default_rng(1).normal(size=3000), index=pd.date_range("2025-01-01", periods=3000, freq="h"))
    o = x.index[[1500, 2000]]
    z, m, s = T.contexts(x, o)
    assert z.shape == (2, 1024) and np.allclose(z[:, -1] * s + m, x.loc[o])
    y = x.copy()
    y.iloc[2001:] = 99.0
    assert np.array_equal(T.contexts(y, o)[0], z)


def test_median_lever_is_inert_by_default_and_matches_qlike():
    g = torch.Generator().manual_seed(0)
    y, q = torch.randn(64, generator=g), torch.randn(64, 5, generator=g).sort(dim=1).values
    qs = torch.tensor(QUANTILES)
    e = y[:, None] - q
    pin = torch.where(e >= 0, qs * e, (qs - 1) * e)
    assert torch.equal(quantile_loss(y, q), pin.mean())
    s, c = 1.4269, -7.176
    r = torch.exp((y * s + c) - (q[:, 2] * s + c))              # RV / forecast in raw units
    want = pin.clone()
    want[:, 2] = torch.where(torch.log(r) < 5, r - torch.log(r) - 1, torch.tensor(np.exp(5) - 6, dtype=r.dtype))
    assert torch.allclose(quantile_loss(y, q, median_scale=s), want.mean(), rtol=1e-4)
    assert "median_loss" not in (yaml.safe_load((ROOT / "config/default.yaml").read_text(encoding="utf-8"))["model"])


def test_arms_differ_only_in_the_median_loss():
    a, b = (yaml.safe_load((ROOT / f"config/arch/{n}.yaml").read_text(encoding="utf-8")) for n in ("itransformer", "itransformer_qlike"))
    assert b["model"].pop("median_loss") == "qlike"
    for k in ("training", "backtest"):
        a[k].pop("output_dir"), b[k].pop("output_dir")
    assert a == b


def test_merged_batch_gives_the_accumulated_gradient():
    torch.manual_seed(0)
    net, x, y = torch.nn.Linear(7, 5).double(), torch.randn(128, 7).double(), torch.randn(128).double()
    grads = []
    for parts in ([slice(0, 64), slice(64, 128)], [slice(0, 128)]):
        net.zero_grad()
        for p in parts:
            (quantile_loss(y[p], net(x[p]), median_scale=1.4) / len(parts)).backward()
        grads.append(net.weight.grad.clone())
    assert torch.allclose(*grads, rtol=1e-12)


def test_seed_variance_enters_the_standard_error():
    y = np.random.default_rng(2).normal(size=4000)
    f = np.stack([y * .5 + .1 * k for k in range(5)])
    assert J.seed_var(y, np.stack([y * .5] * 5)) == pytest.approx(0, abs=1e-20) and J.seed_var(y, f) > 0
    a, b = y * .5, y * .3
    assert J.compare(y, a, b, extra_var=1.0)["se"] > J.compare(y, a, b)["se"]


def test_stages_are_read_once_and_val_gates_test(tmp_path, monkeypatch):
    monkeypatch.setattr(J, "OUT", tmp_path)
    monkeypatch.setitem(J.STAGES, "p2-test", lambda: {"verdict": "FAIL", "main": {"p_one_sided": .5}})
    monkeypatch.setattr("sys.argv", ["x", "p2-test"])
    for v in (None, "STOP", "NO_CONCLUSION"):
        if v:
            J.report("p2-val").write_text(json.dumps({"verdict": v}))
        with pytest.raises(SystemExit, match="did not advance"):
            J.main()
    J.report("p2-val").write_text(json.dumps({"verdict": "ADVANCE"}))
    assert J.main() == 0
    with pytest.raises(SystemExit, match="read once"):
        J.main()


def test_final_applies_holm_over_three(tmp_path, monkeypatch):
    monkeypatch.setattr(J, "OUT", tmp_path)
    w = lambda s, d: J.report(s).write_text(json.dumps(d))                  # noqa: E731
    w("p1", {"main": {"p_one_sided": .5}})
    w("p2-val", {"verdict": "ADVANCE"})
    w("p3-val", {"verdict": "STOP"})
    with pytest.raises(SystemExit, match="read its test"):
        J.final()
    w("p2-test", {"verdict": "MATERIAL", "main": {"p_one_sided": .02}})
    assert J.final()["verdict"] == {"p2": "FAIL", "p3": "FAIL"}             # 0.02 > 0.05 / 3
    w("p2-test", {"verdict": "MATERIAL", "main": {"p_one_sided": .01}})
    assert J.final()["verdict"]["p2"] == "PASS"
