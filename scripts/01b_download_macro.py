"""
Script 01b — Macro data download + session-based regime construction (Asia/EU/US).
Run ONCE after 01_download_data.py.
The macro data is then used automatically by 02_train.py.

PyCharm run configuration:
  Script: scripts/01b_download_macro.py
  Working dir: <project root>

FRED API key (free):
  1. Go to https://fred.stlouisfed.org/docs/api/api_key.html
  2. Sign up (free)
  3. Put the key in config/default.yaml → macro.fred_api_key
  Without a key: it still works, but with a tighter rate limit.
"""
import argparse
import logging
from pathlib import Path

import numpy as np
import pandas as pd

from quantsys.utils import load_config, setup_logging, ensure_dirs
from quantsys.utils.atomic_save import atomic_save_npz, atomic_save_parquet
from quantsys.macro import (
    FREDDownloader, MacroFeatureBuilder,
    FRED_SERIES, YFINANCE_TICKERS, fetch_yfinance,
)
from quantsys.macro.regime import (
    RegimeMarkovSwitching, RegimeSession, RegimeMarkovBTC, MacroNormalizer,
)

setup_logging()
log = logging.getLogger("quantsys.script.01b")


# regime section (step 4) — shared between full pipeline and --regime-only.
# The detector ignores df_macro (reads raw_candles.parquet): accepts None.
def run_regime_detection(mcfg: dict, out: Path, df_macro=None) -> pd.DataFrame:
    n_regimes = mcfg.get("n_regimes", 3)
    log.info("Regime detector: Markov-Switching su realized vol BTC oraria ...")
    regime_model = RegimeMarkovBTC(n_regimes=n_regimes)
    regime_model._engine.fit_backend = mcfg.get("regime_fit_backend", "statsmodels")
    try:
        # walk-forward cadence from config (hmm_burn_in_days/hmm_retrain_days):
        # on multi-year histories the expanding refit is O(t) — see comment in default.yaml.
        regime_df = regime_model.fit_predict_walkforward(
            df_macro,
            burn_in_days = mcfg.get("hmm_burn_in_days", 30),
            retrain_days = mcfg.get("hmm_retrain_days", 90),
        )
        # same filename as MS for backward compat (consumers untouched).
        hmm_path = out / "regime_hmm.pkl"
        regime_model.save(str(hmm_path))
        log.info(f"RegimeMarkovBTC salvato → {hmm_path}")

        regime_path = out / "regime_probs.parquet"
        atomic_save_parquet(regime_df, regime_path)
        log.info(f"Probabilità regime → {regime_path}")

        # B7 — also persist the walk-forward chain checkpoint: enables the
        # incremental refresh (--regime-incremental, minutes vs hours).
        # Non-fatal on failure: the full rebuild stays valid without a checkpoint.
        try:
            chain = regime_model._engine._wf_state
            if chain is not None and len(regime_df):
                ckpt = regime_model.build_wf_checkpoint(chain, regime_df.index[-1])
                regime_model.save_wf_checkpoint(ckpt, str(out / "regime_wf_checkpoint.pkl"))
        except Exception as e:
            log.warning(f"Checkpoint walk-forward NON salvato ({e}) — "
                        f"l'incrementale richiederà un bootstrap.")

        # regime distribution analysis (post 30d=720h burn-in)
        post = regime_df[~regime_df["regime_burn_in"]] if "regime_burn_in" in regime_df else regime_df
        counts = post["regime_dominant"].value_counts().sort_index()
        print("\n  Distribuzione regimi Markov-Switching su realized vol BTC (hourly UTC, post burn-in):")
        for r, cnt in counts.items():
            pct = cnt / len(post) * 100
            bar = "█" * int(pct / 2)
            print(f"    Regime {r}  {cnt:>5} ore  ({pct:5.1f}%)  {bar}")
        print()

    except Exception as e:
        log.warning(f"RegimeMarkovBTC fallito ({e}) — fallback a DataFrame vuoto")
        regime_df = pd.DataFrame()
    return regime_df


