# FAM3 P2 (pre-reg 2026-12-22): zero-shot TTM r2 forecasts of 30h log-RV on the npz splits.
# Input: the last 1024 hourly values of trailing 30h log-RV up to bar t, standardized on
# that context only. Output: step 30, which is the dataset target of label t.
# Runs in its own environment (granite-tsfm needs torch >= 2.10, production had 2.5.1 then):
#   .venv-ttm/Scripts/python.exe scripts/vol/ttm_forecast.py
# It writes forecasts only; outcomes are read by fam3_judge.py.
import sys
from pathlib import Path

import numpy as np
import pandas as pd

REPO, REVISION = "ibm-granite/granite-timeseries-ttm-r2", "1a382618f3c5b63836281ad632e54724e55e85a5"
CONTEXT, STEP, H, EPS = 1024, 30, 30, 1e-12
OUT = Path("data/fam3/ttm_log_rv.parquet")


def log_rv(raw: pd.DataFrame) -> pd.Series:
    r = raw.sort_values("open_time")
    c = pd.Series(r["close"].astype(float).values, index=pd.to_datetime(r["open_time"], utc=True).dt.tz_localize(None))
    return np.log((np.log(c / c.shift(1)) ** 2).rolling(H).sum() + EPS)


# One row per origin: the CONTEXT values ending on the origin bar, plus their mean and sd.
def contexts(x: pd.Series, origins: pd.DatetimeIndex):
    pos = x.index.get_indexer(origins)
    if (pos < CONTEXT + H).any():
        raise ValueError("an origin is missing or has a short context")
    w = np.lib.stride_tricks.sliding_window_view(x.values, CONTEXT)[pos - CONTEXT + 1]
    m, s = w.mean(axis=1, keepdims=True), w.std(axis=1, keepdims=True)
    return (w - m) / s, m[:, 0], s[:, 0]


def main():
    import torch                                                       # noqa: PLC0415
    from tsfm_public.models.tinytimemixer import TinyTimeMixerForPrediction  # noqa: PLC0415
    x = log_rv(pd.read_parquet("data/raw_candles.parquet"))
    d = np.load("data/lstm_dataset.npz", allow_pickle=True)
    t = pd.DatetimeIndex(np.concatenate([d["t_val"], d["t_test"]]))
    z, m, s = contexts(x, t)
    model = TinyTimeMixerForPrediction.from_pretrained(REPO, revision=REVISION).eval()
    if model.config.context_length != CONTEXT or model.config.prediction_length < STEP:
        raise RuntimeError("unexpected TTM geometry")
    with torch.inference_mode():
        p = [model(past_values=torch.from_numpy(z[a:a + 512, :, None]).float()).prediction_outputs[:, STEP - 1, 0].numpy()
             for a in range(0, len(z), 512)]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame({"ttm": np.concatenate(p).astype(float) * s + m}, index=t).to_parquet(OUT)
    print(f"{len(t):,} forecasts -> {OUT}")


if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):
        _s.reconfigure(encoding="utf-8", errors="replace")
    main()
