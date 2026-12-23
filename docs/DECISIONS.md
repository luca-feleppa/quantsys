🇬🇧 English · [🇮🇹 Italiano](DECISIONS.it.md)

# Decision log

Each entry: what was decided, why, on what evidence, what was discarded, how to go back. Full outcomes are in [THEORY.md](../THEORY.md) §12.3-bis.

## 2026-12-22

**D-01 · Fix the live window and withdraw D1.** Live forecasts ended 30 hours before the last candle. *Evidence:* the live window equals (difference 0.0) the training window labelled 29 bars earlier. *Discarded:* leaving D1 published with a note, because its "regime" conclusion was false. *Back:* `git revert 7cdceb4 ef5d8a4`.

**D-02 · Do not recompute the verdicts of v1, hedged v2, MFIV v2 and E1.** They stay closed, with an erratum: they judge the system as it was running. *Why:* redoing them with known outcomes would be a second reading of the same sample. The underlying question already has a pre-registered answer (D1-bis, ENC2). *Discarded:* retroactive recomputation.

**D-03 · Rebuild 30h implied vol from the public Deribit archive.** *Why:* it takes the sample from 4 to 18 months, for free. *Evidence:* against the recorded series, coverage 98.9%, bias +0.2%, correlation 0.983. The estimator was chosen on these numbers only, without looking at outcomes. *Limit:* IV from trades, not quotes. *Back:* delete `data/deribit_trades_hist/` and `data/iv_hist/`; no production path reads them.

**D-04 · Test five strategies together, as one family.** *Why:* more roads raise the chance of finding a good one, but also of a false positive; declaring them together with Holm over 5 controls the second effect. *Outcome:* none passes. *Discarded:* model-driven vol targeting, because its expected benefit is smaller than what can be detected.

**D-05 · Do not use the model as a signal against implied vol.** *Evidence:* ENC2 test, ratio 0.975 against the required 0.95. *A consequence declared before the numbers.* For 30h options the reference forecaster is implied vol alone: HAR-C does not improve it (1.002).

**D-06 · Recent retrain (RT1), sandboxed and pre-registered.** *Why:* the gain over implied vol is strong on val and weak 9-17 months after training. *Discarded:* new architectures before knowing whether model age matters. *Outcome:* FAIL, ratio 1.007. The frozen model stays in use; no periodic retrain.

**D-07 · Speed up training by keeping the dataset on the GPU** (`QUANTSYS_GPU_DATA=1`, off by default). *Evidence:* 20.3 → 14.5 ms per step, 27 → about 13 s per epoch. *Limit:* the batch order changes, so runs are not bit-identical to the classic path.

**D-08 · Do not start FT1.** *Why:* it needs 16 weeks of 24/7 execution and the VPS stops in mid-January 2027. The rejected-leg defect stays open and documented: code that will not run is not fixed. *Back:* a new host and a new explicit instruction.

**D-09 · Reserve the data from 2026-10-22 on.** The pre-registration said 10-20, but D1-bis inherited D1's window and read targets up to 10-21 18:00 (without them: β 0.784, t 4.63, same outcome). The start moves forward, never back. The data hold the fall from 82k to 45k and no outcome has been looked at. They serve to confirm one final candidate. *Back:* impossible once read.

**D-10 · Fix `01_update_data.py`.** `target_type` was missing: a full update would have replaced the variance dataset with a returns one. A test now compares the arguments of the two scripts.

**D-12 · Have the fixes checked by an independent review and by mutations.** An independent recomputation confirms ENC2 val and D1-bis and finds no lookahead. It also showed that the tests did not cover the call sites: 11 defects reintroduced on purpose are now all caught.

**D-11 · VPS shutdown plan.** (1) Deploy the fix, done on 12-22 at 19:23 UTC: the last weeks produce correct forecasts, as a separate sample. (2) One week before the end: stop `04b` right after a settlement, with no open position. (3) Full pull and comparison of per-day counts between VPS and home. (4) Delete credentials, keys and data from the VPS. (5) Revoke the testnet API key if no longer needed. After shutdown, candles, DVOL and option trades can still be downloaded later; the bid/ask chain and the L2 book **are lost**. The collectors are not moved to the home PC: they would have gaps at every power-off and no open experiment uses them.