# incremental regime refresh (B7): existing checkpoint + parquet → append of the
# new bars only. FAIL-FAST on any inconsistency (no swallow-all try/except like
# the full rebuild: a wrong append would poison the parquet).
def run_regime_incremental(mcfg: dict, out: Path) -> int:
    import pickle
    n_regimes   = mcfg.get("n_regimes", 3)
    ckpt_path   = out / "regime_wf_checkpoint.pkl"
    regime_path = out / "regime_probs.parquet"
    if not ckpt_path.exists():
        raise RuntimeError(
            f"{ckpt_path} assente: lancia prima --regime-bootstrap-checkpoint "
            f"(o un full rebuild --regime-only, che ora lo salva)."
        )
    if not regime_path.exists():
        raise RuntimeError(f"{regime_path} assente: serve un full rebuild (--regime-only).")

    probs_old = pd.read_parquet(regime_path)

    # checkpoint↔parquet coherence BEFORE running: checkpoint n_bars must match
    # the parquet rows (a crash between the two saves misaligns them); same for
    # config cadence vs the one frozen in the checkpoint.
    with open(ckpt_path, "rb") as f:
        _ck = pickle.load(f)
    if int(_ck["chain"]["n_bars"]) != len(probs_old):
        raise RuntimeError(
            f"Checkpoint (n_bars={_ck['chain']['n_bars']}) ≠ parquet "
            f"({len(probs_old)} righe): rilancia --regime-bootstrap-checkpoint."
        )
    # anti-stale guard (audit MINOR-1): the checkpoint's filtered posterior
    # MUST match the parquet's last row bit-for-bit (by-construction invariant
    # of the run that wrote both). A rebuild re-run on the SAME span crashing
    # between the two saves would pass the n_bars check but not this one:
    # different chains → poisoned append avoided.
    _prob_cols = [f"regime_prob_{i}" for i in range(_ck["n_regimes"])]
    if not np.array_equal(np.asarray(_ck["chain"]["last_filtered"]),
                          probs_old[_prob_cols].iloc[-1].values):
        raise RuntimeError(
            "Checkpoint STALE: posteriore filtrato ≠ ultima riga del parquet "
            "(catena di un run diverso — crash tra i due save?): rilancia "
            "--regime-bootstrap-checkpoint."
        )
    cfg_burn, cfg_ret = mcfg.get("hmm_burn_in_days", 30) * 24, mcfg.get("hmm_retrain_days", 90) * 24
    if (int(_ck["chain"]["burn_in_bars"]), int(_ck["chain"]["retrain_bars"])) != (cfg_burn, cfg_ret):
        raise RuntimeError(
            f"Cadenza checkpoint (burn={_ck['chain']['burn_in_bars']}h, "
            f"retrain={_ck['chain']['retrain_bars']}h) ≠ config ({cfg_burn}h, {cfg_ret}h): "
            f"cadenza cambiata → full rebuild richiesto."
        )

    regime_model = RegimeMarkovBTC(n_regimes=n_regimes)
    # expected_index (audit MINOR-2): validates that the hourly aggregation of
    # the old span reproduces EXACTLY the parquet index (in-place candle
    # history revisions → fail-fast, not just the boundary).
    df_new, ckpt = regime_model.continue_from_checkpoint(
        str(ckpt_path), expected_index=probs_old.index,
    )
    if len(df_new) == 0:
        log.info("Nessuna barra nuova oltre il checkpoint: parquet già aggiornato.")
        return 0

    combined = pd.concat([probs_old, df_new])
    # append invariants: strictly increasing index, zero duplicates.
    if combined.index.has_duplicates or not combined.index.is_monotonic_increasing:
        raise RuntimeError("Append incoerente (duplicati o index non monotono): abort.")

    # parquet→checkpoint order: a mid-crash leaves at worst a stale checkpoint
    # (caught by the n_bars check next run), NEVER a parquet ahead.
    atomic_save_parquet(combined, regime_path)
    log.info(f"Probabilità regime (append {len(df_new)} righe) → {regime_path}")
    regime_model.save_wf_checkpoint(ckpt, str(ckpt_path))
    return len(df_new)


# Refuses a table without columns that the file it replaces has: a series that fails to download is
# skipped with a warning, and the model would silently receive a different macro block.
def assert_no_lost_columns(tables: dict, allow: bool) -> None:
    lost = {}
    for path, columns in tables.items():
        if not path.exists():
            continue
        if path.suffix == ".npz":
            with np.load(path, allow_pickle=True) as z:
                old = z["macro_feature_names"].tolist() if "macro_feature_names" in z.files else []
        else:
            old = pd.read_parquet(path).columns
        missing = [str(c) for c in old if c not in set(columns)]
        if missing:
            lost[path.name] = missing
    if not lost:
        return
    msg = "colonne macro presenti nei file attuali e assenti dal nuovo download: " + "; ".join(
        f"{k}: {', '.join(v)}" for k, v in lost.items())
    if not allow:
        raise SystemExit(f"[ERRORE] {msg}\nNessun file è stato riscritto. Riprova, oppure conferma la "
                         f"perdita con --allow-missing-series.")
    log.warning(f"--allow-missing-series: {msg}")


