# WIN1 (pre-reg 2026-12-22): frozen constants and a seed error that cancels what the two arms share.
import importlib.util
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
_s = importlib.util.spec_from_file_location("win1_judge", ROOT / "scripts/vol/win1_judge.py")
J = importlib.util.module_from_spec(_s)
_s.loader.exec_module(J)


def test_preregistered_constants():
    assert (J.SCREEN, J.ALPHA, J.CM.SEEDS) == (0.99, 0.05, 20)


def test_seed_noise_common_to_both_arms_cancels():
    g = np.random.default_rng(0)
    y = g.normal(size=2000)
    a = y * .5 + g.normal(0, .3, (20, 1)) + g.normal(0, .01, (20, 2000))
    b = a + g.normal(0, .01, (20, 2000))
    other = y * .5 + g.normal(0, .3, (20, 1))
    assert J.paired_seed_var(y, a, a) == 0
    assert J.paired_seed_var(y, a, b) < 0.05 * J.paired_seed_var(y, a, other)