**D-13 · Close STRAT2 with no variants.** *Evidence:* 0 of 5; the best (average of the rules) has p 0.031 against Holm's 0.010 and t 0.57 from 2025. *Why:* a favourable but non-significant sign invites tuning windows and weights, which would be a new family chosen on seen numbers. *Discarded:* spending the reserved sample on X4 or X5, because it belongs only to a candidate that has passed its gate. *Undo:* a new pre-registration with a different hypothesis.

**D-14 · Add the compiled regime fit, without switching production to it.** *Evidence:* same regime in 99.1% of hours, full history in about 3 minutes instead of ~3 hours; the only block that differs is a collapsed solution in the stored file. *Why off by default:* regenerating the file changes the meaning of the labels, so it is a separate choice. No C/C++ or Rust compiler was installed: the C prototype was as fast as Numba. *Back:* `macro.regime_fit_backend: "statsmodels"`, which is the default.

**D-15 · Regenerate the production regime file with the compiled fit.** Requested by the user on 2026-12-22. *Evidence:* same index and format, continuation from the checkpoint identical bit by bit, labels in volatility order in 32 blocks of 32 (before: three different orders). *Effect:* none on the volatility forecasts, which do not read regimes. *Back:* the three previous files are in `data/regime_backup_2026-12-22/`.

**D-16 · Withdraw "Trending-driven" and correct the size of the historical premium.** *Evidence:* labels pooled across refits (38% of trades misnamed) and two simulated premiums of 8.1 and 4.0 BTC against a median of 0.024. *Discarded:* publishing the reversed regime ordering, because it rests on the same two trades. *Still open:* a bounded pricer, to replace the post hoc exclusion.

**D-17 · Retrain the canonical model on causal macro with 20 seeds per arm (CM1).** *Why:* the published weights come from a single draw of 5 seeds and from macro data one day early; in FAM3 the seed error was 4.6%. *Rule:* the band is re-expressed whatever the sign, so there is no selection. *Discarded:* a single 5-seed retrain, because it could not tell the correction from chance. *Undo:* delete `data/sandbox_cm1`; production does not change.

**D-18 · A bounded pricer for the historical short-vol backtest, written before re-running it.** *Why:* the BTC premium was the mean of `(K−S)/S`, which has no upper bound. The correct price changes numeraire: `E[(K−S)+]/S₀` for the put, put-call parity for the call, an exact martingale drift at every step. No parameter to choose. *Fixed with it:* delivery at 08:00 instead of 09:00, volatility of the first bar held. *Reading declared beforehand:* mean and 90% block interval over **all** trades are published whatever the sign, replacing the post hoc exclusion (0.0030). *Interpretation declared beforehand:* at zero VRP a positive mean measures how much the simulator overprices, not a premium paid by the market; the market side is the ratio to the implied vol observed from 2024-11. *Expected:* straddle between 0.002 and 0.0035, no premium above 0.5. *Discarded:* capping premiums at a threshold, because it would be chosen after seeing outcomes. *Undo:* `git revert`.

**Outcome of D-18.** Straddle 0.0023 (within the expected range), largest premium 0.18. Unexpected: against 111 real chains the simulator overprices the straddle by 1.24 times and the strangles by more than 2, so the historical strangle premium is withdrawn as evidence.

**D-19 · Three gates in parallel while CM1 trains: HV1, TAB1, DIR2.** *Why:* HV1 confirms or closes the only positive reading left from DIR1 (outcome: FAIL). TAB1 asks whether a CPU model is enough in place of the network, a comparison never made. DIR2 retries direction changing only execution, because with zero maker fees break-even falls below the 4 bps gross measured. *Discarded:* other neural architectures, because FAM3 and RT1 found no room there. *Declared risk:* these are separate families on the same day, so a marginal PASS must be confirmed on the reserved sample.

**D-20 · Stop CM1 halfway and redo it on macro at publication dates.** *Evidence:* an independent review found, and a check on the data confirmed, that 34 FRED columns came in before publication. *Why now:* no outcome had been read, so the amendment cannot be chosen on the numbers. *Fixed together:* TAB1 used one bar more than the network; the judges now stop when seeds are missing instead of consuming the reading; the downloader's network errors no longer print the URL with the key. *Added:* WIN1, because the same review showed that the network ignores one hour already known. *Discarded:* measuring the effect on the old weights now, because CM1 measures it with 20 seeds. *Cost:* 15 minutes of GPU thrown away. *Back:* `git revert`; the production `data/macro_*.parquet` were not touched.

