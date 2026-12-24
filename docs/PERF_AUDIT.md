🇬🇧 English · [🇮🇹 Italiano](PERF_AUDIT.it.md)

# Performance audit

Where compute time goes, which optimizations were tested and what is still open. Measured on 2026-08-02 on an i7-9700K with 15.9 GB of RAM and an RTX 2070 SUPER (torch 2.5.1, Windows 11), unless another date is given. The probes are in `scripts/archive/perf_probe/`. Sections 7.1, 7.2 and 10 keep the numbers they had in the first version, because other documents cite them.

## 1. Where the time goes

| Path | Cost |
|---|---|
| Data preparation, 66k hourly bars (`01`, network excluded) | 14.6 s, of which features 1.7 s, windows 4.3 s, writing the 3.3 GB npz 5.8 s |
| Training, 5 seeds (`02`) | about 27 min: 18 s per epoch, plus 36 s of clip bounds and 4 s of loading, once per run |
| Batch inference, 5 members on 6,485 samples | 2.0 s |
| Event loop of the directional backtest (`03`) | under 1 s |
| Import of `quantsys.utils` | 2.2 s, because it loads torch |

**Training is limited by launching kernels, not by arithmetic.** The model is small (676k parameters, 24 time steps after patching). From batch 32 to batch 128 the arithmetic quadruples and the time per step grows by 16%, with the GPU at 5-15% utilization at batch 64. The curve becomes linear only from batch 512 on. So an optimization that reduces arithmetic does not touch the bottleneck.

## 2. Optimizations tested

| Lever | Result | Decision |
|---|---|---|
| Dataset resident on the GPU (`QUANTSYS_GPU_DATA=1`) | 20.3 → 14.5 ms per step, 27 → about 13 s per epoch (another dataset, December 2026) | **available, off by default**: the batch order changes, so runs are not bit-identical to the classic path |
| Batch 128 without gradient accumulation, instead of 64 with 2 steps | training 1.61× faster (28.5 → 17.7 min) | **rejected**: it moved the ratio to HAR-C on val by 0.0068, above the 0.005 tolerance written beforehand |
| `torch.compile`, `cudagraphs` backend | 1.91× per optimizer step at batch 64; at batch 128 it adds almost nothing (from 1.79× to 1.81×) | **not adopted**: a run reproduces itself bit for bit, but with gradient accumulation the weights differ from the uncompiled path (order of the floating-point sums) |
| `torch.compile`, default backend | requires Triton, not installable from PyPI on Windows | not usable |
| In-place clamp and loading without a copy (`02`) | −2.59 GB and −2.42 GiB of peak memory, bit-identical | **applied**, with `tests/test_npz_load_aliasing.py` |
| Clip bounds on distinct bars | 31 s → 0.16 s | not adopted, §10 |
| Regime fit compiled with numba (`macro.regime_fit_backend`) | from about 3 hours to 3-5 minutes for the full rebuild | **applied** |
| Polars instead of pandas in the features | at most 0.3 s recovered; three of the seven ported columns change value, one by 7.7% (biased skewness estimator) | rejected |
| `channels_last` | the model has no 2D convolution | does not apply |
| Native extension (Rust, C++) | no component is both heavy and isolated; whoever clones would need a compiler | rejected |
| Mixed precision where it is off today | off for documented numerical instability | leave as is |

⚠ A change that alters the trained weights is an experiment, not a clean-up: it is judged against a baseline retrained on the same dataset, with a pre-registration.

## 7. Defects found during the audit

### 7.1 Import order: `pyarrow` before torch and scikit-learn

**Fixed on 2026-08-02.** If torch **and** scikit-learn are loaded before `pyarrow`, the first `pd.read_parquet` crashes with an access violation (exit code 139) and no Python traceback; with only one of the two it does not. The likely cause is a conflict between the OpenMP libraries each one ships. The numbered scripts worked only because they happened to import pandas first. Now `quantsys/__init__.py` imports `pyarrow` at the start. `tests/test_import_order.py` checks the exit code in a subprocess, because an access violation cannot be caught as an exception.

### 7.2 The regime fit degraded silently

**Fixed on 2026-08-02.** In the walk-forward fit of the regime detector a failed fit left only a warning, and in one case not even that. With every fit failed the function returned uniform probabilities, as if they were an estimate. Now zero successful fits stop the run, a share of failures above `max_fit_failure_ratio` (default 0.5) stops it too, and the diagnostics are in `last_fit_diagnostics`. Tests in `tests/test_regime_fit_guard.py`.

## 8. Still open

- **Windows generated on the fly.** `create_windows` writes every bar 120 times: 3.3 GB on disk for 66k bars. A dataset that indexes the bar matrix would avoid it, but would change the npz format, which is the contract between `01`, `02` and the judges.
- **Several seeds in parallel on the same GPU.** Not measured. The limit is RAM rather than video memory.
- **Not verified:** `torch.compile` on N-HiTS and TCN+Mamba, and on the Student-t branch, which uses `spectral_norm`; inference times on the VPS CPU.

## 10. Clip bounds on distinct bars: tested and not adopted

The clip bounds are the 0.1 and 99.9 percentiles of each feature, computed on 6.2 million rows that are 52,358 distinct bars repeated up to 120 times. Computing them on the distinct bars takes 0.16 s instead of 31 s.

- **The obvious reconstruction is silently wrong.** `create_windows` discards windows with missing values, so the training tensor is made of 4 contiguous blocks, not one. Handling the blocks, the reconstruction is bit-identical: the expanded tensor contains no extra information, it only under-weights 952 bars at the edges (1.82%).
- **The two estimates are indistinguishable.** In a bootstrap over bars the median z is 0.008, and only 9 bounds out of 208 differ by more than one standard deviation. Downstream, 0.145% of the cells are clipped differently.
- **Why not adopted.** It would save 1.9% of training time, depend on a block structure that changes with every rebuild of the dataset, and alter `PipelineState`. If it is ever needed, the right place is `01_download_data.py`, where the bar matrix already exists.

⚠ **It holds in any case:** the bounds rest on about 52 thousand observations, not on 6.2 million. The bootstrap standard deviation of the upper bound is 0.036, with a median feature IQR of 1.004. Probe: `scripts/archive/perf_probe/test_clip_bounds_correctness.py`.
