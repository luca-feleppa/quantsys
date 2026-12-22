# RE-SPLIT OF THE DATASET NPZ FOR A RECENT RETRAIN (pre-reg RT1, 2026-12-22).
# Moves the train/val boundaries of an existing npz without rebuilding features: the
# windows keep the scaler they were built with, which was fitted on earlier data only,
# so no leakage is introduced and the model<->dataset scaler guard still holds.
# Writes only under --out: lstm_dataset.npz and models/itransformer/pipeline_state.pkl.
# Then: QUANTSYS_DATASET_NPZ=<out>/lstm_dataset.npz QUANTSYS_MODELS_ROOT=<out>/models
#       QUANTSYS_ARCH=itransformer python scripts/02_train.py
import argparse
import shutil
import sys
from pathlib import Path

import numpy as np

EMBARGO_H = 150                 # window (120) + horizon (30): no shared bar across splits


# Index masks for the new splits over labels sorted in time (datetime64, UTC-naive).
def split_masks(t: np.ndarray, train_end, val_start, val_end) -> tuple[np.ndarray, np.ndarray]:
    train_end, val_start, val_end = (np.datetime64(x, "ns") for x in (train_end, val_start, val_end))
    if (val_start - train_end) / np.timedelta64(1, "h") < EMBARGO_H:
        raise ValueError(f"embargo shorter than {EMBARGO_H}h between train and val")
    t = t.astype("datetime64[ns]")
    return t <= train_end, (t >= val_start) & (t <= val_end)


def main() -> int:
    ap = argparse.ArgumentParser(description="Re-split an existing dataset npz into a sandbox")
    ap.add_argument("--src", type=Path, default=Path("data/lstm_dataset.npz"))
    ap.add_argument("--state", type=Path, default=Path("models/canonical_1h_vols/pipeline_state.pkl"))
    ap.add_argument("--train-end", required=True)
    ap.add_argument("--val-start", required=True)
    ap.add_argument("--val-end", required=True)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()
    if a.out.resolve() in (Path("data").resolve(), Path("models").resolve(), Path(".").resolve()):
        raise SystemExit("--out must be a sandbox directory")
    d = np.load(a.src, allow_pickle=True)
    t_val = d["t_val"]
    if np.datetime64(a.val_end, "ns") > t_val.max().astype("datetime64[ns]"):
        raise SystemExit("the new val must end inside the source val: the source test split stays untouched")
    tr, va = split_masks(t_val, a.train_end, a.val_start, a.val_end)
    out = {k: d[k] for k in d.files if not k.endswith(("_train", "_val"))}
    for k in [k for k in d.files if k.endswith("_val")]:
        v, base = d[k], k[: -len("_val")]
        out[f"{base}_train"], out[k] = np.concatenate([d[f"{base}_train"], v[tr]]), v[va]
    a.out.mkdir(parents=True, exist_ok=True)
    np.savez(a.out / "lstm_dataset.npz", **out)
    dst = a.out / "models" / "itransformer"
    dst.mkdir(parents=True, exist_ok=True)
    shutil.copy2(a.state, dst / "pipeline_state.pkl")
    for s in ("train", "val", "test"):
        print(s, len(out[f"t_{s}"]), out[f"t_{s}"].min(), out[f"t_{s}"].max())
    return 0


if __name__ == "__main__":
    sys.exit(main())