**D-21 · Freeze the candidate today and pre-register its confirmation (CONF1).** *Why now:* the weights are fixed before there is any reason to choose them, and every month of waiting would be a month of sample lost. *Choices:* three hypotheses in a fixed order, instead of Holm, because they answer questions in sequence and none loses power; a single reading at 12 months, because at 6 the network alone would have 34-66% power. *Macro-free candidate:* CM1 did not show macro to be useful, and an independent review showed that a discontinued FRED series would have blocked or distorted the reading. *Fixed from the same review:* a missing candle no longer stops the judge, a silent funding source does. *Discarded:* reading the two months already available, because they are too few. *Also decided:* WIN1 and DIR2 closed with no variants. *Back:* before the reading the gate can be withdrawn, stating so.

## 2026-12-23

**D-22 · Try the recipe on ten other coins (PAN1).** *Why:* it is the only sample never read that is available before October 2027, and training on several coins is the only lever with far more data at almost no cost. *Choices:* universe fixed by 2021-2024 volumes, before the evaluation period; a single series of average losses, because ten tests on correlated coins would count the same evidence ten times. *Discarded:* training the network on several coins before knowing whether pooling helps the trees, which take minutes. *Limit:* it is not another period, so it does not anticipate CONF1. *Back:* delete `data/pan1`; production does not change.

**Outcome of D-22.** The claim stays stated for BTC only, because the frozen weights do not beat HAR-C elsewhere. The common model passes but is not adopted for BTC: it does not help there. An independent review before the reading found 26 hours of DOGE dominating the common model's loss: removed by an amendment, with the fit interrupted.

**D-23 · Do not fix `open_straddle` in `04b`.** *Why:* a serious fix needs the journaled executor and a deploy, the service closes in mid-January 2027 and the defect was never observed. *Back:* if `04b` gets a new host, it is the first thing to do.

**D-24 · Copy of `data/conf1/frozen` on a second disk.** *Why:* it was the only one, and without it CONF1 cannot be read. *Evidence:* the hashes of the copy match the committed ones. Local only.

**D-25 · Make step 3 of D-11 verifiable.** *Why:* chain and L2 book cannot be regenerated and deleting the VPS is final; comparing counts by hand does not prove that every row is at home. *How, with the services stopped:* `pull_vps_data.ps1 -Days 400`, then the same with `-NoMerge`, then `python scripts/vps/verify_vps_pull.py`: delete only if it exits with 0. *Evidence:* tried on 12-23 on the last two days, it flags only the file still being written.

**D-26 · Shutdown calendar: the VPS contract ends on 2027-01-14** (date given by the user on 12-23). (1) **Thursday 01-07:** stop `04b` right after the 08 UTC settlement, with no open position. (2) **Tuesday 01-12:** stop the collectors, last full pull and the check of D-25. (3) **Wednesday 01-13:** delete credentials, keys and data, only if the check succeeds. *Why this way:* the collectors run until the last useful moment, because chain and book cannot be regenerated, and one spare day is left if the check finds a hole. Every step on the server needs the user's instruction.

**D-27 · Retry the common model on coins never seen, with the crash inside the statistic (UNI1).** *Why:* PAN1's PASS holds for coins present in training and for months without the crash, and that exclusion favoured it. A gate that can refute it is worth more than one that repeats it. *Choices:* no val, because nothing is chosen; fixed order, because the second question makes sense only if the first passes. *Discarded:* training a network on several coins: on BTC pooled training does not help, and the project forecasts BTC. *Back:* delete the files of the ten coins in `data/pan1`.

**Outcome of D-27.** The gate refuted the extension: 1.044 against HAR-C. A check of the counts before pre-registering avoided a serious error: one coin lacked a candle right in the crash, and intersecting the coins would have removed those days for all. *Not opened:* a gate to "repair" the crash with a cap or a switch to HAR, because the rule would be chosen on a single event already seen.

**Update of D-25 and D-26 (12-23).** Full check run ahead of time, 30 minutes of download: 488 files, 47.5 million rows, missing only today's rows born after the merge. **On 01-12 the final check stays at `-Days 400 -NoMerge`** (~30 minutes). *Corrected the same day:* this used to say that 30 days were enough because closed files no longer change. That is true on the server, not at home: the check only looks at files inside the window, so an old file lost or damaged at home after 12-23 would exit with 0 the day before the deletion.
