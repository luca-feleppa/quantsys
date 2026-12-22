# RT1 plumbing: splits keep the embargo and never touch the source test split, the GPU
# batches cover every sample once, a sandbox never borrows the production scaler.
import importlib.util
import re
from pathlib import Path

import numpy as np
import pytest
import torch

ROOT = Path(__file__).resolve().parents[1]


def _load(p):
    s = importlib.util.spec_from_file_location(Path(p).stem + "_m", ROOT / p)
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


def test_split_masks_are_disjoint_and_embargoed():
    M = _load("scripts/vol/resplit_dataset.py")
    t = np.arange("2025-01-01", "2025-06-01", dtype="datetime64[h]")
    tr, va = M.split_masks(t, "2025-03-01", "2025-03-08", "2025-05-01")
    assert not (tr & va).any() and (t[va].min() - t[tr].max()) / np.timedelta64(1, "h") >= M.EMBARGO_H
    with pytest.raises(ValueError, match="embargo"):
        M.split_masks(t, "2025-03-01", "2025-03-05", "2025-05-01")


def test_device_batches_cover_every_sample_once_and_stay_aligned():
    M = _load("scripts/02_train.py")
    x = torch.arange(130.0)
    b = M.DeviceBatches([x, 2 * x], 64, True, torch.device("cpu"))
    got = list(b)
    assert len(got) == len(b) == 3
    a, y = (torch.cat([g[k] for g in got]) for k in (0, 1))
    assert torch.equal(a.sort().values, x) and torch.equal(y, 2 * a) and not torch.equal(a, x)


def test_gpu_batches_are_opt_in_and_sandbox_scaler_is_never_borrowed():
    s = (ROOT / "scripts/02_train.py").read_text(encoding="utf-8")
    assert re.search(r'environ\.get\("QUANTSYS_GPU_DATA"\) == "1"', s)
    assert s.index('os.environ.get("QUANTSYS_MODELS_ROOT")') < s.index('_legacy_ps = Path("models/pipeline_state.pkl")')
