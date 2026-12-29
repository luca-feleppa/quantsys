🇬🇧 English · [🇮🇹 Italiano](ROADMAP_VOL_BOOK.it.md)

# ROADMAP — Vol Book: Status and remaining work

**Reconciled on 2026-12-24.** Current queue and binding preregistrations: [STATUS.md](../STATUS.md), opening sections. This file retains useful IDs and remaining work; it authorizes no training, live changes or new gate readings. Full outcomes remain in [THEORY.md](../THEORY.md) §12 and the status history.

## Current priorities

**One gate is open, CONF1:** the average of network and trees without macro, frozen weights, on data from 2026-10-22 on; a single reading after 2027-10-23. Nothing else in this file is running.

**The operational arm stops with the VPS**, stopped from 2027-01-12, with the contract ending on 02-13 (D-26, D-39 and D-70 in [DECISIONS](DECISIONS.md)). FT1, the test of the adaptive structure, was therefore **not started** (D-08): it needs 16 weeks of continuous execution. Its judge is in the code (`scripts/vol/ft1_execution_judge.py`), and the defect that would block it is documented: a rejected leg leaves the earlier legs uncompensated. The items below marked with `04b` need a new host before they can be tested.

**What the closed gates leave.** The model adds information to the 30h ATM volatility (D1-bis PASS), but against implied volatility on test the gain is not material (ENC2), and none of the strategies tested pays its costs (STRAT1, STRAT2). E1 stage 2 and ENC1 closed with no conclusion: no second readings.

## Retained work

| ID | Status and constraint | Source |
|---|---|---|
| A3 / A3-bis | Regime-MoE **run on 07-19**, no conclusion: r1=657<800. Parked; A8-BIS failed, so that reopening branch lapsed. New sample and preregistration required before reconsideration. | [Implementation](MODEL_IMPROVEMENTS.md), STATUS 19–20/07 |
| A7 | Greeks-risk skeleton not wired. The hedged FAIL authorizes neither critical-path integration nor HAR-q90 sizing; a separate design decision is needed. | MODEL_IMPROVEMENTS, THEORY §12.2 |
| A9 | Parallel N-HiTS MaxPool implemented-inert; no documented PASS. Not an automatic reopening of the closed training class: a new hypothesis and preregistration are required. | `config/arch/nhits.yaml`, `tests/test_nhits_maxpool.py`, STATUS |
| A13 / A13a | Pin-close and gamma cap inert. Pin-close parked: useful unit = triggers, historical design n_trig≥20; choose paired offline or executed forward evaluation. Inconclusive E1 neither promotes nor automatically downgrades the lever. | STATUS, `04b --pin-close-hours/--pin-close-band` |
| A14 | Vega sizing inert (`--size-mode vega`, `--size-vega-target`). Do not activate based on the old post-v1 checklist: a new decision and preregistration on the current design are required. | STATUS, `04b` |
| MacroNormalizer | Pin implemented-inert (`--macro-norm` on 04b and replay), declared reference 20260730. Normalizer pinning and parquet promotion are separate decisions; no activation is assumed. | [START](../START.md), STATUS 31/07 and current status |
| B1 / L2 | Stage 1 inconclusive because the positive control failed. No automatic h=3 reopening. At h=30 the design needs n_eff=216; on 2026-12-22 it was 124.1, and the collector stops with the VPS in mid-January 2027, so the sample will not be reached without a new host. | STATUS 10/08 and current status |
| CAFN | Parked, low prior; reopen only with a revised scope and gate. | [START](../START.md), STATUS 20/07 |
| Replay C1 | The old checklist left the full comparison on future overlapping live/replay ticks pending after funding refresh. Do not confuse it with C2 refactor parity; retain it for reconciliation before claiming complete coverage. | STATUS 18/07 |
| Dashboard | D1–D5 and the display part of D6: proposals, not preregistrations. No view may compute statistics on the reserved sample. | [DASHBOARD_IMPROVEMENTS](DASHBOARD_IMPROVEMENTS.md) |

## Exhausted items removed from the queue

| ID | Outcome |
|---|---|
| v1 n=20 / n=30 | FAIL 0/3 on 07-18 and 07-30; samples and caveats are in the history. |
| A1 / B2, hedge v2 | FAIL 2/3 on 08-11: variance −55.3%, drag −0.647 SE beyond −0.25 budget; 76% fees. Wind-down completed on 08-13. |
| A12, WW band | Inert code; pre-v2 comparison found no dominance, fixed 0.30 selected. No new activation authorized. |
| A8-BIS / B4-bis / A10 | Mixup FAIL 07-20; DVOL-feature FAIL 07-23; sparsity FAIL 07-30 with manipulation check passed. Training class closed. |
| A4 / C1–C3 | HAR-CJ inputs do not reopen the training class. Smearing not adopted; HAR-C baseline adopted; HAR-CJ respecification exhausted. |
| MFIV | Derivation completed; comparator v2 FAIL 08-18, n=41. ATM remains comparator, MFIV diagnostic; no v3. |
| C2 / C4 infrastructure | 2ter refactor and greeks+sync completed on 07-18, documented in README/START/THEORY. |
| R1 | No longer a task to run on 08-04: use the outcome and provenance constraints in STATUS/THEORY, with no implied model promotion. |