# macro pipeline — download FRED/yfinance, MS regime, normalizer, merge into NN dataset
def main():
    # Windows console defaults to cp1252 — unicode banner chars (═, ✓, █)
    # crash the print. Reconfigure UTF-8 (same fix as 01/02/04).
    import sys as _sys
    for _stream in (_sys.stdout, _sys.stderr):
        try:
            _stream.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass

    # --regime-only regenerates ONLY regime_probs.parquet + regime_hmm.pkl (the detector
    # reads raw_candles.parquet, ignores df_macro). Skips FRED/yfinance download,
    # MacroNormalizer refit, PipelineState update and npz merge: no artifact consumed
    # by production models is touched. Default (no flag) = full pipeline, bit-identical.
    parser = argparse.ArgumentParser(description="01b — macro download + regime detection")
    # the three regime modes are mutually exclusive (default with no flag = full pipeline).
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--regime-only", action="store_true",
                      help="rigenera solo il regime detector (skip macro/normalizer/npz) "
                           "/ regenerate only the regime detector")
    mode.add_argument("--regime-incremental", action="store_true",
                      help="B7: estende regime_probs.parquet alle sole barre nuove dal "
                           "checkpoint (minuti, 0-1 fit MLE) / extend to new bars only")
    mode.add_argument("--regime-bootstrap-checkpoint", action="store_true",
                      help="B7: ricostruisce il checkpoint walk-forward da pkl+parquet "
                           "esistenti con golden test integrato (1 fit MLE, no rebuild) "
                           "/ rebuild the checkpoint from existing artifacts")
    # 2026-07-19 — macro refresh WITHOUT touching the regime: the full rebuild
    # (~3h) REMAPS the labels (index semantics not fixed across runs) and would
    # break comparability with already-judged experiments; new bars are handled
    # by --regime-incremental (label-preserving). Inert by default.
    mode.add_argument("--skip-regime", action="store_true",
                      help="pipeline macro completa ma regime detector INTATTO "
                           "(regime_probs/regime_hmm non toccati) / full macro "
                           "pipeline but regime detector left untouched")
    parser.add_argument("--allow-missing-series", action="store_true",
                        help="accetta tabelle macro con meno colonne di quelle attuali "
                             "/ accept macro tables with fewer columns than the current ones")
    args = parser.parse_args()

    cfg   = load_config("config/default.yaml")
    mcfg  = cfg.get("macro", {})
    dcfg  = cfg["data"]
    out   = Path(dcfg["output_dir"])
    ensure_dirs(str(out))

    fred_key  = mcfg.get("fred_api_key", None)
    start     = mcfg.get("history_start", "2018-01-01")
    n_regimes = mcfg.get("n_regimes", 3)

    print(f"""
{'═'*60}
  01b · DOWNLOAD DATI MACRO{' · MODE: --regime-only' if args.regime_only else ''}
  Periodo    : {start} → oggi
  FRED key   : {'✓ configurata' if fred_key else '⚠ non configurata (rate limit)'}
  N. regimi  : {n_regimes}
{'═'*60}
""")

    # --regime-incremental path (B7): append new bars from the checkpoint, then exit.
    # Fail-fast: exceptions PROPAGATE (exit != 0), no silent fallback.
    if args.regime_incremental:
        n_new = run_regime_incremental(mcfg, out)
        # with 0 new bars NO file is written (early return).
        files_line = (f"""  File aggiornati in {out}/:
    ✓ regime_probs.parquet   (append)
    ✓ regime_wf_checkpoint.pkl""" if n_new else
                      "  Nessun file toccato (parquet già alla frontiera candele).")
        print(f"""
{'═'*60}
  01b · REGIME-INCREMENTAL · COMPLETATO
{'═'*60}
  Barre nuove appese  : {n_new}
{files_line}
  ⚠ regime_hmm.pkl NON aggiornato (fit finale full-sample: solo il
    full rebuild --regime-only lo rigenera; predict_proba lo usa live).
{'═'*60}
""")
        return

    # --regime-bootstrap-checkpoint path (B7): one-off, rebuilds the checkpoint from
    # existing artifacts and validates it against the parquet (golden). Exit != 0 on FAIL.
    if args.regime_bootstrap_checkpoint:
        regime_model = RegimeMarkovBTC(n_regimes=n_regimes)
        report = regime_model.bootstrap_wf_checkpoint(
            hmm_path        = str(out / "regime_hmm.pkl"),
            parquet_path    = str(out / "regime_probs.parquet"),
            checkpoint_path = str(out / "regime_wf_checkpoint.pkl"),
            burn_in_days    = mcfg.get("hmm_burn_in_days", 30),
            retrain_days    = mcfg.get("hmm_retrain_days", 90),
        )
        print(f"""
{'═'*60}
  01b · REGIME-BOOTSTRAP-CHECKPOINT · COMPLETATO (golden PASS)
{'═'*60}
  Barre validate replay : {report['n_validated']}  (da t={report['last_retrain']})
  max|Δprob| vs parquet : {report['max_diff']:.3e}  (bit-exact: {report['exact']})
  File generato in {out}/:
    ✓ regime_wf_checkpoint.pkl
{'═'*60}
""")
        return

    # --regime-only path: step 4 (regime) only, then exit. No macro/npz/state file touched.
    if args.regime_only:
        regime_df = run_regime_detection(mcfg, out, df_macro=None)
        if regime_df.empty:
            raise SystemExit("[ERRORE] --regime-only: regime detector fallito, causa nel warning sopra.")
        n_rows = len(regime_df)
        last_ts = regime_df.index.max() if n_rows else "n/d"
        # (audit MINOR-5) checkpoint banner conditional on the actual save
        # outcome (failure is non-fatal but must NOT be reported as "✓"):
        # fresh = exists and is coeval/newer than the just-written parquet.
        _ck, _rp = out / "regime_wf_checkpoint.pkl", out / "regime_probs.parquet"
        ckpt_line = (
            "✓ regime_wf_checkpoint.pkl  (B7: abilita --regime-incremental)"
            if _ck.exists() and _rp.exists()
               and _ck.stat().st_mtime >= _rp.stat().st_mtime - 5
            else "⚠ regime_wf_checkpoint.pkl NON salvato o STALE (warning nel log) "
                 "— per l'incrementale: --regime-bootstrap-checkpoint"
        )
        print(f"""
{'═'*60}
  01b · REGIME-ONLY · COMPLETATO
{'═'*60}
  Regimi (Markov-BTC) : {n_regimes} su realized vol BTC oraria
  Righe orarie        : {n_rows}  (ultima: {last_ts})

  File generati in {out}/:
    ✓ regime_hmm.pkl
    ✓ regime_probs.parquet
    {ckpt_line}

  ⚠ Macro features / normalizer / lstm_dataset.npz NON toccati (by design).
{'═'*60}
""")
        return

    # 1. download macro series from FRED
    log.info("Download serie FRED ...")
    fred    = FREDDownloader(api_key=fred_key)
    df_fred = fred.fetch_all(FRED_SERIES, start=start)

    # 2. download market data (indices, VIX, USD, ...) via yfinance
    log.info("Download dati mercato (yfinance) ...")
    df_yf = fetch_yfinance(YFINANCE_TICKERS, start=start)
    if df_yf.empty:
        log.warning("yfinance vuoto — controlla la connessione o installa yfinance.")

    # 3. macro feature engineering (combines FRED + yfinance)
    log.info("Costruzione macro features ...")
    builder  = MacroFeatureBuilder()
    df_macro = builder.build(df_fred, df_yf)

    # all tables are checked before the first write, so a refusal leaves one consistent vintage
    fred_path  = out / "macro_fred.parquet"
    yf_path    = out / "macro_yfinance.parquet"
    macro_path = out / "macro_features.parquet"
    assert_no_lost_columns({fred_path: df_fred.columns, yf_path: df_yf.columns,
                            macro_path: df_macro.columns, out / "lstm_dataset.npz": df_macro.columns},
                           args.allow_missing_series)
    atomic_save_parquet(df_fred, fred_path)
    log.info(f"FRED → {fred_path}  ({df_fred.shape[1]} serie, {len(df_fred)} giorni)")
    if not df_yf.empty:
        atomic_save_parquet(df_yf, yf_path)
        log.info(f"yfinance → {yf_path}  ({df_yf.shape[1]} serie)")
    atomic_save_parquet(df_macro, macro_path)
    log.info(f"Macro features → {macro_path}  ({df_macro.shape[1]} colonne)")

    # 4. Markov-Switching regime detection on BTC realized vol (Variant 3, 2026-06-03)
    # — df_macro is ignored by the detector (uses raw_candles.parquet); section shared with
    # the --regime-only path (run_regime_detection helper).
    # With --skip-regime the step is SKIPPED:
    # regime_probs/regime_hmm stay as on disk (label-preserving).
    if args.skip_regime:
        log.info("--skip-regime: regime detector NON toccato (regime_probs.parquet invariato)")
    else:
        run_regime_detection(mcfg, out, df_macro=df_macro)

    # 5. fit the MacroNormalizer (RobustScaler with clipping)
    log.info("Fitting MacroNormalizer ...")
    macro_cols = list(df_macro.columns)
    normalizer = MacroNormalizer()
    X_macro_norm = normalizer.fit_transform(df_macro, macro_cols)
    norm_path = out / "macro_normalizer.pkl"
    normalizer.save(str(norm_path))
    log.info(f"Normalizer salvato → {norm_path}")

    # update PipelineState with the MacroNormalizer (for live inference)
    import os as _os
    _ps_arch = _os.environ.get("QUANTSYS_ARCH", "lstm")
    pipeline_state_path = str(Path("models") / _ps_arch / "pipeline_state.pkl")
    try:
        from quantsys.utils import PipelineState
        state = PipelineState.load(pipeline_state_path)
        state.from_macro_normalizer(normalizer)
        state.save(pipeline_state_path)
        log.info(f"PipelineState aggiornato con MacroNormalizer → {pipeline_state_path}")
    except FileNotFoundError:
        log.warning(f"{pipeline_state_path} non trovato — esegui prima 01_download_data.py")
    except Exception as e:
        log.warning(f"PipelineState update fallito (non critico): {e}")

    # 6. merge macro features into the existing NN dataset
    npz_path = out / "lstm_dataset.npz"
    if npz_path.exists():
        log.info("Merge macro con dataset LSTM esistente ...")
        with np.load(npz_path, allow_pickle=True) as npz:
            # load into memory and close the file (avoid Windows file lock)
            splits_out = {k: np.array(npz[k]) for k in npz.files}

        for split in ["train", "val", "test"]:
            t_key = f"t_{split}"
            if t_key not in splits_out:
                continue
            timestamps = pd.to_datetime(splits_out[t_key])
            dates      = timestamps.normalize()

            # map each timestamp to its day (forward-fill macro features)
            if split == "train":
                macro_daily = df_macro.copy()
                macro_daily.index = pd.to_datetime(macro_daily.index, utc=True).normalize()
                macro_daily = macro_daily[~macro_daily.index.duplicated(keep="last")]
                macro_daily = macro_daily[macro_cols].sort_index()

            dates_utc = pd.DatetimeIndex(dates, tz="UTC")
            all_dates = macro_daily.index.append(dates_utc).drop_duplicates().sort_values()
            merged = macro_daily.reindex(all_dates).ffill().loc[dates_utc]
            # leading NaNs (dates before first macro observation) -> 0
            merged = merged.fillna(0.0)

            X_macro_split = merged.values.astype(np.float32)
            # same scaler fitted above, clipped at +/-5 sigma
            X_macro_split = np.clip(
                normalizer.scaler.transform(X_macro_split), -5, 5
            ).astype(np.float32)

            splits_out[f"X_macro_{split}"] = X_macro_split
            log.info(f"  {split}: X_macro shape = {X_macro_split.shape}")

        splits_out["macro_feature_names"] = np.array(macro_cols)
        splits_out["n_macro_features"]    = np.array([len(macro_cols)])

        atomic_save_npz(npz_path, **splits_out)
        log.info(f"Dataset LSTM aggiornato con macro → {npz_path}")
    else:
        log.warning(f"{npz_path} non trovato — esegui prima 01_download_data.py")

    print(f"""
{'═'*60}
  01b · MACRO DOWNLOAD · COMPLETATO
{'═'*60}
  Serie FRED          : {df_fred.shape[1]}
  Serie yfinance      : {df_yf.shape[1] if not df_yf.empty else 0}
  Macro features      : {df_macro.shape[1]}
  Regimi (Markov-BTC) : {'SALTATO (--skip-regime, file su disco INTATTI)' if args.skip_regime else f'{n_regimes} su realized vol BTC oraria'}
  MacroEncoder input  : {len(macro_cols)} features → 16 dim embedding

  File generati in {out}/:
    ✓ macro_fred.parquet
    ✓ macro_yfinance.parquet
    ✓ macro_features.parquet
    {'⊘ regime_hmm.pkl / regime_probs.parquet NON toccati (--skip-regime)' if args.skip_regime else '''✓ regime_hmm.pkl  (RegimeMarkovBTC, filename kept for backward compat)
    ✓ regime_probs.parquet'''}
    ✓ macro_normalizer.pkl
    ✓ lstm_dataset.npz   (aggiornato con X_macro_*)

  → Prossimo: python scripts/02_train.py
    (rileva automaticamente X_macro_* e usa QuantLSTMWithMacro)
{'═'*60}
""")


if __name__ == "__main__":
    main()
