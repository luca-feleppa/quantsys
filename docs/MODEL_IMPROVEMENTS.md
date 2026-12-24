🇬🇧 English · [🇮🇹 Italiano](MODEL_IMPROVEMENTS.it.md)

# QUANTSYS — Model improvements

Only what is still open: implemented and off by default, or never started. What is in use is documented in [THEORY.md](../THEORY.md) and [START.md](../START.md); the outcomes of closed gates are in THEORY.md §12; the remaining work of the volatility line is in [ROADMAP_VOL_BOOK.md](ROADMAP_VOL_BOOK.md). This document authorizes no experiment: each one needs its own pre-registration.

---

## A3 — Regime-MoE (mixture of universes)

**State: implemented, off by default, parked.** Run on 2026-07-19 with **no conclusion**: on val, regime r1 had 657 observations against the 800 required. The descriptive effect was −2.02%, below the 3% threshold. To reopen it three things are needed:

1. a sample with enough observations in every regime: on the current val the count alone decides the outcome in advance;
2. a new rationale: the original one (a short-vol edge concentrated in the Trending regime) was withdrawn on 2026-12-22;
3. a regenerated `regime_probs.parquet`: in training the heads saw labels whose meaning changed between refits ([THEORY.md](../THEORY.md) §4).

**How it works.** A shared iTransformer backbone and three output heads, one per regime, mixed by an external causal gate: the filtered probabilities of `RegimeMarkovBTC`, never learned.

- **Activation.** Key `model.head_type`: absent or `"single"` is the historical path, bit-identical; `"regime_moe"` turns the heads on. Example in `config/arch/itransformer_regime_moe.yaml`, never in `config/default.yaml`.
- **Mixing.** Quantile path: gate-weighted average of each level, then a monotone re-sort. Student-t path: law of total variance, `σ²_mix = Σ g_k·σ²_k + Σ g_k·(μ_k−μ_mix)²`. ⚠ The quantile path, the one in production, has no term for the disagreement between the heads: a QLIKE gate there measures the centre of the forecast, not the calibration of σ.
- **Causality.** `quantsys/model/regime_gate.py` aligns with a backward `merge_asof` on **availability** time: row `t` of the parquet holds bar `[t, t+1h)`, so the index is shifted by one hour. Regimes older than 168 hours give a uniform gate, and more than 20% of stale rows stop the run.
- **Mandatory input.** In evaluation the gate must be passed: without it the model stops with an error. The uniform fallback exists only in training.
- **Exclusions, all with an explicit stop.** iTransformer only; not together with the learned MoE (`n_output_experts > 1`), `use_revin` or `--distill`; not in `02b_walkforward_validate.py`.
- **Tests.** `tests/test_regime_moe.py`, CPU only. The judge `scripts/vol/dev_vols_qlike.py` already reads `head_type` from the model's `config.json`.

---

## A7 — Greeks-aware risk layer

**State: skeleton, not wired into `04b`.** `quantsys/trading/greeks_risk.py` holds caps on vega, delta and gamma, a circuit breaker on vega losses with hysteresis, and a conservative simulation of the inverse margin, still to be validated against the venue. Tests in `tests/test_greeks_risk.py`. The delta-hedged gate, closed FAIL on 2026-08-11, authorizes neither the use of this layer nor sizing on the HAR q90: a separate decision and pre-registration are needed.

---

## CUDA kernel for the Mamba branch

**State: not started; concerns speed only.** `quantsys/model/tcn_mamba.py` computes the selective scan in plain PyTorch (`SimplifiedMambaBlock._parallel_scan_chunk`). The `mamba-ssm` package offers a fused CUDA kernel; the expected speed-up, 3-5× on the Mamba branch, is an estimate and was not measured here. On Windows it requires the CUDA Toolkit matching `torch.version.cuda` and the MSVC build tools, and the existing checkpoints would not be compatible. It makes sense only if TCN+Mamba goes back to being retrained often: today it is not on the volatility line.
