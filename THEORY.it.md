🇮🇹 Italiano · [🇬🇧 English](THEORY.md)

# QUANTSYS — Come funziona il sistema

Spiegazione descrittiva del flusso completo, dalla materia prima (candele grezze) al segnale operativo (BUY / SELL / HOLD con size e stop loss).

> **Orientamento — due linee, una sola di produzione.** Lo stesso motore (dati → 104 feature → finestre 120×104 → archs probabilistiche → ensemble/distill) serve due `target_type`. **Produzione: VOLATILITÀ a 1h** (`target_type: log_rv`, `interval: 1h`, iTransformer a 5 membri) — unico segnale con edge OOS verificato, alimenta la linea opzioni (`04b_vol_paper.py`). **Linea DIREZIONALE** (`target_type: ret`, Parte V): **legacy / KILLED OOS**, path di codice bit-invariato come baseline e negative control. Panoramica e motivazione: `README.it.md`.

---

# Indice

Il documento segue la pipeline ML-standard: **(0) Setup teorico** → **(I) Dati** (target, log-return, feature, normalizzazione/invariante z-score) → **(II) Modellazione** (architetture, loss, ensemble, distillation, regime) → **(III) Valutazione** (walk-forward, QLIKE/Spearman, distribution shift, ensembling cross-arch) → **(IV) Inferenza** (Monte Carlo, denormalizzazione) → **(V) Trading layer direzionale** (segnale, rischio, live — *legacy, KILLED OOS*) → **(VI) Lettura scientifica trasversale** (cosa generalizza e perché). I riferimenti incrociati usano i numeri di Parte. Questo file è **la matematica**: i comandi operativi stanno in `START.it.md`, la panoramica in `README.it.md`, la cronaca degli esperimenti in `CHANGELOG.it.md` / `STATUS.md`.

---

# Parte 0 — Setup teorico minimo

**Oggetto stocastico.** Sia `p_t` il prezzo BTC/USDT alla barra `t` e `r_t = log(p_t / p_{t−1})` il log-return (stazionario, simmetrico). Il motore stima la **densità predittiva** dei momenti del processo a orizzonte `h=30` barre: la linea direzionale predice il **primo momento** (μ del rendimento cumulato `Σ_{i=1}^{h} r_{t+i}`), la linea vol predice il **secondo momento** (la realized variance `RV = Σ r²`). La tesi empirica centrale del progetto è che **i momenti pari (livello di volatilità) generalizzano fuori campione, i momenti dispari (segno della direzione, asimmetria firmata della semivarianza) no.**

**Convenzioni di notazione.** μ/σ/ν = parametri della densità predittiva t-Student (media, scala, gradi di libertà). Tutte le previsioni sono emesse in **spazio z-score** (standardizzato dal RobustScaler globale) e riportate in **spazio raw** prima di qualunque uso operativo/valutativo (Parte I, §invariante). Le finestre sono espresse in **barre**; la durata in tempo dipende da `data.interval` (1h corrente, 1m legacy) — vedi contratto interval in Parte I.

---

# Parte I — Dati

## 1. Raccolta dati di prezzo

Il punto di partenza è Binance: candele OHLCV (Open, High, Low, Close, Volume) BTC/USDT. Il timeframe corrente è **1 ora** (`data.interval: 1h`), finestra storica **2019-01-01 → oggi** (multi-anno, ~65k barre) via `data.start_time`. Lo storico è in Parquet (colonnare, compresso); gli avvii successivi scaricano solo il delta dall'ultima candela locale. Il perimetro 1m precedente (2025-05-19 → oggi, ~525k candele) sopravvive **solo come dato grezzo** in `data/backup_1m/`: i checkpoint 1m sono stati eliminati il 2026-06-12, quindi un rollback a 1m richiede un retrain.

**Razionale econometrico del passaggio a 1h — e suo esito.** Il costo round-trip (fee + slippage, ~26 bps) è **fisso** per trade, mentre la deviazione standard del movimento di una barra cresce **∝ √Δt**: il rapporto costo/σ scala quindi come **1/√Δt**. A 1m era ~1.9–3.3×, a 1h scende a **~0.25–0.42×**. La contropartita necessaria è lo storico multi-anno: a 1h un solo anno fornirebbe ~8.7k barre, insufficienti per il training. ⚠ **Esito misurato (2026-06-10): a 1h il muro dei costi cade ma non emerge skill direzionale OOS** → il pivot *come strategia direzionale* è **KILLED** (Parte VI). Il perimetro 1h resta perché è il setting naturale della linea vol (RV oraria, HAR-RV/QLIKE), che è la produzione corrente.

---

## 2. Log rendimenti

Conversione dei prezzi grezzi in **log rendimenti**: invece del prezzo assoluto, il sistema lavora sulla variazione percentuale tra candele consecutive in scala logaritmica. Vantaggi:
- Stazionari (no trend crescente).
- Simmetrici (un +10% e un −10% hanno lo stesso peso assoluto).

Il **target** è la somma dei log rendimenti delle prossime **30 barre** (`forecast_horizon: 30`). L'orizzonte è definito in **barre**, quindi la durata in tempo dipende dal timeframe: **30 ore al timeframe corrente 1h** (erano 30 minuti a 1m). L'orizzonte h e il timeframe Δt sono le due leve dello stesso argomento costo/σ ∝ 1/√(h·Δt) del §1: allungare h a parità di Δt aumenta il movimento atteso lasciando il costo fisso.

**Tipo di target (`features.target_type`).** Tre definizioni sulle stesse h barre future:
- `ret` — somma direzionale dei log-return `Σ_{i=1}^{h} r_{t+i}` (path legacy bit-invariato, **primo momento**);
- `log_rv` — **produzione**: `log(Σ r² + 10⁻¹²)`, log della realized variance (**secondo momento**), con `target_dir` = RV futura > RV trailing h barre (causale);
- `log_rs_ratio` — `log((RS⁺+ε)/(RS⁻+ε))` con `RS± = Σ r²·1[r ≷ 0]`: asimmetria firmata della semivarianza realizzata (Barndorff-Nielsen et al. 2010 / Patton–Sheppard 2015), **terzo momento** in forma di rapporto.

Il log rende la distribuzione ≈ gaussiana → RobustScaler / NLL / denormalizzazione funzionano invariati. ⚠ Con `log_rv` la mediana del target è ≈ −7.2 (non ≈ 0): l'inversione z→raw richiede `μ·IQR + centro`, `denormalize_predictions` da sola **non basta** (§5, invariante); il log-ratio è invece quasi-centrato (|centro| < 2). **Esiti:** `log_rv` PASS a 1h (NN batte HAR-RV del ~30% in QLIKE su test), FAIL a RV-30min → edge risoluzione-specifico; `log_rs_ratio` FAIL (impredicibile per NN *e* HAR-RS). È la dicotomia **momenti pari / momenti dispari** (Parte VI). Nessun backtest trading sui modelli vol: il target non è un rendimento.

---

## 3. Feature engineering — cosa vede il modello

**104 feature** per candela (**86 dinamiche + 18 strutturali**). Il conteggio è **verificato sul dataset, non assunto**: la lista canonica è derivata una volta sola da `canonical_feature_columns` (`quantsys/features/__init__.py`) leggendo `feature_names` dall'npz, con golden test a protezione. È post-filtro **C-funding** (`LIVE_DROP_FEATURES` in `quantsys/features/__init__.py`, decisione 2026-05-28): sono state rimosse 15 feature live-incompatibili con ROI ≤ 0 (90d/365d, `frac_diff_*`, `vp_*_long`, `vp_poc_convergence`, `momentum_7d/90d`) — razionale (permutation importance su 2500 finestre val): il tier long-lookback ha ROI ≤ 0, uniche eccezioni le feature funding.

### Contratto timeframe — finestre TIME-semantic vs BAR-semantic

Dal pivot 2026-06-09 il `FeatureBuilder` è **interval-agnostic**: riceve `interval_minutes` (derivato da `data.interval` via `interval_minutes_from_cfg` in `quantsys/utils`, `ValueError` fail-fast su intervalli sconosciuti), calcola `bars_per_day = 1440 // interval_minutes` e converte i minuti in barre con l'helper `_tbars(minutes)` (floor anti-degenerazione a 2 barre). Le finestre si dividono in due classi:
- **TIME-semantic** — mantengono il significato in **tempo di calendario**, convertite in barre: strutturali ATH/ATL 30d/90d/365d e momentum 7d/30d/90d (`days × bars_per_day`), `funding_rate_1d` (24h = `bars_per_day` barre), `session_position` (240 minuti), `price_vs_ma200m` (200 minuti).
- **BAR-semantic** — deliberatamente **invariate in numero di barre** (si traslano col timeframe): rolling windows [5, 10, 20, 60], CVD, VWAP, Volume Profile a 60/240/1440 **barre** (a 1m = 1h/4h/1 giorno; a 1h = 60h/10 giorni/60 giorni), lag returns.

A `interval_minutes=1` tutte le conversioni sono **identità** → il comportamento legacy 1m è preservato esattamente.

**Overlay di config per interval (2026-06-10).** Le chiavi interval-dipendenti (`data.interval`/`start_time`, `model.window_stride`, `validation.embargo_steps`, `risk.max_hold_candles`, `backtest.min_expected_ret`/`max_sigma`) sono fattorizzate in `config/interval/{1m,1h}.yaml`. `load_config` le mergia per-sezione (shallow) **dopo secrets e prima dell'overlay arch** — gerarchia: default → secrets → interval → arch. Attivazione via env `QUANTSYS_INTERVAL` o `run_all.py --interval`.

### Catalogo delle feature

(la semantica BAR- / TIME- di ogni finestra è quella del contratto qui sopra)
- **Tendenza e momentum** — medie mobili rolling su 5/10/20/60 barre, rapporti fra scale diverse, ratio momentum/volatilità. RSI/MACD rimossi: la stessa informazione è già nel mix `vol_std` + `lag_ret` + microstructure.
- **Volatilità** — rolling std dei log-return su 5/10/20/60 barre. ATR rimosso dall'input perché ridondante con `vol_std`; resta calcolato dal `RiskManager` per il sizing dinamico degli stop (§10).
- **VWAP** — prezzo medio ponderato per il volume; la distanza prezzo−VWAP misura lo scostamento dall'equilibrio di sessione.
- **Volume Profile multi-scala** — distribuzione del volume per livello di prezzo su **60/240/1440 barre** (a 1m = 1h/4h/1 giorno; a 1h = 60h/10 giorni/60 giorni); 4 feature per finestra (distanza da POC, VAH, VAL + concentrazione al POC). In alta volatilità domina la scala breve, in bassa volatilità la lunga è più stabile. ⚠ La scala **1440** è calcolata ma **non entra nelle 104**: `vp_*_long` (e `vp_poc_convergence`, che la usa) sono in `LIVE_DROP_FEATURES` → il modello vede **8** feature VP, sulle sole scale 60 e 240.
- **CVD** — volume taker-buy meno taker-sell, cumulato: una divergenza CVD↑ / prezzo↓ segnala pressione d'acquisto non ancora prezzata.
- **Microstructure** — 10 feature dalla geometria della candela (body ratio, shadow superiore/inferiore, price velocity, price acceleration): informazione **istantanea**, senza il lag di costruzione degli oscillatori classici.
- **Funding rate** — perp BTC/USDT ogni 8h → `funding_rate`, `funding_rate_1d`, `funding_rate_dev`. Funding alto = long affollati (rischio di short squeeze al ribasso); negativo = short affollati.
- **Temporali** — ora del giorno, giorno della settimana, giorno del mese: la liquidità crypto ha stagionalità intraday e settimanale.
- **Lag** — log-return delle ultime 5 barre come regressori diretti (componente autoregressiva esplicita).
- **Interazioni** — 3 prodotti espliciti (`vol_x_pos` = volatilità × posizione VWAP, `momentum_x_funding`, `cvd_x_vol`): termini di secondo ordine che altrimenti il modello deve apprendere implicitamente.

**HAR-CJ (A4, lever inerte — `features.har_cj`, default OFF).** Decomposizione continua/jump della varianza realizzata come input (Andersen–Bollerslev–Diebold 2007): bipower variation `BV = (π/2)·mean(|r_t|·|r_{t-1}|)` — stimatore della componente continua, robusto ai salti — poi `J = max(RV − BV, 0)` e `jump_ratio = J/RV ∈ [0,1]`, su scale TIME-semantic 1d/1w. Con flag OFF (default production) le 104 feature restano bit-invariate; attivazione solo a retrain pianificato con gate pre-registrato.

---

## 4. Dati macro (FRED + yFinance)

Regressori esogeni a bassa frequenza (giornaliera/mensile), processati separatamente e fusi col flusso di prezzo al training (90 colonne → `MacroEncoder` 16-dim): **DXY** (BTC tende a muoversi inversamente al dollaro), **VIX** (propagazione dell'avversione al rischio dai mercati tradizionali), **tassi** Fed Funds / Treasury (costo del capitale), **oro** (asset rifugio comparabile). Il mismatch di frequenza è il vincolo: l'informazione macro è quasi costante sull'orizzonte h=30 barre, quindi agisce da condizionamento lento, non da predittore di barra.

### Rilevamento dei regimi (Markov-Switching su realized volatility BTC, oraria)

**Oggetto.** Il detector opera **direttamente sui dati BTC**, non sulle macro USA: `RegimeMarkovBTC` (`quantsys/macro/regime.py`) è un Markov-Switching (Hamilton 1989) sulla realized volatility di BTC aggregata **oraria**. Sostituisce il MS su PC1 delle macro daily (regimi che commutano su scala mensile — incompatibili con h=30) e la baseline `RegimeSession` (Asia/EU/US deterministico: cluster **temporali**, non di mercato, informativamente vuoti).

**Feature.** Da `data/raw_candles.parquet` (candele a qualunque intervallo **≤1h** — il clock del regime è ORARIO by design, indipendente dal timeframe di trading; input >1h → `ValueError` fail-fast) si aggrega per ora:
- `log_ret_h` = somma dei log-return di barra sull'ora (con input 1h il resample è un'identità);
- `log_rv` = `log(Σ log_ret²)` clippato a 1e-12 — la RV grezza è fortemente right-skewed, il log la stabilizza per la `MarkovRegression`. Con input 1h ogni bucket ha una sola osservazione → rv = log_ret² della barra (proxy povera ma valida della RV oraria).

**Statistica.** RobustScaler globale (mediana/IQR, look-ahead dichiarato trascurabile) → PCA expanding window con `n_pca=1`, che collassa `log_ret_h` + `log_rv` in un unico segnale di **intensità del moto** (PC1 spiega ~65–73% della varianza congiunta) → `MarkovRegression` su PC1 con switching **mean + variance** → Hamilton filter manuale, O(1) per passo orario fra un retrain e l'altro. Walk-forward **expanding**, cadenza da `macro.hmm_burn_in_days` / `hmm_retrain_days` (30 giorni di burn-in, retrain ogni 90 giorni): il refit expanding è O(t), su 7 anni un full rebuild costa ~3h (a cadenza mensile ~9h).

⚠ **Perché il detector è CAUSALE — `filtered_marginal_probabilities`, MAI le `smoothed_`.** Il filtro di Hamilton produce a ogni passo la probabilità **filtrata**, con una ricorsione predict → update:

```
predict:  P(S_t=j | y_{1:t-1}) = Σ_i P(S_t=j | S_{t-1}=i) · P(S_{t-1}=i | y_{1:t-1})
update:   P(S_t=j | y_{1:t})   ∝ f(y_t | S_t=j) · P(S_t=j | y_{1:t-1})
```

Il condizionamento è su `y_{1:t}`: **solo informazione disponibile all'istante t**, esattamente ciò che si avrebbe in live. Le probabilità *smoothed* (Kim 1994) sono invece `P(S_t=j | y_{1:T})`, prodotte da una ricorsione **all'indietro** che condiziona sull'intero campione, `y_{t+1..T}` inclusi: sono stimatori migliori del regime *ex post*, ma usarle per stratificare la val, per un gate o come feature farebbe entrare il futuro nella decisione a `t` — **lookahead bias**, e per costruzione irriproducibile in produzione. Per lo stesso motivo la catena walk-forward ri-stima i parametri MS solo su dati passati e il filtro resta forward-only fra un retrain e l'altro.

**Refresh incrementale (B7).** Il full rebuild persiste, oltre a `regime_hmm.pkl` (solo il fit finale full-sample per `predict_proba`), anche `data/regime_wf_checkpoint.pkl` = lo stato della **catena** walk-forward (parametri dell'ultimo retrain, PCA sign-aligned, posteriore filtrato, cadenza, scaler congelato). Riprendendo la catena si estende il parquet alle sole barre nuove con 0-1 fit MLE (minuti invece di ore), **bit-parity by construction** (golden test `tests/test_regime_incremental.py`). Unico scostamento accettato e documentato: lo scaler resta congelato al full rebuild → un full rebuild periodico ri-ancora. Comandi (`01b --regime-incremental`, `--regime-bootstrap-checkpoint`) e runbook: **`START.it.md`**.

⚠ **Gli indici di regime NON hanno semantica fissa fra run.** L'ordinamento `R0/R1/R2` è un artefatto del fit MLE (label switching): cambia a ogni full rebuild. I nomi Quiet/Trending/Stress dello span 1m 2025-26 (R0 42% / R1 18% / R2 40%) **non mappano** sugli indici correnti. La semantica va **ri-derivata dalle varianze** `σ²` del run corrente, sempre. Run 2026-07-15 (7 anni orari 2019→2026, post burn-in; parametri dal fit finale full-sample):

| Regime | Frequenza | σ² PC1 | μ | P(stay) | Semantica corrente |
|---|---|---|---|---|---|
| **R0** | 31.1% | ≈ 0.12 | ≈ −0.01 | ≈ 92% | bassa vol ("quiet") |
| **R1** | 36.3% | ≈ 4.76 | ≈ 0 | ≈ 83% | alta vol ("stress") |
| **R2** | 32.7% | ≈ 0.61 | ≈ 0 | ≈ 89% | vol media (intermedio) |

**Uso nel modello.** Il regime **non è feature di input**: serve a (a) stratificare il validation split (cluster di mercato, non di sessione) e (b) alimentare la diagnostica `val_nll per regime` — se un regime mostra NLL sistematicamente peggiore, il modello ha un buco di calibrazione su quella micro-condizione. Le probabilità sono persistite in `data/regime_probs.parquet` (index orario UTC, colonne `regime_dominant`, `regime_burn_in`, `regime_prob_0/1/2`). Le macro USA (FRED + yFinance) sono scollegate dal detector ma restano consumate dal `MacroEncoder` 16-dim. I detector precedenti (`RegimeMarkovSwitching`, `RegimeSession`, `RegimeHMM`) sopravvivono nel modulo come fallback **non cablati**.

**Corollario del label switching.** I profili di rischio per regime del `RiskManager` direzionale (§10) sono **keyed sull'INDICE**: finché il mapping indice→profilo non viene ri-derivato dalle varianze del run corrente, ogni regola hardcoded del tipo "regime=2 → riduci sizing" è **STALE** per costruzione. Irrilevante per la produzione (la linea vol non usa il `RiskManager` direzionale), vincolante per chiunque riattivi Parte V.

---

## 5. Dataset per il training

Le feature vengono organizzate in **finestre temporali**: ogni esempio è una matrice `120×104` (ultime 120 **barre** di contesto = **5 giorni** al timeframe corrente 1h; erano 2 ore a 1m). Il target associato alla finestra è quello selezionato da `features.target_type` sulle prossime 30 barre (§2): log-RV in produzione, somma dei log-return sulla linea legacy.

Sul dataset 1h (2019→oggi) con `window_stride: 1` l'npz corrente su disco è `X_train (51882, 120, 104)`, split **51.882 / 6.485 / 6.486** (train/val/test ≈ 80/10/10, temporale e non mescolato) più `X_macro_* (·, 90)`. Lo split cresce a ogni estensione del raw: i valori vanno **letti dall'npz**, non assunti.

**Perché T=120 e non di più.** La finestra di 120 barre è uno sweet spot empirico verificato il 2026-06-04 **sul perimetro 1m**: esperimenti a **T=180 e T=240 hanno prodotto regressioni** (degrado monotono di Spearman walkforward e backtest, μ_pred collassata, sotto-random WHR). Il dataset 1m ~525k non aveva profondità informativa per sostenere context più lunghi (over-fitting al noise temporale; il plateau di letteratura 192-384 vale su dataset multi-anno multi-asset). T=120 è stato **mantenuto invariato** nel pivot 1h (ora = 5 giorni di contesto): non aumentarlo senza nuova evidenza empirica.

Normalizzazione con **RobustScaler globale multi-colonna**, meno sensibile a spike di prezzo rispetto allo standard scaler. I parametri sono persistiti in `PipelineState` (`models/{arch}/pipeline_state.pkl`) per riapplicare la stessa trasformazione in inferenza.

### Invariante critico — Spazio z-score vs raw

Il target (`target_ret`, qualunque sia `target_type`) è scalato dal RobustScaler insieme alle altre feature. Il RobustScaler persiste **due** parametri per colonna in `PipelineState`: il **centro** (mediana raw) e la **scala** (`target_scale` = IQR del target raw sul training set); entrambi variano col dataset, l'orizzonte di forecast e il `target_type`. Quindi:
- **Il modello predice μ, σ, ν in spazio z-score** (frazione standardizzata). Una σ = 1.0 significa "una IQR del target", non "1% di prezzo".
- **Il trading/valutazione layer opera in spazio raw**: soglie `min_expected_ret`, `max_sigma`, SL/TP (linea direzionale) e QLIKE/inversione RV (linea vol) assumono valori raw del target.

**Inversione z→raw — dipende dal `target_type`.**
- **Target direzionale (`ret`, linea legacy).** Il target raw è ≈ centrato (mediana log-ret ≈ 0), quindi la riconciliazione si riduce a `PipelineState.denormalize_predictions(mu, sigma) -> (mu_raw, sigma_raw)`, che moltiplica per `target_scale` (il centro è trascurabile su μ ed è strutturalmente nullo sulla σ). Esempio storico di `target_scale` ≈ 0.002707 (run 2026-06-02, 1m, h=30). **Sia `03_backtest.py` sia `04_live_signals.py` la applicano subito dopo il forward**, prima del `SignalGenerator`. Senza denormalizzazione, SL/TP `σ × price × multiplier` diventano macroscopici (σ_z=1 × $42k × 1.5 = $63k) — bug strutturale fixato il 2026-05-23 (Sharpe −256 → +18.7).
- **Target di volatilità (`log_rv`, linea di PRODUZIONE).** Qui `denormalize_predictions` (solo `μ·scale`) **è insufficiente**: la mediana del log-RV è ≈ −7.2, quindi serve l'**inversione completa** `log_rv = μ_z · scale + center` (con `center`/`scale` dal RobustScaler persistito), poi `RV = exp(log_rv)` per riportare in livelli. È implementata in `quantsys/model/vol_metrics.py` (`invert_log_rv(z, center, scale)`, `qlike_from_z(...)`), single source of truth condivisa dai giudici (`scripts/vol/dev_vols_qlike.py`, walk-forward `02b`, `step0_xarch_corr.py`). Saltare il `center` sposta la RV stimata di un fattore `exp(7.2)` ≈ **1300×**. `target_scale` del modello di produzione = **1.4376** (IQR del log-RV); la copia canonica `models/pipeline_state.pkl` segue l'ultima rigenerazione del dataset e può differire di qualche 1e-3. Il discriminante robusto è **l'ordine di grandezza**: un IQR ~1e-3 segnala il target direzionale, ~1.4 il target log-RV.

**Per nuovi entry point**: usare sempre `denormalize_predictions` prima di interpretare μ/σ. Safety net contro regressioni:
- `RuntimeError` in `03_backtest.py` se `σ_max ≥ 0.05·√interval_minutes` (0.05 a 1m, ≈0.387 a 1h; `raise` invece di `assert` sopravvive a `python -O`). Lo scaling √Δt preserva l'intento del guard: cattura il bug di denormalizzazione z→raw (~30–100×), non la crescita √60 legittima della σ a orizzonte 30 barre orarie.
- Warning runtime in `_sl_tp` se `σ × price × 1.5 > 5% × price`.
- `PipelineState.forecast_horizon` validato in backtest + live: se `cfg.data.forecast_horizon != state.forecast_horizon` → `RuntimeError` (impedisce di usare un modello h=30 con backtest h=15).
- `PipelineState.interval_minutes` (property, fallback 1 per pkl legacy) validato in backtest + live con lo stesso pattern: modello addestrato a 1m + config 1h → `RuntimeError` "interval mismatch". I consumer live/replay derivano l'interval dal `PipelineState`, non dalla config.
- `merge_asof` tra test set e raw_candles validato con `len(merged) == n_test_orig`, altrimenti `RuntimeError` (previene SL/TP su candele sbagliate per gap/halt Binance).
- `update_trailing` aggiorna `portfolio.equity` mark-to-market ad ogni candela (cash + size_usd + unrealized_pnl): il circuit breaker scatta su DD intra-trade anche in live.
- Floor `sl_d = max(sl_d, price × 1e-4)` in `_sl_tp` per evitare SL=TP=entry silenzioso quando ATR=0 (mercato halt).

---

# Parte II — Modellazione

*Le sezioni 6–7 coprono il modello: architetture probabilistiche, loss, ensemble (legge della varianza totale), distillation multi-teacher target-aware. Il rilevamento di regime (Markov-Switching) è descritto in §4 perché condivide la pipeline di ingestione macro/BTC, ma è concettualmente parte della modellazione (stratificazione + diagnostica, non feature di input).*

## 6. Architetture disponibili

Quattro architetture selezionabili con `--arch`: `lstm`, `itransformer`, `tcnmamba`, `nhits`. La composizione dell'ensemble eterogeneo è in `config/default.yaml` → `distillation.archs` (iTransformer + N-HiTS + TCNMamba; LSTM disponibile ma fuori dall'ensemble per under-performance strutturale). **Modello di produzione (linea vol): iTransformer a 5 membri** in `models/itransformer/` (target `log_rv`, `interval=1h`, PASS QLIKE validato due volte OOS — single-split test e k-fold sui fold data-rich). ⚠ **Su disco esistono checkpoint solo per `itransformer` e `lstm`**: `models/{nhits,tcnmamba}` sono stati eliminati col cleanup 2026-06-12, quindi qualunque run eterogeneo (ensemble o distill) richiede prima di riaddestrarli. Il distill multi-teacher 5-seed sulla vol resta un esperimento gated (prior basso: nota a fine §7).

### LSTM dual-stream (`--arch lstm`, legacy)

Rete ricorrente con le 104 feature divise in due stream:
- **Stream dinamico** (86 feature): log rendimenti, CVD, volume delta, microstructure — momentum di breve termine. Elaborato da una LSTM.
- **Stream strutturale** (18 feature): VWAP, Volume Profile (short + mid), feature temporali, ATH/ATL 30d, momentum_30d, funding rate — contesto di mercato. Elaborato da una GRU.

I due stream sono fusi e passati attraverso **attention temporale** (pesa diversamente le barre della finestra). Rimosso dall'ensemble dopo val_NLL 5.28 vs 0.18 dell'iTransformer: under-performance strutturale, non tuning.

### iTransformer (`--arch itransformer`)

Transformer **invertito**: invece di attention sui timestep, attention sulle **feature** (ogni feature diventa un "token"). Con 104 feature, complessità O(104²)≈10.800 vs O(120²)=14.400 del Transformer classico — più adatto a dati tabellari perché modella esplicitamente le correlazioni inter-feature.

Embedding **multi-scala**: la finestra da 120 barre condensata in 3 viste con average pooling ×1/×5/×15 barre (BAR-semantic: a 1m = 1m/5m/15m, a 1h = 1h/5h/15h), per catturare strutture rapide e lente senza raddoppiare i parametri.

### TCN+Mamba ibrido (`--arch tcnmamba`)

Due rami in parallelo per pattern locali (5-15 candele) e contesto lungo (120 candele):
- **TCN** (Temporal Convolutional Network): sei blocchi di convoluzione causale con dilatazioni crescenti (1, 2, 4, 8, 16, 32) → campo recettivo **127 candele** (1 + 2·(1+2+4+8+16+32)), copre l'intera finestra di input. Cattura figure tecniche (doppi massimi, breakout, consolidamenti). Output: media globale nel tempo.
- **Mamba** (State Space Model): stato nascosto che evolve con equazioni differenziali discrete a parametri **input-dipendenti** — il modello decide ad ogni passo quanto ricordare. Selezione dinamica dell'informazione su 120 candele senza overhead quadratico dell'attention. Puro PyTorch (no deps esterne). Scan **vettorizzato** via `cumprod` + `cumsum` in chunk di 32 step (AMP disabilitato in inference per evitare NaN su spectral_norm + Mamba edge case, vedi `quantsys/model/ensemble.py`). Speedup forward+backward ~1.8× vs scan sequenziale iniziale.
- **Fusione con gate appreso**: `σ(W·[tcn; mamba])` impara quanto peso dare a locale vs globale per ogni esempio.

È l'arch più costosa del gruppo (lo scan sequenziale del ramo Mamba domina il tempo di training); tempi e vincoli di sequenzialità GPU: `START.it.md`.

### N-HiTS (`--arch nhits`)

**Neural Hierarchical Interpolation for Time Series** (Challu et al. 2022) — implementato il 2026-05-14 come sostituto LSTM.

**Pure-MLP** (no recurrence, no attention, no convoluzione): massima **diversità di inductive bias** vs gli altri 3. Pipeline:
1. **Input projection**: `Linear(104, d_model)`
2. **Tre stack gerarchici** con pooling kernel (8, 4, 1):
   - Stack 1 (k=8): pattern di lungo termine (downsample 8×, MLP, espansione a backcast)
   - Stack 2 (k=4): pattern di medio termine
   - Stack 3 (k=1): pattern di brevissimo termine
3. **Residual decomposition** stile N-BEATS: ogni stack rimuove dal residuo il pattern catturato, lasciando l'informazione non spiegata agli stack successivi
4. **Aggregazione**: somma dei forecast latenti dei 3 stack → output heads

**Blocco MaxPool parallelo (A9, lever inerte — `nhits_max_pool_block`, default OFF):** il pooling degli stack è AvgPool (passa-basso); per il target di vol gli spike sono informativi (jump della RV). Con flag ON un `NHiTSBlock` con MaxPool legge lo stesso input proiettato (PRIMA che gli stack AvgPool sottraggano gli spike) e somma il suo forecast latente; il backcast è scartato → la decomposizione residuale resta invariata. OFF = zero parametri nuovi, checkpoint bit-compatibili.

Essendo pure-MLP è la più economica delle tre in training (nessuna ricorrenza né attention da srotolare).

### Output probabilistico (comune a tutte)

Non un singolo numero, ma **un'intera distribuzione condizionale**. La forma dipende da `loss_type` (§7.0):

- **`quantile` (default di produzione)** — una griglia di 5 quantili; da essa `predict()` deriva **μ = q(0.5)** (mediana condizionale) e **σ = q(0.9) − q(0.1)** (ampiezza interdecile, ≈2.56 deviazioni standard per una gaussiana). `ν` non è definito su questo ramo.
- **`t_student`** — i parametri di una t di Student: media μ (direzione), σ (scala), ν (code pesanti — quanto sono probabili movimenti estremi).

In entrambi i casi il sistema conosce non solo la direzione ma anche la propria incertezza; ⚠ **μ e σ non sono lo stesso estimando sui due rami** — dettaglio e trappole in §7.0.

Output in **spazio z-score** (target_ret normalizzato dal RobustScaler globale, §5). Denormalizzato esplicitamente con `PipelineState.denormalize_predictions()` prima del trading layer.

### CAFN — Causal Attention Flow Network (probe sperimentale)

**NON è un'arch `--arch`**: è un layer di **coordinamento** opzionale a monte dei 3 modelli (`quantsys/model/cafn.py`, trainer `scripts/02d_cafn_joint_train.py`). Filtra il tensore feature (gate per-feature sigmoide = denoising), estrae un **latente causale** `[B,T,d_latent]` con self-attention a **maschera strettamente causale** (t attende solo ≤t → niente lookahead) e i 3 modelli si allenano **in contemporanea** su quel latente (concatenato sull'asse feature). La **penalità causale** sommata alla loss congiunta è un **regolarizzatore** — prossimità (penalizza attenzione sul passato lontano → causazione prossimale) + stabilità (penalizza salti del pattern fra timestep adiacenti) — **non** una garanzia causale do-calculus/Granger. Integrazione **parity-safe**: kwarg `latent=None` nei 3 forward → path bit-identico al legacy (vincolo BLOCKER #1). **Probe pre-registrato, inerte di default**, output isolato in `models/cafn/`; addestrato sul tensore canonico 104-feature (i dati Deribit grezzi sono forward-collected → solo canale `extra` futuro, no lookahead). Prior onesto: variante di classe-modello → improbabile sposti il soffitto OOS direzionale; gate pre-registrato in STATUS.

### Regime-MoE — mixture-of-universes (A3, implementato-inerte)

**NON è un'arch `--arch`**: è una **testa di output** alternativa dell'iTransformer (`model.head_type: "regime_moe"`, chiave **assente di default = path storico bit-identico**). Backbone condiviso + **3 teste per-regime** (R0/R1/R2, semantica da ri-derivare dalle varianze — §4) mescolate da un **soft-gate ESTERNO CAUSALE** `g(t)` = filtered probabilities di `RegimeMarkovBTC` (§4) allineate via `merge_asof` backward (`quantsys/model/regime_gate.py`) — il gate **non è appreso** (proprietà anti-overfit chiave: nessun grado di libertà che possa overfittare la val). Mixing: path quantile → **Vincentization** pesata dal gate + re-sort monotono; path t-Student → **legge della varianza totale** (σ² inflazionata quando il regime è ambiguo → calibrazione σ regime-condizionata, l'obiettivo di A3, dato che l'edge short-vol **non è uniforme fra i regimi**). Contratto forward invariato (`g=None` → gate uniforme). **MAI addestrato** (2026-07-12): gate QLIKE da pre-registrare + sandbox `QUANTSYS_MODELS_ROOT` prima del primo run. Dettagli: `docs/MODEL_IMPROVEMENTS.it.md` (sezione A3).

---

## 7. Training

### 7.0 Loss in uso: pinball / quantile regression

⚠ **Leggere questa sottosezione prima delle tre successive.** `loss_type` (`config/default.yaml → training`) seleziona **due rami mutuamente esclusivi**, e il default di produzione è `quantile`. I termini descritti in "t-Student NLL", "Penalità asimmetrica" e "CRPS" appartengono **tutti** al ramo `t_student` e sono **inerti** sul path di produzione, anche se le rispettive chiavi di config hanno valori non nulli (vedi la tabella in fondo alla sottosezione).

**Definizione.** Per un livello di quantile τ ∈ (0,1) e un errore `e = y − q̂_τ`, la **pinball loss** (o *check loss*, Koenker–Bassett 1978) è

```
L_τ(e) = τ · e          se e ≥ 0     (sotto-stima: y sta sopra la previsione)
         (τ − 1) · e    se e < 0     (sovra-stima: y sta sotto la previsione)
```

Entrambi i rami sono non negativi (nel secondo `e < 0` e `τ − 1 < 0`), ma le pendenze sono **τ** e **1 − τ**: è un errore assoluto pesato asimmetricamente. A τ = 0.5 le pendenze coincidono e `L = ½·|e|`, cioè l'MAE riscalato. A τ = 0.9 sotto-stimare costa 9 volte più che sovra-stimare, quindi l'ottimo si sposta verso l'alto finché il 90% della massa non sta sotto la previsione.

**Proprietà che la giustifica.** Il minimizzatore in popolazione di `E[L_τ(Y − q)]` è **esattamente il quantile τ-esimo di Y**. Non è un surrogato: è per i quantili ciò che l'MSE è per la media condizionale e la MAE per la mediana. Minimizzando la somma su più τ si stima la distribuzione condizionale **senza postularne la forma** — la differenza sostanziale rispetto alla t-Student NLL, che stima tre parametri di una famiglia *assunta*. Il prezzo: non si ottiene una densità ma una griglia di quantili, e nulla nella loss impedisce che si **incrocino**.

**Implementazione** (`quantile_loss` in `quantsys/model/__init__.py`). Cinque livelli, `QUANTILES = [0.1, 0.25, 0.5, 0.75, 0.9]`; la testa emette 5 valori e la loss media su asse batch **e** su asse quantile. Pesi per-campione ∝ |y| opzionali (`sample_weight_alpha`, **0 in produzione** → disattivi). Il **non-crossing non è imposto nella loss**: è risolto *post-hoc* da un `sort()` lungo l'asse quantile dentro `predict()` — scelta pragmatica standard, ma è un vincolo che il training non vede mai.

**Le due grandezze che il resto del sistema consuma** sono derivate da quella griglia, e le loro definizioni **non** coincidono con gli omonimi del ramo t-Student:

- **μ = q(0.5)** — la **mediana** condizionale, non la media condizionale.
- **σ = q(0.9) − q(0.1)** — un'**ampiezza interdecile**, NON una deviazione standard: per una gaussiana quel range vale ≈ **2.56 σ**. Chi legge `sigma` nel codice assumendo uno scarto quadratico medio sbaglia di un fattore ~2.5.

⚠ `predict()` indicizza **posizionalmente** (`[:, 2]` per μ, `[:, 4] − [:, 0]` per σ): modificare `QUANTILES` senza aggiornare quelle posizioni produce μ/σ silenziosamente sbagliati. Il contratto è sotto golden test (`tests/test_quantile_loss.py`).

**Obiettivo effettivo di produzione.** Con `loss_type: quantile` e `use_multitask: true` (default) la loss ottimizzata è

```
L  =  multitask_alpha · pinball(y, q̂)  +  (1 − multitask_alpha) · CE(soft_label, dir_logits)
   =  0.7 · pinball                     +  0.3 · CE
```

dove la CE è la testa direzionale a 3 classi con soft label ∝ tanh(|y|/soglia). **Nient'altro.**

**Quali termini sono attivi su quale ramo** (single source of truth: il branching in `scripts/02_train.py`, funzione di epoca):

| Termine | Chiave di config (valore) | Ramo `quantile` (**produzione**) | Ramo `t_student` |
|---|---|---|---|
| Pinball | `QUANTILES` (5 livelli) | ✅ attivo | — |
| t-Student NLL | — | — | ✅ attivo |
| Penalità asimmetrica | `asymmetry_alpha: 2.0` | ❌ **inerte** | ✅ attivo |
| CRPS | `crps_weight: 0.1` | ❌ **inerte** | ✅ attivo |
| Direction-Value | `dv_lambda: 0.3` | ❌ **inerte** (guardia esplicita) | ✅ attivo |
| Multitask CE | `multitask_alpha: 0.7` | ✅ attivo | ✅ attivo |
| Pesi ∝ \|y\| | `sample_weight_alpha: 0.0` | disattivi | disattivi |

⚠ **Trappola di tuning.** Le tre chiavi marcate inerti hanno valori non nulli in `config/default.yaml` e *sembrano* leve attive: modificarle sul path di produzione non cambia **nulla**, e un esperimento costruito su di esse restituirebbe "nessun effetto" per ragioni implementative, non scientifiche. `02_train.py` emette un **warning esplicito** all'avvio quando il ramo quantile è attivo e una di quelle chiavi è non nulla (solo logging, path numerico bit-invariato).

### Loss — t-Student NLL (ramo `loss_type: t_student`)

Penalizza il modello quando la distribuzione prevista è lontana dal valore osservato. Distribuzione **t di Student** invece di gaussiana: i rendimenti finanziari hanno code più pesanti (crash e rally violenti sono più frequenti della normale).

### Penalità asimmetrica (ramo `t_student`)

Penalità extra quando il modello sbaglia direzione (dice "sale" e scende). Errori di segno costano più degli errori di ampiezza: una posizione nella direzione sbagliata perde, una sottostima dell'ampiezza peggiora solo il rendimento.

### CRPS (ramo `t_student`)

Continuous Ranked Probability Score — metrica ausiliaria di **calibrazione**: se il modello dice "80% di probabilità", dovrebbe avere ragione l'80% delle volte. Un modello che dice sempre "95%" ma azzecca il 60% è pericoloso nel trading per eccesso di fiducia.

### Validazione walk-forward

No semplice split train/test: il modello viene addestrato su una finestra storica, testato sul periodo immediatamente successivo (mai visto), poi la finestra si sposta in avanti. Simula l'uso reale, evitando look-ahead bias. La meccanica esatta e le metriche di valutazione sono in **Parte III**.

### Knowledge Distillation (alternativa all'ensemble omogeneo 5× stessa arch)

**Fase 2a — candidati.** Le architetture in `distillation.archs` sono addestrate normalmente con `n_ensemble=1`. Una sola riga di config cambia la composizione. *(Comandi: `START.it.md`.)*

**Fase 2b — scoring multi-teacher TARGET-AWARE.** Ogni arch `a` è valutata alla best epoch; le metriche sono normalizzate min-max **fra le arch** (`loss` invertita perché minore-è-meglio) e combinate con pesi che dipendono dal `target_type` (`teacher_score_weights`, single source of truth in `distillation.py`):

```
score_a = w_vl·(1 − norm(val_loss_a)) + w_sp·norm(spearman_a) + w_da·norm(dir_acc_a)
π_a     = exp(T · score_a) / Σ_b exp(T · score_b),        T = 2

target `ret`     (direzionale) : (w_vl, w_sp, w_da) = (0.40, 0.35, 0.25)
target `log_rv`  (volatilità)  : (w_vl, w_sp, w_da) = (0.65, 0.35, 0.00)
```

⚠ Nota sulla temperatura: `T=2` **moltiplica** lo score dentro l'esponenziale, quindi **affila** la distribuzione dei pesi (non la ammorbidisce come farebbe una divisione per T). ⚠ Nota econometrica sul termine `dir_acc`: sul target di **varianza** la directional accuracy misura il segno di varianza-vs-mediana, che **non è un segnale tradabile** (lo straddle è direction-neutral) → il peso viene azzerato e ribilanciato sul momento **PARI** (`val_loss`/QLIKE), l'unico che generalizza OOS. Tutte le arch contribuiscono come teacher con peso `π_a` — non c'è un teacher unico. Le metriche di val alla best epoch devono essere persistite in `config.json` (`best_val_loss`/`best_spearman`/`best_da`): in loro assenza il blend degrada silenziosamente a pesi uniformi.

**Fase 2c — student con head-transfer + distillation.** Ogni modello è riaddestrato come *student*: (a) i pesi delle output head (μ, σ, ν) sono copiati dal best teacher — partenza calibrata invece che casuale; (b) le soft label pesate da tutti i teacher entrano nel `TensorDataset` (shuffle-safe: ogni batch contiene dati reali e predizioni teacher **degli stessi campioni**); (c) la loss è una miscela

```
L = (1 − α)·NLL(y, ŷ) + α·L_distill
L_distill = 0.5·MSE(μ_s, μ_t)/Var(μ_t) + 0.3·MSE(σ_s, σ_t)/Var(σ_t) + 0.2·MSE(ν_s, ν_t)/Var(ν_t)
```

La **scale-normalization** per la varianza del corrispondente output teacher è la parte non ovvia: μ ~ 1e-5 e ν ~ 5 differiscono di ordini di grandezza, senza normalizzare ν dominerebbe il gradiente e μ sarebbe irrilevante. `α` è schedulato **linearmente 0.6 → 0.1 su 20 epoche** (default CLI; il default della funzione di training, senza schedule, è 0.3): il peso della distillation decade man mano che lo student vede i dati reali. Gli student convergono in ~60% delle epoche normali.

**Ensemble eterogeneo (inferenza)**: le N architetture predicono insieme. Errori tendono a non essere correlati perché catturano pattern diversi (N-HiTS gerarchici multi-scala, TCNMamba locali + contesto lungo, iTransformer correlazioni inter-feature). Combinazione = **media pesata** con `DEFAULT_ARCH_WEIGHTS` (`ensemble.py`):
- `mu_ens = Σ w_i · mu_i` (riduce la varianza dell'errore)
- `sigma_ens = sqrt(Σ w_i · sigma_i² + Σ w_i · (mu_i − mu_ens)²)` (legge della varianza totale: tiene conto sia dell'incertezza media sia del disaccordo tra i modelli)

L'ensemble restituisce direttamente (μ, σ, ν) in spazio naturale, niente conversioni intermedie.

**⚠ Quanto aiuta l'ensembling dipende dal `target_type` (misurato, non assunto).** La riduzione di varianza è ∝ alla **decorrelazione degli errori cross-arch**. Sulla linea **direzionale** l'errore cross-arch è ρ ≈ **0.995** → riduzione di varianza ≈ 0, ensembling **matematicamente inutile** (l'edge direzionale è regime-condizionato, non risolvibile combinando modelli). Sulla linea **vol** (`log_rv`) lo STEP 0 kill-check 2026-06-22 (`scripts/vol/step0_xarch_corr.py`, split val) misura invece ρ_err ≈ **0.83** (iTrans|N-HiTS 0.78, iTrans|TCN-Mamba 0.82, N-HiTS|TCN-Mamba 0.89) → c'è diversità sfruttabile e l'ensemble/distill ha **headroom potenziale** (gate KILL≥0.99 superato → PROCEED). Coerente con la tesi momenti-pari: la vol è predicibile OOS **e** gli archi disaccordano.

⚠ **Perché il PROCEED non implica un guadagno.** La decorrelazione è condizione *necessaria* ma non sufficiente: il criterio di selezione del teacher è `val_loss`, mentre il giudice della linea vol è **QLIKE**, e i due non sono allineati (sul run misurato TCN-Mamba ha il miglior `val_nll`, iTransformer il miglior QLIKE). Uno scoring che eleggesse il teacher sbagliato distillerebbe l'incumbent *verso il basso*: il prior sul distill vol è quindi **basso**, ed è un esperimento gated con gate pre-registrato (stato e soglie in `STATUS.md`).

---

# Parte III — Valutazione

## 7bis. Walk-forward purgato — meccanica

La validazione walk-forward usa **k-fold purgato con embargo** anti-leakage (`walk_forward_folds` in `quantsys/features/__init__.py`). Due dettagli strutturali da conoscere:
- **`n_folds=6` dichiarati → 5 fold effettivi.** Il fold 0 è scartato per costruzione: il suo `train_end = fold_size − embargo` è strutturalmente `< fold_size`, quindi non c'è una finestra di training valida. Per ottenere **K** fold effettivi serve `n_folds=K+1`. Lasciato a 6 per coerenza col fix #4 del piano 2026-05-17 (comportamento documentato, non bug).
- **Embargo `embargo_steps=168` barre** (= 1 settimana a 1h). Deve essere `≥ window_size + forecast_horizon = 120 + 30 = 150` per impedire che una finestra di test condivida barre con il target di una finestra di training (a 1m era 1500 ≈ 25h). L'embargo *purga* le osservazioni a cavallo del confine train/test la cui label sconfina nell'altro segmento.
- **`--no-retrain` è in-sample contaminato** sui fold early (carica il `best_model` finale, già esposto a quei dati): per una valutazione OOS pulita usare il `val`+`test` split o sotto-periodi temporali, non il WF `--no-retrain`.

## 7ter. Metriche di valutazione

La metrica dipende dalla linea:
- **Linea vol (`log_rv`, produzione).** **QLIKE** (`L = RV/RV̂ − log(RV/RV̂) − 1`, robusto alla scala, penalizza la sotto-stima della varianza più della sovra-stima) è il giudice primario, condiviso da `quantsys/model/vol_metrics.py` (`qlike_from_z`). Baseline di confronto: **HAR-RV** (Corsi 2009, regressione su RV giornaliera/settimanale/mensile) e il naive (RV trailing). Gate del PASS 2026-06-10: NN/HAR ≤ 0.95 su test → ottenuto 0.257/0.368 (NN batte HAR del ~30%; naive 0.807). **Spearman** (rank-IC) come metrica secondaria di ordinamento.
- **Linea direzionale (`ret`, legacy).** **Spearman rank-IC** su K sotto-periodi non sovrapposti (l'IC rolling window=50 era inflato ~30× dall'autocorrelazione, fix 2026-06-02), **directional accuracy** (segno), e a valle il backtest (Sharpe, profit factor, WHR, n_trade). ⚠ Vedi §7quater: su questa linea le metriche in-sample **anti-correlano** col backtest.

**Inferenza sul confronto fra due forecast — perché serve l'HAC.** Un rapporto di QLIKE dice *quanto*, non *se sia distinguibile dal rumore*. Il test canonico è **Diebold-Mariano** sul differenziale di loss `d_t = L_A,t − L_B,t`: `DM = d̄ / √(V̂/n)`. Il punto delicato è `V̂`: il target somma **h barre**, quindi due campioni a distanza < h condividono realizzazioni e `d_t` è **fortemente autocorrelato**. Con varianza iid lo standard error è sottostimato di circa `√h` e il p-value diventa fittizio. Si usa quindi una varianza **HAC (Newey-West, kernel di Bartlett)** con lag `q = h−1`, più la correzione small-sample di **Harvey-Leybourne-Newbold** e una t di Student a `n−1` gradi. La numerosità che governa l'incertezza è `n_eff ≈ n/h`, non `n`: a h=30 e n≈6.5k sono **~216 osservazioni indipendenti**. Implementazione: `diebold_mariano()` in `quantsys/model/vol_metrics.py`, esposta dal giudice come output **descrittivo** — le soglie di gate restano i rapporti di QLIKE pre-registrati, mai il p-value (aggiungere una condizione a risultati visti sarebbe goalpost-moving, §12.1).

## 7quater. Distribution shift val→test

**Fatto empirico strutturale (misurato sul dataset 1m, ri-confermato a 1h sulla linea direzionale).** Sulla linea **direzionale** le metriche in-sample (`val_nll`, Spearman/WHR walk-forward) **anti-correlano** col backtest OOS: ottimizzare regole guidate da metriche in-sample peggiora sistematicamente il PnL. Conseguenze operative codificate nel `PROTOCOLLO SPERIMENTALE` (val-first, gate pre-registrati, flag inerti): ogni lever di trading è stato validato su `QUANTSYS_BACKTEST_SPLIT=val` e **FALLITO OOS** (entry a soglia/rango, calibrazione σ, cadenza, esposizione continua: il corpus dei flag inerti è elencato in §12.5, i numeri in `STATUS.md`). L'edge direzionale reale esiste **solo regime-condizionato** (R0 Quiet: Spearman +0.13÷0.19 stabile OOS) ma è edge di **rango**, non catturato da una entry a soglia |μ|.

⚠ L'anti-correlazione è **specifica del target direzionale**: sulla vol (`log_rv`) val e test sono coerenti, ed è la ragione per cui il PASS vol-S conta come edge OOS e non come overfit del test split. Formulazione generale del fatto: **Parte VI, punto 2**. Diversità cross-arch degli errori e razionale dell'ensembling: §7.

---

# Parte IV — Inferenza

*L'inferenza compone il forward dei modelli (μ/σ/ν in z-score) → denormalizzazione z→raw (Parte I, invariante) → Monte Carlo opzionale (§8). Il trading layer che consuma queste quantità è in Parte V (direzionale, legacy).*

## 8. Monte Carlo

Per ogni nuova candela, il sistema genera **2000 scenari di prezzo alternativi** (`mc.n_paths` in config) per le prossime 30 barre (= 30 ore al timeframe corrente 1h), usando le predizioni dell'ensemble come guida e aggiungendo variabilità stocastica calibrata sulla volatilità corrente.

La volatilità è stimata con **GJR-GARCH(1,1)**: la variante GJR aggiunge un termine di asimmetria che amplifica l'update di volatilità in risposta a shock negativi (leverage effect). **Parametri RI-STIMATI su rendimenti 1h il 2026-07-15** (`config/default.yaml → montecarlo`: `ω=1.026e-6, α=0.1011, γ=0.0052, β=0.8732`; QMLE gaussiano + variance targeting su 65.450 barre 2019→2026-06-22, script `scripts/vol/estimate_gjr_1h.py`, report `results/vols/gjr_params_1h.json`). Persistence 0.977 (half-life 30h), σ incondizionata 0.67%/barra (~62% annua). Nota empirica: a frequenza oraria γ≈0.005 — il leverage effect è quasi nullo sul campione, l'asimmetria emerge alle frequenze giornaliere. Il cap anti-esplosione della σ per barra è ora parametrico (`gjr_sigma_cap`: 0.13 a 1h, 0.01 1m-era in `config/interval/1m.yaml`); i valori 1m-era completi vivono nell'overlay 1m per il rollback.

Il risultato è una stima empirica della distribuzione del prezzo a orizzonte h: da essa si leggono probabilità di superamento di un livello e quantili di coda (es. il 5° percentile come worst case). Il MC **non è sul critical path** del backtest: è diagnostica e sizing-support, non generatore di segnale.

---

# Parte V — Trading layer direzionale (legacy, KILLED OOS)

## 9. Generazione del segnale

> **Nota di linea.** Le sezioni §9–§11 (Parte V) descrivono il **trading layer DIREZIONALE** (`target_type: ret`) — codice intatto come baseline ma **KILLED OOS** (vedi orientamento in testa). La linea di produzione (vol/opzioni) non passa da questo path: dal segnale RV-vs-IV (`edge = log(rv_pred / var_iv)`) lo straddle ATM su Deribit è gestito da `scripts/04b_vol_paper.py` (direction-neutral, hold-to-expiry), non da `SignalGenerator`/`RiskManager`.

Il segnale operativo (BUY / SELL / HOLD) combina più elementi:

**Conviction score** — direzione prevista dall'ensemble, ampiezza del movimento atteso, incertezza della previsione. Alta conviction richiede che (a) la direzione sia chiara, (b) il movimento atteso superi le commissioni (0.1% per lato), (c) l'incertezza sia bassa.

**Filtri di qualità**:
- Rendimento atteso > soglia minima (per coprire commissioni)
- Volatilità prevista non troppo alta (mercato caotico → skip)
- Regime BTC compatibile (soglie di ingresso più conservative nel regime ad alta σ², full Kelly in quello intermedio). ⚠ Il mapping regola↔indice di regime è hardcoded ed è **STALE** finché non lo si ri-deriva dalle varianze del run corrente (§4, corollario del label switching).

---

## 10. Gestione del rischio

**Kelly sizing**: size proporzionale all'edge statistico stimato e inversamente proporzionale alla varianza. Segnale forte + mercato calmo → rischio maggiore; segnale debole + alta vola → rischio minore. Rischio massimo per operazione: 1% del capitale.

**Stop loss dinamico (ATR)**: non % fissa ma basato sull'ATR. Mercato volatile → stop più lontano (no stoppato da rumore). Mercato calmo → stop più vicino (limita la perdita).

**Trailing stop**: in profitto, lo stop sale col prezzo proteggendo i guadagni. Distanza proporzionale all'ATR corrente.

**Circuit breaker**: se il drawdown supera il **15%** del capitale (`risk.max_drawdown_stop` in config), il sistema smette di aprire nuove posizioni. Protezione finale contro periodi prolungati di perdite (possibile cambiamento strutturale del mercato non addestrato). DD calcolato **mark-to-market ad ogni candela** (cash + size_usd + unrealized_pnl, aggiornato in `update_trailing`): in live scatta anche se una singola posizione va in forte perdita non realizzata, senza aspettare la chiusura. Recovery automatica quando il DD rientra sotto il 70% della soglia (es. <10.5% su soglia 15%).

**Risk layer greeks-aware (A7, skeleton — NON cablato).** Il risk manager sopra è delta-one: per il book opzioni esiste `quantsys/trading/greeks_risk.py` — cap di **vega netta** (e delta netto) pre-trade con scaling al bordo del cap (gli ordini che riducono l'esposizione passano sempre), circuit breaker su **vega-loss mark-to-market** (stessa isteresi trip/recovery del CB delta-one) e **margin simulation Deribit inverse** (IM/MM short options + perp; standard margin per-leg, approssimazione conservativa dichiarata — no portfolio margin). Entra nel critical path solo quando il sizing passa da 1 contratto fisso a Kelly-su-edge (v2 post-gate).

---

## 11. Esecuzione live

Il `LiveEngine` (`scripts/04_live_signals.py`) si connette a Binance via WebSocket e, a ogni candela **chiusa**, esegue la stessa catena del backtest: feature con la normalizzazione del training → sequenza delle ultime 120 barre → forward → denormalizzazione → Monte Carlo → conviction score → eventuale apertura/chiusura di posizione (**paper trading**, nessun ordine reale) → persistenza di stato e segnale. Lo snapshot macro è rinfrescato in background ogni ora per non bloccare il feed.

### ✅ Stato attuale: BLOCKER #1 RISOLTO (2026-06-05) — parity live↔training chiusa

Il path di produzione live è ora allineato al training **by-design** (single source of truth `FeatureBuilder`):
`LiveCandleBuffer`(ring 50k OHLCV grezze) → `FeatureAssembler` → `FeatureBuilder.build(fit=False, normalize=True)` (**104 feature canoniche**, stesso ordine, scaler globale dal `PipelineState`) → `LiveEngine._deterministic_predict` (forward deterministico + `denormalize_predictions`) → `SignalGenerator`. L'`EnsembleModel` di produzione non espone `predict_with_uncertainty`, quindi il ramo MC-dropout non scatta in live e il forward è bit-identico al backtest.

**Validazione (gate go/no-go entrambi verdi):** Gate 1 parity FEATURE (`tests/test_live_training_parity.py` + `scripts/99_replay_live_vs_training.py`) → max|Δ|=0; Gate 2 parity SEGNALE → Δμ=Δσ=0, side identico. Il vecchio `LiveFeatureBuffer` (39 feature) è deprecato, resta solo come utility ATR/sanity.

⚠ La parity chiusa significa che i segnali live **riflettono fedelmente il backtest** — e il backtest direzionale è **negativo OOS** (edge a soglia/rango esaurito). Il `LiveEngine` direzionale **non è in esecuzione**: la produzione forward è la linea vol/opzioni (`04b`). Questo path resta come baseline verificata e come infrastruttura riutilizzabile, non come strategia da avviare.

### Robustezza operativa 24/7

Tre di queste safety net sono **invarianti di correttezza**, non dettagli operativi:
- **Dimensionamento del buffer di lookback**: `max(window_size + 60, max_rolling_window + 60) = 260` candele. Deve dominare la finestra rolling **più lunga**, altrimenti quella feature è silenziosamente costante in live e la parity col training si rompe senza errori (caso reale: buffer 180 → `price_vs_ma200m` sempre zero).
- **Separazione candela in formazione vs buffer chiuso**: solo le kline con `k.x == True` entrano nel buffer; le parziali stanno in `_pending_candle` e vengono scartate al reconnect WS. È una condizione di **causalità**: una candela non chiusa contiene informazione incompleta e non ripetibile.
- **Guard `forecast_horizon` e `interval`**: `LiveEngine.__init__` solleva `RuntimeError` se `cfg.data.forecast_horizon != PipelineState.forecast_horizon` o se l'interval della config differisce da `PipelineState.interval_minutes` — impedisce di servire un modello addestrato per un orizzonte o un timeframe diversi. Stesso pattern in backtest (§5).
- **Checkpoint atomici**: `EarlyStopping` scrive su `.tmp` + `os.replace()` (rename atomico cross-platform) — nessun checkpoint troncato se il processo muore durante il save.

Le restanti (thread-safety del refresh funding sotto `threading.Lock()`, log rotation tollerante ai file-lock Windows) sono di esercizio: dettaglio in `START.it.md`.

---

# Parte VI — Lettura scientifica trasversale

Al netto della cronaca, i filoni chiusi hanno stabilito tre fatti che sono **teoria** e non aneddoto:
1. **Momenti PARI vs DISPARI.** Su questo asset generalizzano OOS i momenti **pari** (varianza, RV, QLIKE); i momenti **dispari** (segno della direzione, asimmetria firmata della semivarianza) sono impredicibili **sia per il NN sia per le baseline econometriche** — HAR-RS sul rapporto di semivarianze fa peggio della costante. Non è un limite di capacità del modello: è una proprietà del processo.
2. **Il distribution shift val→test è una proprietà del TARGET, non della pipeline.** Sul direzionale le metriche in-sample (`val_nll`, Spearman/WHR walk-forward) **anti-correlano** col backtest OOS; sulla vol (`log_rv`) val e test sono **coerenti** (il QLIKE su val predice quello su test). Stessa pipeline, stesso scaler, stesso schema di split: cambia solo il target.
3. **Il muro del direzionale a 1m era di MAGNITUDINE, non di segno** (~1.5 bps di effetto contro ~26 bps di costo round-trip). A 1h il muro dei costi cade (cost/σ da ~1.9–3.3× a ~0.25–0.42×, |μ| raw ≈ 43 bps) **ma non emerge skill direzionale OOS**: il fallimento non era imputabile alla frizione, e la sua rimozione non produce edge.

Corollario operativo: ogni ipotesi nuova va pesata con questo prior e ogni gate pre-registrato **prima** di girare. La **cronaca** degli esperimenti (date, gate, numeri run-per-run) non vive qui: `CHANGELOG.it.md`, `STATUS.md` (periodo corrente + gate aperti), `docs/STATUS_ARCHIVE_2026H1.md` (storico ante 2026-07-08, read-only).

---

## 12. Protocollo sperimentale e corpus dei risultati negativi

Questa sezione è la **sintesi degli esiti**, non la cronaca: ogni filone chiuso è riportato con la metrica di gate, la soglia pre-dichiarata e il numero ottenuto. È deliberatamente asimmetrica verso i fallimenti — sono la parte del progetto con il maggior valore informativo, perché delimitano dove l'edge NON è.

### 12.1 Protocollo — 5 passi obbligatori

1. **Pre-registrare il gate PRIMA di girare**: metriche, soglie e numero minimo di osservazioni, scritti e committati. Vieta il goalpost-moving a risultati visti.
2. **Val-first**: si valida su `val`; il test split si tocca **una volta sola**, a gate val superato.
3. **Ogni lever sperimentale è un env-flag inerte di default**: zero impatto sul path di produzione, reversibile, documentato con il suo **esito**.
4. **Esito negativo = scritto comunque.** I kill documentati sono il vaccino contro il re-test involontario.
5. **Dopo ogni sweep si ripristina lo stato di produzione**: env azzerati, sandbox eliminate, run pulito.

**Condizione di conteggio ex-ante.** Se un gate ha una condizione sul numero minimo di osservazioni (per regime, per expiry), va verificata **prima** di consumare GPU: se è model-independent l'esito è predeterminato, e l'esperimento restituisce "nessuna conclusione" invece di un risultato. Due gate sono stati chiusi così senza spendere un'ora di training.

**Confronti solo a parità di scaler.** Un candidato va giudicato contro una **baseline riaddestrata sullo stesso dataset e scaler**, mai contro il modello in carica: il distribution shift dello scaler produce differenze dell'ordine del 4-5% in QLIKE, cioè più grandi dell'effetto che si sta misurando.

### 12.2 Linea attiva — volatilità a 1h

**Quale baseline vale per quale affermazione — pannello di riconciliazione.** Questa sezione
nomina **quattro** denominatori (naive, HAR-RV, HAR-CJ, HAR-C) perché la baseline è stata resa
progressivamente più forte da tre gate successivi. Due ruoli **non vanno mai fusi**: il
denominatore del **gate pre-registrato**, che è congelato al 2026-06-10, e quello del **claim
pubblicato**, che è cambiato due volte da allora. Sono affermazioni diverse su misure diverse, ed
entrambe sono vere.

| affermazione | denominatore | numeri già pubblicati sotto | ruolo oggi |
|---|---|---|---|
| **Gate pre-registrato** (2026-06-10) — `QLIKE_NN ≤ 0.95·QLIKE_HAR` **e** `< QLIKE_naive` | **HAR-RV** | test −30% (0.257 vs 0.368), naive 0.807 | **superato, e congelato**: resta valido rispetto a quella baseline e **non si ri-esegue** — cambiarne il denominatore a posteriori sarebbe goalpost-moving al contrario |
| **Significatività del vantaggio** (DM+HAC, 2026-07-26) | **HAR-RV** | val −26.6% `p = 7.3·10⁻⁵` · test −36.1% `p = 1.7·10⁻⁶` → banda −27% ÷ −36% | misura di inferenza, **non** un gate |
| **Controllo di robustezza C2** (2026-07-30) | **HAR-CJ** | val −22.6% · test −31.6%, `p ≤ 4.3·10⁻⁴` | baseline **intermedia**, superata da C3 — ⚠ è da qui che viene il `p ≤ 4.3·10⁻⁴` citato altrove, che quindi **non** è misurato contro HAR-C |
| **Claim pubblicato** (dal 2026-07-31, gate C3) | **HAR-C** | **−22.42% ÷ −31.65%** | **corrente** — è questa la baseline di riferimento |

⚠ **Gli estremi della banda sono `val` e `test`, non un intervallo di confidenza:** −22.42% è
val, −31.65% è test, e i decimali identificano la coppia modello/npz/config (paragrafo
PRECISIONE in coda alla sezione). Leggerli come incertezza è l'errore che il pannello esiste per
impedire.

⚠ **Il giudice stampa il ruolo accanto a ogni numero** (`scripts/vol/dev_vols_qlike.py`): i
blocchi delle baseline aggiuntive restano fuori da `metrics`/`gate`, quindi il gate continua a
essere calcolato contro HAR-RV mentre il claim si legge contro HAR-C. Confonderli è esattamente
ciò che il pannello a tre baseline dello stdout rende impossibile.

**PASS validato.** ⚠ **Baseline di riferimento cambiata il 2026-07-30 (gate C2) e ri-specificata il 2026-07-31 (gate C3): il claim corrente e' contro HAR-C, banda −22.42% ÷ −31.65%** (ri-espressa il 2026-08-05 alla precisione dell'artefatto canonico — **stessi numeri, non una nuova misura**: fino ad allora la banda era −23% ÷ −32%, con l'estremo inferiore ereditato da HAR-CJ e mai riallineato ad HAR-C; vedi il paragrafo sulla PRECISIONE in coda a questa sezione) — vedi i paragrafi dedicati piu' sotto, **compreso quello sulla PROVENIENZA del numeratore**, che dal 2026-08-04 la lega a un artefatto verificabile (`models/canonical_1h_vols/`, gate R1). Quanto segue e' il PASS **come fu registrato**, contro HAR-RV, e resta valido rispetto a quella baseline. Con target `log_rv` il forecast NN batteva HAR-RV del **30% in QLIKE su test** (0.257 vs 0.368; naive per persistenza 0.807), con val→test coerenti. Giudice: `scripts/vol/dev_vols_qlike.py` (gate pre-registrato: `QLIKE_NN ≤ 0.95·QLIKE_HAR` **e** `< QLIKE_naive`). Modello: iTransformer a 5 membri. ⚠ Nessun backtest di trading sui modelli vol: `03_backtest.py` non ha senso su un target di varianza.

**Significatività del confronto (Diebold-Mariano, 2026-07-26).** Il rapporto di QLIKE è una stima puntuale: l'inferenza richiede una varianza **HAC**, perché il target somma h=30 barre e le finestre si sovrappongono (§7ter). Su una coppia modello/scaler riaddestrata sullo stesso dataset — 5 seed, nessun contatto col test in training — il vantaggio su HAR-RV è: **val −26.6%** (0.26206 vs 0.35698), DM = −3.97, **p = 7.3·10⁻⁵**; **test −36.1%** (0.23631 vs 0.36998), DM = −4.79, **p = 1.7·10⁻⁶**; HAC lag 29, n ≈ 6.5k, **n_eff ≈ 216**. Il vantaggio **sopravvive** alla correzione per sovrapposizione. Il NN batte HAR in **ogni regime**, stress incluso e validato su test (r0 0.570 · r1 0.542 · r2 0.695 come rapporti NN/HAR). ⚠ Il −36.1% e il −30.2% storico **non sono la stessa misura**: finestre di test diverse (il dataset è stato esteso) e modello riaddestrato — contro HAR-RV la banda è **−27% ÷ −36% secondo split e vintage**, con p ≤ 1.7·10⁻⁶. ⚠⚠ **Questi numeri sono misurati contro HAR-RV, che dal 2026-07-30 NON è più la baseline di riferimento:** il gate C2 ha mostrato che HAR-CJ è una baseline significativamente più forte e la **banda pubblicata è ora −22.42% ÷ −31.65%** (contro HAR-C, dopo C3; scritta −23% ÷ −32% fino al 2026-08-05) — vedi il paragrafo seguente.

**Estimando ottimizzato vs estimando giudicato (nota aperta, il claim NON è intaccato).** QLIKE è una loss propria per previsioni di varianza: la sua speranza è minimizzata dalla **media** condizionale di RV. Il modello di produzione ottimizza invece τ=0.5, cioè la **mediana** condizionale di log-RV (§7.0), e il giudice inverte con `exp()` senza correzione di Jensen (`qlike_from_z` in `quantsys/model/vol_metrics.py`): poiché `exp` è monotona si ottiene la mediana di RV, che sotto asimmetria sta sistematicamente **sotto** la media. La stessa omissione vale per la baseline — `har_fold_qlike` esponenzia la previsione OLS senza smearing — quindi **il confronto resta simmetrico e il PASS regge**. Due asimmetrie fini restano da tenere a mente: (i) l'OLS di HAR stima la **media** condizionale di log-RV mentre il NN ne stima la **mediana**, e coincidono solo se i residui in log sono simmetrici; (ii) una correzione di tipo **smearing** (Duan 1983) applicata a **entrambi** i lati è un lever mai testato — come tale richiede una pre-registrazione (§12.1) prima di qualunque run, e **non** va applicata al volo a un claim già pubblicato. **Aggiornamento 2026-07-28: la pre-registrazione è stata scritta ed è APERTA (gate C1 in `STATUS.md`), MAI eseguita** — nessun QLIKE corretto è stato calcolato su nessuno split. Vi è dichiarata ex-ante anche la direzione attesa: poiché il fattore di Duan cresce con la dispersione dei residui in log e il NN ha MSE-log più basso della baseline, ci si attende che **HAR guadagni più del NN**, cioè una **riduzione** del vantaggio misurato. L'adozione è subordinata a una soglia di **materialità** (spostamento del rapporto ≥0.02), per non riscrivere un claim pubblicato sulla base di rumore. **Aggiornamento 2026-07-29: la correzione è ora IMPLEMENTATA come leva inerte e mai eseguita.** `duan_smearing` (stimatore non parametrico ŝ = media di exp(ε) sui residui in log) vive in `quantsys/model/vol_metrics.py`; `qlike_from_z` e `har_fold_qlike` accettano un parametro `smear` con **default 1.0 = identità**; il giudice `dev_vols_qlike.py` la accende solo con `QUANTSYS_QLIKE_SMEARING=1` e stima ŝ **esclusivamente sui residui di train** (per il NN, con una passata di inferenza sul train split). A flag spento il report è **bit-identico** a quello storico, verificato con un A/B contro la versione pre-patch del giudice. L'`mse_log` resta deliberatamente **non corretto**: sulla scala log la loss quadratica è minimizzata dalla mediana, che è ciò che il modello stima — la correzione riguarda il solo estimando di livello giudicato da QLIKE. **Aggiornamento 2026-07-30 — gate C1 ESEGUITO su val (one-shot, 5 seed riaddestrati in sandbox): la condizione ① è FALLITA e la correzione NON è adottata.** Numeri, riportati qualunque sia il segno come vincolava la pre-registrazione: ŝ_NN = 1.6186, ŝ_HAR = 1.5836, ŝ_naive = 1.9145 (tutti da soli residui train); QLIKE del NN **peggiora** 0.26143 → 0.40257, mentre HAR migliora 0.35698 → 0.34075 e naive 0.71288 → 0.54442. Il rapporto NN/HAR passerebbe da 0.7323 a 1.1814 (Δ = +0.4491, ampiamente sopra la soglia di materialità 0.02), ma il gate è AND e la ① richiede `QLIKE_smear ≤ QLIKE_raw` su **entrambi** i lati: un lato peggiora ⇒ la correzione non è un miglioramento uniforme di specificazione ⇒ **non adottata, giudice invariato, banda pubblicata −27% ÷ −36% invariata**. Due letture da tenere. (i) La **direzione attesa è stata falsificata**: era pre-dichiarato ŝ_NN < ŝ_HAR (il NN ha MSE-log più basso), invece ŝ_NN > ŝ_HAR — perché ŝ = E[exp(ε)] è dominato dalla **coda destra** dei residui in log, non dalla loro dispersione complessiva, e il NN ha coda destra più pesante pur avendo MSE-log minore (0.6021 vs 0.6944). (ii) L'esito **non dimostra** che il vantaggio del NN sia immune dal disallineamento mediana-vs-media: dimostra che *questa* correzione globale non lo risolve, perché inflaziona di un fattore costante un modello la cui dispersione condizionale dei residui non è costante, e QLIKE penalizza la sovrastima risultante. La nota resta dunque **testata e non adottata**, non "risolta"; il flag `QUANTSYS_QLIKE_SMEARING` resta inerte di default come documentazione eseguibile del fallimento.

**La baseline del confronto — controllo aperto (C2, pre-reg 2026-07-30).** La banda pubblicata è misurata contro **HAR-RV semplice** (Corsi 2009). La prima obiezione legittima è se la baseline fosse una baseline *forte*: su un asset con salti frequenti la variante standard è **HAR-CJ** (Andersen-Bollerslev-Diebold 2007), che separa la varianza realizzata in componente continua e componente di salto via **bipower variation** `BV = (π/2)·Σ|r_i||r_{i−1}|`, con `J = max(RV−BV, 0)` e `C = RV − J`. **ESITO 2026-07-30 — PASS 4/4 su val e su test: HAR-CJ è adottata come baseline di riferimento e la banda è riscritta a −23% ÷ −32%.** HAR-CJ batte HAR-RV su entrambi gli split (val 0.33788 vs 0.35698, −5.35%; test 0.34572 vs 0.36998, −6.56%) in modo **significativo** (DM con varianza HAC: p ≈ 2·10⁻⁴ su val, 1.5·10⁻⁵ su test) → **il contro-argomento pre-dichiarato non si è verificato**: a risoluzione oraria la specificazione HAR-CJ *prevede meglio* (sul meccanismo, vedi la qualificazione sotto). Contro questa baseline più forte il NN mantiene un vantaggio del **22.6% su val e 31.6% su test** (ratio 0.7737 e 0.6837), con p ≤ 4.3·10⁻⁴. Lettura: fra **un ottavo e un sesto** del vantaggio storicamente pubblicato era attribuibile alla debolezza della baseline — 4.14 punti su 26.77 di vantaggio su val (**15.5%**) e 4.48 su 36.11 su test (**12.4%**); il resto sopravvive. Il Δratio è **quasi identico sui due split**, quindi l'effetto è strutturale e non idiosincratico — è la ragione principale per cui il risultato è credibile. Il claim ne esce **più difendibile**: la prima obiezione che un lettore competente muove al confronto è ora chiusa con un numero. ⚠ **Diagnostica documentata, non invalidante:** i coefficienti OLS sui salti sono numericamente estremi (`J[h,w,m] = +44.164, −1.227, −89.441` contro un `C[h,w,m] = 0.241, 0.423, 0.228` del tutto normale), firma di **multicollinearità fra regressori a scala minuscola** — a 1h i salti sono piccoli e `log(1+J) ≈ J`. Il risultato regge perché la regressione è stimata sui soli dati di train e migliora QLIKE **fuori campione** su entrambi gli split; una ri-specificazione (scalatura, regolarizzazione) richiederebbe una **nuova pre-registrazione**, esclusa ex-ante da questa. **⚠ Qualificazione dall'audit di fine giornata (2026-07-30):** la stabilita' dei coefficienti e' stata misurata rifittando l'OLS sulle due meta' del train, e i termini di salto **non sono identificati** — `J[h,w,m]` passa da `(40.3, 11.4, -179.1)` a `(105.0, -179.6, -116.8)`, con il coefficiente settimanale che **cambia segno** e magnitudine di 16x; i coefficienti continui restano invece ragionevolmente stabili `(0.271, 0.373, 0.259)` vs `(0.207, 0.462, 0.164)`. Condition number del design: **5.4e+04** contro 1.2e+02 di HAR-RV, e i regressori di salto hanno deviazione standard ~1000x piu' piccola delle componenti continue (0.0013 vs 1.14). **Conseguenza sull'interpretazione, non sull'esito:** e' dimostrato che la *specificazione* HAR-CJ prevede meglio fuori campione su due split disgiunti, NON che la componente di *salto* porti informazione. La spiegazione piu' probabile e' che il guadagno venga dall'usare **C al posto di RV** come regressore — C = min(RV, BV) e' una misura jump-robust, cioe' un segnale piu' pulito — e i coefficienti continui vicini a quelli di HAR-RV lo supportano. L'esperimento che distingue le due spiegazioni e' **HAR con la sola C, senza J**: e' una variante di estimatore, **esclusa ex-ante dalla ② di C2**, quindi richiede una NUOVA pre-registrazione e non e' stata eseguita. Caveat operativo: una baseline con parametri non identificati e' **fragile** a un rifit su finestre diverse — da tenere presente se HAR-CJ viene usata fuori da questo confronto. Il gate ha seguito la stessa disciplina di C1 (un solo estimatore, soglia di materialità, vincolo anti-goalpost esplicito). Il disegno è appaiato in senso stretto — il lato NN è **costante** fra i due rapporti, cambia solo il denominatore — quindi non c'è asimmetria di seed-draw né rischio cross-scaler. Implementazione: `build_har_cj_frame` + `har_cj_fold_qlike` in `quantsys/model/vol_metrics.py`, test in `tests/test_har_cj_baseline.py`. Introdotta come leva `QUANTSYS_HAR_CJ=1` inerte di default (inerzia verificata con A/B contro il giudice pre-patch); **il flag è stato RIMOSSO il 2026-07-31** alla chiusura di C3 e la baseline è ora calcolata sempre — vedi il paragrafo seguente. ⚠ **Da non confondere con A4**, che usa la stessa decomposizione come **feature di input** (`features.har_cj`, `tests/test_har_cj.py`): stesso oggetto econometrico, due ruoli opposti — A4 rende il modello più forte ed è dentro la classe chiusa in §12.4, C2 rende il **test** più difficile e ne è fuori. Caveat dichiarato ex-ante: a campionamento **orario** la bipower variation è un estimatore rumoroso (la decomposizione dà il meglio a 5 minuti), quindi è concreto lo scenario in cui HAR-CJ non migliori affatto — da cui la condizione ① del gate, che in quel caso restituisce "nessuna conclusione" e non un FAIL del claim.

**Attribuzione del guadagno di HAR-CJ — CHIUSA (C3, pre-reg ed esecuzione 2026-07-31).** La qualificazione dell'audit sopra lasciava una domanda aperta: HAR-CJ prevede meglio, ma *perché*? Le due spiegazioni erano la **sostituzione** del regressore (`C = min(RV,BV)` è jump-robust, cioè un segnale meno rumoroso di `RV`) e la **decomposizione** vera e propria (i salti portano informazione loro). Il confronto a tre — HAR-RV vs **HAR-C** (sole componenti continue, 3 regressori) vs HAR-CJ (6 regressori) sugli stessi campioni — le distingue. **ESITO: la SOSTITUZIONE spiega tutto; i salti non aggiungono nulla di misurabile. L'interpretazione "a 1h la decomposizione ha contenuto informativo" è FALSIFICATA.** Numeri: HAR-C = **0.33698** su val e **0.34584** su test, contro HAR-RV 0.35698/0.36998 e HAR-CJ 0.33788/0.34572. Due test DM appaiati (HAC, h=30, α=0.01 con Bonferroni familywise 0.02): **Test A** `DM(C, RV)` = −3.735 (p = 1.9·10⁻⁴) su val e −4.140 (p = 3.5·10⁻⁵) su test → HAR-C batte HAR-RV in modo **significativo su entrambi**; **Test B** `DM(CJ, C)` = +1.155 (p = 0.25) e −0.100 (p = 0.92) → i termini di salto **non aggiungono nulla**, e su test la statistica è praticamente **zero** con n = 6486. La quota di guadagno attribuibile alla sola sostituzione è `φ = (Q_RV − Q_C)/(Q_RV − Q_CJ)` = **+1.047 su val e +0.995 su test**: il 100%. Il segno di Test B **si inverte fra gli split** con magnitudini dello 0.03÷0.27%, cioè due modelli che si scambiano il primato per rumore. ⚠ **Il confronto di Test A è neutrale alla complessità, ed è ciò che lo rende conclusivo:** HAR-RV e HAR-C hanno **lo stesso numero di regressori** (3 + costante), cambia solo la *definizione* del regressore — non c'è vantaggio di parsimonia da scontare, il guadagno è puramente informativo. E i 3 regressori in più di HAR-CJ, unica differenza fra le due, non comprano nulla. **Meccanismo:** è `BV` a fare il lavoro, come **stimatore robusto**, non `J` come segnale — i salti sono rumore da *togliere* dal predittore, non informazione da *aggiungere*. Coerente con la dicotomia momenti pari/dispari (§12.3): la componente di salto è un evento raro e firmato, la stessa famiglia di quantità impredicibili su questo asset per NN *e* per le baseline econometriche. **Conseguenze applicate:** (i) **HAR-C è la baseline di riferimento** — stessa accuratezza di HAR-CJ ma **450× meglio condizionata** (condition number 119.9 contro 5.43e+04) e con parametri **identificati**: fra due strumenti di misura equivalenti si tiene quello stabile; (ii) la **banda pubblicata NON cambia** — NN/HAR-C = 0.7758 su val (−22.4%) e 0.6835 su test (−31.7%), contro −22.6%/−31.6% verso HAR-CJ: alla precisione pubblicata **−23% ÷ −32%** è identica, e nessuna GPU è stata spesa perché il numeratore NN era già registrato sullo stesso npz (controllo di vintage: HAR-RV e HAR-CJ riprodotti cifra per cifra su entrambi gli split); (iii) la **ri-specificazione di HAR-CJ** (scalatura/regolarizzazione dei salti) aperta da C2 è **priva di oggetto** e chiusa senza costo — non si regolarizzano coefficienti di regressori che non portano informazione; (iv) il **verdetto** di C2 resta valido: HAR-CJ *è* più forte di HAR-RV e il claim vi sopravvive, semplicemente non per la ragione che le era stata attribuita. Implementazione: `HAR_C_COLS` + `har_c_fold_qlike` in `quantsys/model/vol_metrics.py` (riusa il frame CJ, quindi il campione è identico per costruzione), inerzia provata con A/B end-to-end contro il giudice pre-patch (43 chiavi comuni, 0 differenze), test in `tests/test_har_c_baseline.py`. **ADOZIONE 2026-07-31 — i due flag `QUANTSYS_HAR_CJ`/`QUANTSYS_HAR_C` sono stati RIMOSSI, non accesi:** HAR-C e HAR-CJ sono ora calcolate a ogni run. Un flag sempre acceso non è una leva ma una via di fallimento in più, e la proprietà che i flag proteggevano — riprodurre il report storico — è già garantita dal version control (`git show <commit>:scripts/vol/dev_vols_qlike.py`, il meccanismo con cui le tre prove di inerzia sono state fatte); duplicarlo con un flag di compatibilità sarebbe reimplementare git dentro l'applicazione. ⚠ **Invariante preservato e verificato:** i blocchi restano fuori da `metrics`/`gate`, quindi il **gate** pre-registrato del 2026-06-10 continua a usare **HAR-RV** come denominatore mentre il **claim** usa HAR-C — sono due cose diverse e lo stdout stampa il ruolo accanto a ogni numero, perché confonderli è l'errore che il pannello a tre baseline esiste per rendere impossibile. Run di controllo senza flag: 103 chiavi identiche al report C3, `metrics` e `gate` invariati. ⚠ **Avvertenza di peeking dichiarata ex-ante:** due dei tre numeri (HAR-RV e HAR-CJ) erano già noti dal 30/07, quindi il gate era strutturalmente più debole di C1/C2 — la disciplina adottata è stata ancorare **entrambe** le statistiche di decisione a HAR-C, l'unica quantità ignota, e usare `φ` solo come descrittiva perché il suo denominatore era un numero già visto.

**Provenienza del numeratore della banda pubblicata — CHIARITA (2026-08-01), e con essa un limite di riproducibilità che va dichiarato.** La banda **−22.42% ÷ −31.65%** ha come numeratore la QLIKE di una **coppia modello/scaler RIADDESTRATA** sull'npz corrente (val **0.26143**, test **0.23637**), non quella del checkpoint congelato in `models/itransformer`, che è il **restore del PASS di giugno**. La distinzione non è pedanteria: sullo stesso identico campione il checkpoint di giugno dà val **0.27470** e test **0.24453**, cioè rapporti NN/HAR-C di 0.8152 e 0.7071 (−18.5% e −29.3%) invece di 0.7758 e 0.6835. **Il campione non c'entra:** `n`, HAR-RV, HAR-C, HAR-CJ e la naive coincidono **cifra per cifra** fra tutti i report recenti (val n=6485, test n=6486) — a variare è **solo** il modello. ⚠ **La ragione per cui il checkpoint di giugno NON è il numeratore giusto è metodologica, non di comodo:** il suo `PipelineState` porta `target_scale = 1.4375922` e un RobustScaler diverso (md5 di `center_`/`scale_` distinti) da quello canonico dell'npz corrente (`target_scale = 1.4268685`). Valutarlo sul dataset attuale significa dargli input normalizzati con uno scaler e denormalizzarne μ con un altro: la differenza che ne esce è in parte **artefatto di scaler**, non skill — la stessa classe dell'A8 −4.94% che a parità di scaler valeva −0.79% (§12.4). Una coppia riaddestrata è addestrata **e** valutata dentro lo stesso vintage, quindi è l'unico confronto pulito. ⚠ **Limite dichiarato dal 2026-08-01 al 2026-08-04, ora CHIUSO — vedi il paragrafo R1 in coda.** La sandbox che aveva prodotto il numeratore era stata **eliminata** al ripristino dello stato production (passo 5 del protocollo), quindi la banda **non era riproducibile alla cifra**. La spiegazione allora scritta — «~0.2 punti di incertezza di **seed-draw**», dedotta dallo scarto fra due repliche (val 0.26206 contro 0.26143, rapporti 0.7777 contro 0.7758) — è stata **misurata il 2026-08-04 e si è rivelata sbagliata**: a seed, config e npz fissi il protocollo è **deterministico** e la dispersione di ri-addestramento è **zero** (R1 riproduce 0.26143 e 0.23637 alla decima cifra). Lo scarto fra le due repliche è reale ma **non è rumore di sorteggio RNG**: nasce da una differenza fra quelle due run che il **2026-08-04 è stata identificata: il VINTAGE MACRO dentro l'npz**. `01b_download_macro.py` ricarica gli split e sostituisce **solo** `X_macro_{split}`, lasciando intatti `X_*`, `y_*`, `t_*`; la macro è **input del modello** (90 colonne, macro embedding attivo) ma **non entra in nessuna baseline HAR**, che leggono solo RV/target — da cui la firma osservata, NN che si sposta e baseline identiche cifra per cifra. L'allineamento temporale è esatto: due soli rewrite dell'npz (19/07 16:54:57 e 30/07 20:55:02); tutte le run del cluster 0.26206 stanno fra i due, tutte quelle del cluster 0.26143 dopo il secondo, e la prima di queste parte **87 secondi** dopo la riscrittura. ⚠ E non è un semplice append: il `MacroNormalizer` è **rifittato whole-df** e riapplicato a tutte le righe, quindi allungare la serie sposta mediana e IQR e cambia i valori macro **anche delle righe storiche** — è lo "strumento vs stato" già documentato sul path live, qui misurato sul lato training. Le alternative sono **escluse, non ignorate**: il seed (Δ = 0, misurato), il batch (811 batch/epoca in tutte le run) e il codice (i due soli commit che toccano il path di training nella finestra sono uno di solo logging e uno inerte a flag spento, che ricade sullo stesso `scaled_dot_product_attention` e non aggiunge parametri, quindi non consuma RNG). ⚠ **Buco che ne discende, dichiarato:** il guard di identità dello scaler copre il RobustScaler dei prezzi e `target_scale`, **non** la normalizzazione macro — che non vive nel `PipelineState` canonico (`0 macro features`). Esiste quindi un **secondo asse di vintage non coperto**: due modelli possono passare `matches: true` ed essere stati addestrati su macro diverse, con uno scarto misurato di **0.0019** sul rapporto. Confrontare numeri NN attraverso un refresh macro è un confronto cross-vintage tanto quanto attraverso uno scaler diverso. **CHIUSO — gate M1 eseguito il 2026-08-05, PASS ⓪①②③④, zero GPU.** `02_train.py` registra ora nel `PipelineState` l'impronta del blocco macro dell'npz effettivamente consumato (md5 per split di `X_macro_*`, ordine e conteggio delle colonne, dtype; fonte `measured`), e i tre giudici vol la ri-calcolano sull'npz corrente e fail-fastano sul mismatch, con via di fuga esplicita `--allow-macro-mismatch` **separata** da quella dello scaler perché i due assi sono indipendenti. Inerzia verificata contro i report archiviati di R1: **118 chiavi comuni, zero differenze numeriche su entrambi gli split** (le sole due differenze sono le etichette di path del blocco `provenance`), quindi il numeratore pubblicato non si muove di un bit. Controllo positivo a due livelli in `tests/test_macro_vintage_guard.py` (21 test): una singola cella modificata, un riordino di colonne a valori identici e un cambio di dtype devono tutti far scattare il guard — senza, un guard che ritornasse sempre `true` avrebbe superato l'inerzia in modo perfetto. ⚠ **Due limiti dichiarati, non chiusi.** (i) Il controllo positivo è **sintetico**: il vintage macro V1 non esiste più e ricostruirlo richiederebbe di rilanciare `01b`, cioè riscrivere l'npz congelato — quindi è dimostrato che il guard distingue due blocchi macro diversi, **non** che avrebbe intercettato quell'evento storico. (ii) I modelli anteriori a M1 — `models/itransformer`, `models/backup_1h_vols` e **l'artefatto canonico stesso** — non portano l'impronta e restano `matches: null`, cioè **provenienza macro non verificabile**. Il backfill documentale previsto dalla pre-registrazione **non è stato eseguito, deliberatamente**: un'impronta ricalcolata oggi dall'npz corrente combacerebbe **per costruzione**, quindi non porterebbe alcuna evidenza e convertirebbe soltanto un onesto "ignoto" in un rassicurante `IDENTICO` — che è esattamente il modo di fallire che la condizione ② del gate esisteva per impedire, entrato dalla porta principale. La provenienza macro dell'artefatto resta affidata alla riga datata di `PROVENANCE.md`, che è una dichiarazione e si legge come tale. ⚠ **Meccanismo sufficiente, esibito dal braccio diagnostico B di R1 (2026-08-04):** riaddestrare a `batch_size 128`/`gradient_accumulation_steps 1` invece di `64`/`2` — un knob **puramente computazionale**, a dati, architettura e seed identici — sposta il rapporto da 0.7758 a **0.7690**, cioè **Δ = 0.0068**, ben **3.5×** lo scarto fra i due cluster. Non prova quale differenza separasse quelle due run, ma stabilisce che una scelta di config **basta** a produrne lo scarto mentre il seed, misurato, non lo produce affatto. **Conseguenza sulla lettura della banda:** gli estremi portano un'incertezza di **~±0.7 punti percentuali rispetto alla configurazione di training scelta**, e questa incertezza **non è stocastica** — si elimina dichiarando la config, non mediando su repliche. La config della coppia canonica è quella di produzione, dichiarata in `models/canonical_1h_vols/config.json`. ⚠ Il rapporto della seconda replica era già stato corretto il 2026-08-03 (la versione precedente riportava 0.7738, che è il rapporto della *prima* replica contro **HAR-CJ** e non quello della seconda contro **HAR-C**). **Conseguenza per chi legge:** la banda è un'affermazione sul **protocollo di addestramento** applicato al dataset corrente, non sul singolo file di checkpoint presente in `models/`; e i campi `metrics.nn` di `results/vols/qlike_report_1h_{val,test}_c3.json` **non sono** il numeratore della banda e non vanno usati come tali. **Correzioni applicate perché non ricapiti:** (i) `dev_vols_qlike.py` **fail-fast** se lo scaler del modello ≠ scaler canonico dell'npz, con via di fuga esplicita `--allow-scaler-mismatch` che marca il report come non confrontabile (guard visto fallire proprio sul modello di produzione); (ii) ogni report porta ora un blocco **`provenance`** con model dir, arch, npz e impronta dei due scaler — un numero non può più restare orfano del modello che l'ha prodotto; (iii) `tests/test_scaler_identity_guard.py`. **RISOLTO — gate R1 eseguito il 2026-08-04, PASS su tutte le condizioni pre-registrate.** La coppia canonica è stata addestrata a config di produzione **invariata** sull'npz congelato e vive ora come artefatto permanente in **`models/canonical_1h_vols/`** (con `PROVENANCE.md`, i due report del giudice e le impronte di scaler). Esiti: ⓪ baseline riprodotte **cifra per cifra** su entrambi gli split (val n=6485, test n=6486) → stesso npz, non un dataset nuovo; ① `provenance.matches = true` **senza** `--allow-scaler-mismatch`; ② gate storico contro **HAR-RV** superato (val 0.26143 ≤ 0.33913, test 0.23637 ≤ 0.35149, entrambi ≪ naive); ③④ materialità rispettata — **NN/HAR-C = 0.7758 su val (−22.4%) e 0.6835 su test (−31.7%)**, contro soglie pre-dichiarate di 0.80 e 0.71. **La banda pubblicata non cambia di una cifra**: il numeratore della coppia canonica coincide **esattamente** con quello già pubblicato (val 0.26143, test 0.23637). Ciò che cambia è lo **statuto** del claim — da affermazione sul protocollo di addestramento ad artefatto verificabile, ri-giudicabile con `python scripts/vol/dev_vols_qlike.py --arch canonical_1h_vols`. ⚠ **Ciò che il PASS NON autorizza — e che non è stato fatto:** la promozione in `models/itransformer` e sul VPS. Sostituire il modello di produzione cambierebbe l'input di `04b` **dentro campioni forward pre-registrati aperti**, la stessa violazione del refresh macro dentro un campione: è una decisione separata e datata, subordinata alla loro chiusura. Fino ad allora la coppia canonica vive **accanto** al production, non al suo posto — e il modello che alimenta il live resta quello con `target_scale = 1.4375922`, disallineato rispetto all'npz corrente e correttamente rifiutato dal guard.

**Precisione della banda — ri-espressa il 2026-08-05, senza ri-misurare nulla.** La banda è ora **−22.42% ÷ −31.65%**, cioè i rapporti NN/HAR-C della coppia canonica scritti per esteso: val `0.7757926` e test `0.6834522`, entrambi leggibili in `models/canonical_1h_vols/`. **Nessun run, nessuna GPU, nessun numero nuovo** — cambia la scrittura, non la misura. Le due cifre si muovono per ragioni **diverse**, e vale la pena distinguerle. L'estremo **inferiore** era **stale**: −23% è l'arrotondamento del −22.6% che C2 misurò contro **HAR-CJ** il 2026-07-30, mantenuto quando C3 sostituì il denominatore con HAR-C e mai riallineato; contro HAR-C il valore è sempre stato −22.42%, e lo scarto era **conservativo** (la banda dichiarava meno vantaggio di quello misurato), che è la ragione per cui non era un'urgenza. L'estremo **superiore** non era stale ma **arrotondato al punto**: −31.65% → −32%, ed era l'unico dei due arrotondato nella direzione che **favorisce** il claim. Portare entrambi a due decimali toglie l'asimmetria — pubblicare una cifra precisa dove conviene e una arrotondata dove conviene è il genere di dettaglio che un lettore competente nota per primo, e costa più credibilità di quanto valga il mezzo punto. ⚠ **Le due cifre decimali NON sono una dichiarazione di incertezza, e leggerle così sarebbe un errore grosso:** identificano *quale* coppia (modello, npz, config) produce il numero, non un intervallo di confidenza. L'incertezza vera, misurata il 2026-08-04, è **~±0.7 punti percentuali rispetto alla configurazione di training** (braccio B di R1: `batch_size 128`/`ga 1` sposta il rapporto di 0.0068) più **0.0019 rispetto al vintage macro** dell'npz, mentre rispetto al **seed è esattamente zero**. Nessuna delle tre è stocastica: sono sensibilità a scelte deterministiche, e si eliminano **dichiarando la coppia** — che è esattamente ciò che i due decimali fanno — non mediando su repliche né allargando la banda.

**L'edge è specifico della risoluzione oraria.** La verifica cross-risoluzione a RV-30min è **FAIL su val** (QLIKE NN/HAR 1.0127 > 0.95): il risultato non si trasferisce cambiando la scala della barra.

**Monetizzazione (braccio short-vol, forward test).** L'edge VRP è strutturalmente confermato sul backtest storico FHS-GJR-GARCH 2019→2026 (n=2538; l'edge è **Trending-driven**, non Stress: la lettura "Stress = miglior Sharpe" era artefatto di un haircut costante). Ma il gate vero è il live: su Deribit testnet il **gate v1 pre-registrato è FAIL 0/3**, con `always-short` a +0.0396 — cioè il VRP è positivo e il braccio resta sensato, mentre **la regola v1 non lo monetizza**. Distinzione permanente da tenere: *skill predittiva misurata* ≠ *monetizzazione*.

**V2 delta-hedged — gate pre-registrato CHIUSO il 2026-08-11: FAIL 2/3, e il drag è quasi tutto fee.** Campione forward `n = 20` settlement con hedge attivo (19/07 → 11/08, esclusa per pre-dichiarazione la posizione già in essere all'attivazione). ① **varianza: PASS con margine** — `var(hedged)/var(unhedged) = 0.447`, cioè **−55.3%** contro il −40% richiesto: l'hedge fa esattamente ciò che doveva fare al secondo momento. ② **costo: FAIL** — `mean(hedged) − mean(unhedged) = −0.001312 BTC = −0.647·SE`, contro un budget pre-registrato di −0.25·SE (2.6× la soglia). ③ n ≥ 20: PASS. **Decomposizione del drag** (identità `hedged − unhedged = gross − fee − funding`, residuo 1.7e−18): **fee perp 75.9%** (−0.000996 BTC/trade su 76 ribilanciamenti, mediana 3.5/trade), gross perp −0.000305 (23.2%, mean-zero by design e a n=20 non distinguibile da zero), **funding 0.9%** (−0.000012). ⚠ **L'ipotesi pre-dichiarata era giusta sulla variabile e sbagliata sulla componente:** il rischio scritto era «fee di churn **+ funding**», col funding indicato come la grande incognita *mai misurata sulla serie* — misurato, vale **meno dell'1%**. Contro-fattuale a fee nulle: drag −0.156·SE → ② passerebbe e il gate sarebbe PASS 3/3. ⚠ **Qualificazione onesta, che non sposta il verdetto:** la ② è un **budget**, non un test di significatività — il t appaiato su `hedged − unhedged` è **−1.051** (hedged migliore in 7/20 trade), quindi ciò che è dimostrato è che l'hedge **non compra PnL** e che il suo costo di realizzazione a size 1 contratto consuma un multiplo del budget dichiarato, **non** che il drag sia negativo in popolazione. **Conseguenza pre-dichiarata applicata:** `--hedge` marcato FALLITO e disattivato, la **v1 unhedged resta il design paper di produzione**; il sizing v2 (HAR-q90) e A7 greeks-aware **non** si sbloccano, perché erano condizionati al PASS. **L'ipotesi B2 (hedge = purificatore del VRP) muore sul costo di realizzazione, non sulla teoria** — la ① è la prova che la teoria reggeva. È la terza volta nel progetto che un effetto misurato non sopravvive ai costi di transazione, dopo il muro dei costi a 1m e il KILL net-of-cost dell'IVS relative-value.

**MFIV-comparatore v2 — gate pre-registrato CHIUSO il 2026-08-18: FAIL, e il valore permanente sta nel descrittivo.** Domanda: l'edge di `04b` usa come comparatore la IV ATM interpolata a 30h; la **MFIV@30h model-free** (integrale VIX-style sulla strip OTM) è il var-swap rate corretto, che l'ATM sottostima per la convessità dello smile. Migliora il **ranking** dei PnL realizzati? Campione appaiato `n = 41` expiry daily (soglia pre-registrata 40; stesse expiry per i due bracci, `RV_pred` comune). ① `Δρ = ρ_MFIV − ρ_ATM = +0.0343` contro il **+0.05** richiesto: **FAIL**. ② segno di `Δρ` **non** coerente sulle due metà cronologiche (−0.0015 / +0.0610): **FAIL**. ③ `n ≥ 40`: PASS. `ρ_ATM = −0.1439`, `ρ_MFIV = −0.1096` (Spearman di `−edge_x` contro la PnL short). **L'esito era predetto ex-ante dalla pre-registrazione stessa:** se il wedge in log-varianza fosse **costante**, `edge_MFIV = edge_ATM − c` e i due Spearman sarebbero identici per **invarianza di rango** — il gate misurava esclusivamente se la *variazione temporale* del wedge aggiunge potere di ranking. Misurato sui 41 tick d'entry: mediana del log-wedge **0.2005**, interdecile **0.1733** — livello grande e stabile, dispersione che sposta poco l'ordinamento, quindi `Δρ ≈ 0`. Con la SE di uno Spearman a `n=41` ≈ 0.16 (dichiarata ex-ante) un `Δρ` di +0.034 è dentro il rumore: **FAIL, non un "quasi"**. **Conseguenza pre-dichiarata applicata:** il comparatore live resta **ATM IV**, MFIV resta **colonna diagnostica permanente**, item chiuso, nessuna pre-reg v3. ⚠ **Descrittivo non-gating — ri-stima del break-even short-vol** (il valore permanente dell'esperimento, dovuto qualunque fosse l'esito): sui tick d'entry la MFIV prezza la varianza **+22.2%** sopra l'ATM interpolata (p10 +13.4%, p90 +34.9%), cioè **+10.55%** in volatilità (p10 +6.50%, p90 +16.14%). Il backtest storico dava break-even VRP = 0% con un fair-value FHS ≈ IV ATM: misurato contro il var-swap rate corretto, lo stesso pareggio corrisponde a una varianza realizzata **18.2% sotto** il rate model-free — il cuscinetto del braccio short-vol è più ampio di quanto l'ATM mostrasse, di **20.1 punti-log di varianza** mediani. ⚠ Non è PnL in più: `04b` vende lo straddle **ATM** e incassa il premio ATM: il wedge dice che il **premio disponibile nel mercato** è più ricco del comparatore, non che la posizione corrente ne raccolga di più — argomento a favore di strutture che vendono una porzione maggiore della strip (lo **strangle 8%** del backtest storico va già in quella direzione). ⚠ Diagnostica non decisionale: **entrambi i ρ sono negativi** e a `n=41` nessuno dei due è distinguibile da zero — nessuna relazione rilevabile fra edge e PnL short sotto nessuno dei due comparatori, coerente col FAIL 0/3 del gate v1. Record macchina: `results/vols/mfiv_comparator_report.json`.

**Addendum ingegneristico (2026-09-13/15, locale, non deployato, nessun claim scientifico toccato).** L'esecutore adattivo dietro `--adaptive` (journal durabile su disco, `adaptive_entry_journal.json`, che blocca `tick()`/`main()` finché non è verificato flat o riconciliato manualmente) aveva tre lacune di correttezza, corrette senza toccare la regola pre-registrata: (a) fee/timing di fill osservati dai trade REALI erano trattati come completi anche con copertura parziale o malformata (id duplicati, strumento/ordine disallineati, quantità che non sommano al fill noto) — ora `_verify_trade_history` verifica la copertura e, se incompleta, fee e `fill_span_s` restano **ignoti** (mai zero, mai il tempo di ricezione locale al posto del fill); inoltre lo span usava il max-min degli **ultimi** fill per gamba, sottostimandolo quando una gamba aveva più fill — ora è il primo-ultimo **globale** su tutte le gambe di entry. (b) se l'entry adattiva di un tick lasciava il journal aperto (esito `blocked_operator_review`), la coda dello stesso tick registrava comunque uno snapshot diagnostico "flat" nonostante l'esposizione reale fosse ignota — ora quella coda (diagnostica + leg hedge) si salta finché il journal sopravvive. (c) l'identità dei trade era **opzionale** nella verifica (un trade privo di `order_id`/strumento/verso passava: la copertura risultava verificata pur non avendo nulla da verificare) e un `trade_id` non hashabile sollevava dentro una funzione non protetta, interrompendo il journaling a ordini già partiti — ora l'identità è richiesta e ogni caso non verificabile degrada a ignoto; inoltre strumento e verso concreti di ogni gamba, che vivevano **solo** nel journal cancellato a flat verificato, sono ora persistiti nel record di esecuzione e di recovery. Nessuna delle tre correzioni cambia la regola d'entry, il sizing o la logica di settlement; regressione in `tests/test_adaptive_structure.py` (40/40, dopo la revisione indipendente del diff: identità richiesta anche nel verificatore dell'ordine, `filled` parziale trattato come ambiguo). Nessun deploy sul VPS, nessun avvio FT1. Il 2026-09-17 è stato committato il giudice FT1 richiesto dall'emendamento 1 prima del go-live (`scripts/vol/ft1_execution_judge.py`, sola lettura, sentinelle sulle costanti congelate e sulle regole di conteggio, controllo positivo del `c_roll` congelato a mediana 0.0649-0.0663 contro lo 0.065 ex-ante); il go-live resta un atto esplicito.

**SignatureHAR — gate pre-registrato CHIUSO il 2026-08-25: FAIL su val, e il valore sta in ciò che ha falsificato del prior.** Domanda: i termini di *path signature* — la famiglia di feature che la letteratura sui percorsi vende come rappresentazione completa di una traiettoria — aggiungono potere predittivo alla baseline **HAR-C** sul target `log_rv` a 1h? **Costruzione congelata prima di girare:** finestra causale `W = 24` barre orarie, percorso 2-D **aumentato col tempo**, **log-signature di profondità 3** (5 termini indipendenti per `d = 2`; le relazioni di shuffle sono già rimosse dal logaritmo) **+ 1** termine di variazione quadratica dal percorso **lead-lag** = 6 colonne sopra le 3 di HAR-C, in **forma chiusa via identità di Chen** — nessuna dipendenza nuova, `signatory`/`iisignature` non entrano nel progetto. Stessa `build_har_cj_frame`, stesso train, stessa QLIKE del giudice: **fra le due specificazioni cambia SOLO il set di regressori**. **Condizione ③ ex-ante:** sul percorso lead-lag il termine antisimmetrico di livello 2 **è** la variazione quadratica della finestra — verificato **numericamente sui segmenti** e non assunto, scarto relativo massimo `2.8e-15`, con `ρ(log QV, log RV_W) = 1.000000`. Ma la ridondanza **contro la baseline** è falsificata: `ρ` contro `xc_h` vale `0.9439` a `W = 24` e `0.9760` a `W = 30` (finestra appaiata a `h`), Spearman `0.9345`/`0.9707`, sotto la soglia `0.99` pre-dichiarata. La causa è misurata, non congetturata: `xc_h` è `log(C_h)`, **non** `log(RV_h)` — C3 aveva sostituito HAR-RV con HAR-C, che i salti li rimuove **per decisione**, e il ramo era stato scritto contro il regressore della baseline **precedente**; la parte non spiegata è il salto (`R²(log QV | HAR-C) = 0.953`, residuo correlato `0.356` con `xj_h`). **Esito del gate (val, `n = 6485`):** baseline riprodotta cifra per cifra — `QLIKE(HAR-C) = 0.336979` sia da `har_c_fold_qlike` sia dalla catena della sonda, scarto `< 1e-12`; **controllo positivo ACCESO** (colonna oracolo calibrata per bisezione a `Δ = −0.004290` esatto, `p = 0.0028`), quindi lo strumento risolve un effetto della taglia che interessa e il FAIL **è interpretabile**; candidato `QLIKE = 0.332913`, cioè `Δ = −0.004066`, `DM = −3.184`, `p = 0.0015` (HAC lag 29, `n_eff = 216.2`) — **significativo ma SUB-MATERIALE**, corto di `0.000223` sulla soglia `0.33269`, il **94.8%** della barra. In conseguenza editoriale, che è ciò che la soglia misura: la banda pubblicata passerebbe da **−22.42% a −21.47%**, cioè **0.947 punti percentuali**, sotto il punto percentuale richiesto. ⚠ **La soglia non è stata toccata:** era derivata dalla banda a numeri non visti, ed è esattamente il caso per cui esisteva — la pre-reg avvertiva che «un Δ materiale con `p > 0.05` è un FAIL, non un quasi», ed è arrivato il simmetrico. **Meccanismo, dalla decomposizione descrittiva per braccio** (p **non** corretti per molteplicità, su uno split già consumato dal gate: generano ipotesi, non le confermano): il termine **pari** di ordine 2 non porta nulla (`Δ = −0.000829`, `p = 0.262`), mentre i termini di **ordinamento** portano il grosso — area di Lévy `−0.000540` (`p = 0.032`), livello 3 `−0.002131` (`p = 0.039`), insieme `−0.002966` (`p = 0.007`). **Il prior pre-registrato (FAIL ~85%) ha indovinato il verdetto e sbagliato ENTRAMBI i meccanismi:** il ramo di ordine 2 è nullo, ma per il risultato di **C3** — ciò che aggiunge rispetto a `C` è il **salto**, e i salti sono rumore da togliere, non segnale da aggiungere — non per la ridondanza prevista; il ramo dell'ordinamento è **falsificato in direzione**, ed è l'errore concettuale che vale la pena registrare: la dicotomia pari/dispari (§12.3) dice che i momenti dispari sono impredicibili **come TARGET**, non che input dispari siano inutili per prevedere un target **pari** — usare il segno del percorso per prevedere varianza è ciò che fa il termine di leva di un GJR, che in questo repo è già stimato. **Il filone si chiude a questo scale** (la finestra `h`) e non si riapre con «più profondità»: la profondità 4 aggiunge solo altri termini di ordinamento, che sono già stati misurati qui. Sonda: `scripts/vol/sig_har_probe.py`, **sola lettura**; record macchina `results/vols/sig_har_probe_1h_val.json`; **`test` non è stato toccato** e `dev_vols_qlike.py` non è stato modificato, perché giudica campioni forward pre-registrati aperti.

### 12.3 Corpus KILL — filoni chiusi

Da non riaprire senza un'**ipotesi nuova** (non un nuovo iperparametro):

| Filone | Esito e numero |
|---|---|
| Direzionale a 1m | Muro dei **costi**: effetto ~1.5 bps contro ~26 bps di costo round-trip |
| Pivot 1m→1h | A 1h il muro dei costi cade (cost/σ da ~1.9-3.3× a ~0.25-0.42×, \|μ\| ≈ 43 bps) ma **nessuna skill direzionale OOS**: gate pre-registrato fallito **4/4** a 13 **e** 23 bps |
| Probe cross-sectional | KILL: nessun IC cross-sezionale sfruttabile |
| Semivarianza firmata (`log_rs_ratio`) | FAIL su test: NN/HAR-RS MSE 0.9952 (gate ≤0.95), signDA 0.459, e **HAR-RS fa peggio della costante** → l'asimmetria è impredicibile *per tutti* |
| IVS relative-value | KILL **net-of-cost**: struttura reale (i residui revertono) ma netto −2.3/−3.8 vol-pt per leg, ~50× sotto lo spread — vivrebbe solo da market-maker |

### 12.3-bis Controllo positivo: tre casi, tre modi di fallire

**Il caso che giustifica la condizione di controllo positivo (B1 stadio 1, pre-registrato ed eseguito 2026-07-31).** Domanda: l'order-book L2 porta informazione incrementale sulla RV a **3 ore** oltre i lag di RV? Disegno: due OLS **annidate** sugli stessi punti — baseline HAR-C, candidato HAR-C + tre feature L2 non firmate scelte da diagnostiche **target-free** — previsioni fuori campione a finestra espansiva con **embargo di h−1** (il target somma h ore successive: addestrare sulle ultime h−1 osservazioni sarebbe leakage), loss QLIKE, Diebold-Mariano appaiato. Target costruito da barre a **1 minuto** (~180 quadrati per osservazione invece di 3). `n_eval = 289`, `n_eff = 96.3`. **ESITO: NESSUNA CONCLUSIONE.** QLIKE: baseline 0.46389 · candidato 0.48615 (ratio 1.0480) · **naive persistence 0.40188**. La condizione ④ pre-registrata — *la baseline deve battere la naive, altrimenti il confronto principale è ininterpretabile* — è **fallita**: HAR-C a 3 ore perde dalla persistenza del 13.4% in stima puntuale (DM +1.724, p=0.086). **Perché conta:** senza quella condizione l'esito riportabile sarebbe stato "candidato peggiore del 4.8% → L2 non porta informazione", cioè un **falso negativo pubblicabile**. Il candidato è peggiore di una baseline che è peggiore del non fare niente, quindi quel 4.8% non misura L2: misura che l'apparato non funziona a quell'orizzonte. **Il difetto è nel disegno, non nell'implementazione:** la finestra espansiva è stata scelta per massimizzare i punti di valutazione, e così facendo ha fatto stimare 4 parametri su ≤400 osservazioni contro una naive a **zero** parametri — mentre l'HAR di produzione è fittato su 51.882. A ciò si aggiunge un errore di prior: l'HAR dà il meglio a orizzonti giornalieri-settimanali, e a 3 ore la componente dominante è quella recente, cioè quasi esattamente ciò che calcola la naive. **Nessuna variante è stata girata a numeri visti** (vincolo anti-goalpost della pre-registrazione): riaprire richiede un nuovo gate. **Lezione trasferibile:** in un confronto fra due modelli, la condizione che protegge davvero non è quella sul candidato ma quella sulla **baseline** — e va scritta prima, perché a risultati visti "la baseline era debole" suona come una scusa invece che come un controllo.

**Il secondo caso, e fallisce in modo opposto (E1 stadio 2, pre-registrato 2026-07-31, eseguito 2026-09-10).** Domanda: l'edge del previsore contro l'implicita — `x = log(rv_pred / var_iv)` — ha contenuto predittivo sull'esito realizzato `y = log(RV / var_iv)`, cioè il modello batte la previsione del **mercato** e non solo una baseline econometrica? Unità: expiry giornaliera a tenor ~30h, un'osservazione ciascuna, tick di decisione l'ultimo con entrambe le quantità finite in `[E−33h, E−27h]`. Disegno confermativo su expiry liquidate **dopo** il commit della pre-registrazione, preceduto da uno stadio esplorativo senza soglie sulla finestra già registrata (la PnL di quelle expiry aveva già fallito un gate, quindi portavano informazione parziale sull'esito). `n = 40`, finestra 2026-08-01 → 2026-09-09. **ESITO: NESSUNA CONCLUSIONE.** Accordo di segno 0.3500 (HAC lag 1, t −1.855); Spearman −0.2644 con IC95 a blocchi [−0.5629, +0.0572]; **controllo positivo: QLIKE 0.59250 (modello) vs 0.97617 (naive persistence a 30h), DM −1.165, p 0.2510, `n_eff` 20.** **Perché è il caso complementare a B1:** là la baseline **perdeva** dalla naive in stima puntuale e il difetto era di **disegno** — 4 parametri stimati su ≤400 osservazioni contro una naive a zero parametri. Qui il modello **batte** la naive del 39.3% in QLIKE, con la differenza nel verso giusto; ciò che manca è la **significatività**. Il controllo non dice che l'apparato è rotto: dice che a questa numerosità non è possibile dimostrare che funzioni, e senza quella dimostrazione le due statistiche principali non sono interpretabili. **Il difetto sta nella pre-registrazione, non nei numeri:** la sezione di potenza aveva dimensionato ex-ante l'effetto minimo rilevabile delle due statistiche principali (|accordo − 0.5| ≈ 0.26, ρ ≈ 0.53) e **mai quello del controllo**, che è la condizione che ha effettivamente vincolato — tanto più che il Diebold-Mariano è calcolato con un fattore di sovrapposizione che dimezza il campione (`n_eff = n/2`), più conservativo di quello usato per le altre due. **Lezione trasferibile, e diversa da quella di B1:** un controllo positivo obbligatorio è una condizione di PASS a tutti gli effetti e va dimensionato in potenza con la stessa cura delle statistiche principali; altrimenti si costruisce un gate che **non può concludere in nessuna direzione**, e lo si scopre a campione consumato. Entrambe le statistiche principali cadono peraltro dentro la banda non rilevabile fissata prima del run (|accordo − 0.5| = 0.15, |ρ| = 0.264), quindi l'esito è anche un **limite superiore misurato**: l'effetto, se esiste, è sotto quelle soglie. ⚠ **Nessuna inversione della regola è licenziata** dal segno negativo delle due statistiche: la condizione era pre-dichiarata a una coda, sotto "nessuna conclusione" quei numeri sono ininterpretabili per costruzione, e il vincolo anti-goalpost della pre-registrazione richiede un nuovo gate per qualunque variante — inversione del segno ed estensione di `n` incluse.

**Il terzo caso: un controllo accoppiato all'ipotesi (ENC1, pre-registrato ed eseguito il 2026-10-21).** Domanda: la previsione NN della log-RV a 30h contiene informazione **oltre la vol implicita**? Regressione di encompassing `log RV_fwd = c + β_IV·log var_DVOL + β_NN·log RV̂_NN`, HAC lag 30, modello `canonical_1h_vols`, candela DVOL che chiude esattamente all'istante di decisione, split val (6485 righe, `n_eff` ≈ 216, copertura 100%). **ESITO: NESSUNA CONCLUSIONE.** Statistica principale: **β_NN = +1.011, t HAC +12.95** (p a una coda < 10⁻⁴, molto sotto la soglia Holm pre-registrata di 0.025); l'R² passa da 0.253 con la sola implicita a 0.504. Il controllo positivo così come congelato — **β_IV > 0 con t HAC ≥ 3 nella stessa regressione** — è **fallito**: β_IV +0.357, t +2.48. **Perché è un terzo modo di fallire, diverso da B1 ed E1:** il controllo doveva dimostrare che allineamento e target erano corretti, ma era posto sul coefficiente **condizionato** dell'implicita, che si riduce proprio quando l'alternativa è vera: se il modello ingloba l'implicita, β_IV va a zero. Il controllo era quindi **anti-correlato con l'ipotesi sotto test**, e un PASS forte della statistica principale lo ha fatto fallire. L'apparato non è rotto: nella regressione con la sola implicita, sulle stesse righe, β_IV vale +1.512 con t +9.20. La pre-registrazione ha congelato il coefficiente congiunto (l'argomento di potenza citava la stima congiunta live), quindi la fedeltà alla pre-reg dà NESSUNA CONCLUSIONE e lo stadio test non è stato eseguito. **Lezione trasferibile:** un controllo positivo deve essere **ortogonale** all'ipotesi; deve poter passare sia che l'ipotesi sia vera sia che sia falsa. Letture dichiarate, non decisionali: con HAR-C come terzo regressore, β_NN +1.045 (t +12.69) e β_HAR-C −0.137 (t −1.12); β_NN tra +0.86 e +1.10 in tutti e tre i terzili di DVOL. ⚠ **Questi numeri non muovono la banda pubblicata** (domanda diversa, su un campione già usato per il claim NN-vs-HAR) e **contraddicono il quadro live**: sulla serie di `04b` (17/06 → 20/10/2026, comparatore ATM 30h, esplorativo) β_NN vale −0.05. La divergenza fra val 2025 e live 2026 è aperta, ed è la domanda che viene dopo.

### 12.4 Lever di training falsificati sulla linea vol

Tutti giudicati **contro una baseline riaddestrata** sullo stesso dataset e scaler, soglia di PASS −3% in QLIKE:

- **Mixup** (`mixup_alpha` 0→0.2): −0.79% → FAIL. Nota metodologica di primo ordine: una misura descrittiva precedente dava −4.94%, ma era **artefatto di distribution shift** (confronto cross-scaler contro il modello in carica). È l'origine della regola in §12.1.
- **DVOL come feature** (IV risk-neutral di Deribit, 3 colonne, asof causale): −1.02% → FAIL. L'MSE in log migliora del 6% ma **QLIKE no** → il segnale sposta la media della log-RV senza migliorare la calibrazione della varianza, che è ciò che QLIKE penalizza. Lettura: mismatch di tenor 30d→30h + il NN cattura già l'informazione IV attraverso le non-linearità sui lag di RV.
- **Calibrazione dei quantili** e **pesi di membro per-QLIKE**: FAIL su val.

**Sparsity dell'attention (A10) — FALSIFICATO 2026-07-30, e con esso si CHIUDE la classe.** Esito su val, bracci appaiati riaddestrati sullo stesso npz: **QLIKE 0.26191 (candidato) vs 0.26143 (baseline) → +0.18%**, cioè marginalmente peggiore contro una soglia di −3% → FAIL. Le altre tre condizioni passavano: nessun regime qualificato distrutto (r0 0.28336 ≤ 1.05×0.28433; r2 0.25387 ≤ 1.05×0.25177), campione valido (n=6485, r0+r2 qualificati), e soprattutto il **manipulation check ④ superato con ampio margine**: `H_norm` medio 0.62725 sul candidato contro 0.82942 sulla baseline, **−24.4%** contro una soglia di −5%. Questo rende il FAIL massimamente informativo: la penalità **ha** concentrato le mappe di attention come previsto, e il QLIKE non si è mosso → **l'ipotesi è falsificata, non l'implementazione**. La dispersione dell'attention su correlazioni spurie fra le 104 variate non è il collo di bottiglia; il collo di bottiglia misurato resta il **campione effettivo** (~1.7k finestre indipendenti). Si ripresenta inoltre la firma già vista su DVOL: **MSE-log migliora (0.5939 vs 0.6021, −1.4%) mentre QLIKE no** — due leve indipendenti che spostano la media condizionale di log-RV senza migliorare la calibrazione della varianza. **Conseguenza dichiarata ex-ante e ora applicata: la classe "lever di training sulla linea vol" è chiusa.** A10 era l'ultimo candidato; il prossimo guadagno va cercato in **dati nuovi** (order-book L2 in raccolta forward, A4 HAR-CJ) o nella **monetizzazione** (braccio short-vol), non in un'altra variante di training. Il codice della penalità resta **inerte a 0.0** come documentazione eseguibile; l'overlay è stato eliminato. Descrizione tecnica della leva, per il lettore che voglia replicare:

**La leva (A10, `model.attn_entropy_lambda`, inerte a 0.0).** Nell'iTransformer i token sono le **variate** (F=104) mentre le finestre effettivamente indipendenti sono ~1.7k (overlap del target 29/30): l'attention può disperdersi su correlazioni **spurie** fra feature. La leva aggiunge all'obiettivo un termine `λ·H_norm`, con `H_norm` = entropia media di riga delle mappe di attention **normalizzata per log N** (N = token della sequenza) → `H_norm ∈ [0,1]`, quindi λ è per costruzione il costo **massimo** in unità di loss; λ=0.01 è fissato da questa regola, **non** da uno sweep. È regolarizzazione **strutturale** (dove guarda il modello), non riduzione di capacità. Implementata 2026-07-29 ed eseguita il 2026-07-30: a λ=0 il layer non materializza la matrice N×N e resta su `F.scaled_dot_product_attention` (path bit-identico, `state_dict` invariato, checkpoint storici caricabili — test `tests/test_attn_entropy.py`); a λ>0 il softmax è esplicito e in float32 anche sotto AMP, rinunciando a Flash-Attention su quel path. La **misura** è disaccoppiata dalla **penalizzazione** (`set_attn_entropy`): serve a misurare `H_norm` anche sul braccio baseline, addestrato a λ=0, per il manipulation check del gate — se la penalità non ha abbassato l'entropia, il run ha misurato l'implementazione e non l'ipotesi. In inference la misura è **sempre spenta**, così il giudice valuta i due bracci con la stessa implementazione di attention. Sonda: `scripts/vol/attn_entropy_probe.py`. Prior onesto dichiarato prima del run: **basso** — nessun lever di training era mai passato su questa linea; l'esito lo ha confermato.

### 12.5 Realizzazione: perché l'edge di rango non diventa PnL

Sul direzionale sono stati implementati e validati sette lever di realizzazione, **tutti inerti di default** in `scripts/03_backtest.py` e tutti falliti OOS: gating per regime (`QUANTSYS_REGIME_ALLOW`, `_INVERT`), entry rank-based discreta, cadenza decisionale (`QUANTSYS_DECISION_CADENCE`), esposizione continua proporzionale al percentile causale di μ (`QUANTSYS_RANK_EXPOSURE`), uscita puramente temporale (`QUANTSYS_HORIZON_EXIT`), ricalibrazione di σ (`QUANTSYS_SIGMA_SCALE`: l'ottimo è ≈1.0, ridurre σ **peggiora**), gate cost-aware su |μ| (`QUANTSYS_MIN_EXPECTED_RET`: a 1h non vincolante). Restano nel codice come **documentazione eseguibile del fallimento**.

**Lettura unica del corpus:** l'edge direzionale è di **rango**, non di soglia, e **non sopravvive alla macchina di realizzazione** — la PnL è dominata dal path di SL/TP, non dal rendimento all'orizzonte. Né il gating per regime né la ricalibrazione di σ producono PnL OOS.

**Safety net da non rimuovere** (guard fail-fast deliberati, non difensivismo): `RuntimeError` se `σ_max ≥ 0.05·√interval_minutes` in spazio raw (scala con √Δt: intercetta i bug di denormalizzazione da 30-100×, non la crescita legittima della vol di barra); validazione di `forecast_horizon` **e** `interval` fra training e inferenza; identità dello **scaler** modello↔dataset (`check_model_dataset_scaler`); allineamento `merge_asof` test↔candele raw con `len == n_test`; floor `sl_d = max(sl_d, price×1e-4)`; checkpoint atomici (`.tmp` + `os.replace`); **guard anti-degradazione del walk-forward regime** (`RegimeMarkovSwitching`, 2026-08-02: `RuntimeError` se ZERO fit Markov-Switching riescono — il risultato sarebbe la **prior uniforme** `1/n_regimes` travestita da probabilità di regime — o se la frazione di fit falliti supera `max_fit_failure_ratio`, default 0.5; stesso guard rispecchiato in `continue_walkforward`, dove il fallimento silenzioso produce invece parametri **stantii**. ⚠ **Soglia esercitata su dati reali il 2026-08-05**, perché una soglia di abort mai misurata sul campo è essa stessa un rischio di disponibilità: walk-forward read-only su **2 anni di candele vere** (17.520 ore, 2024-08→2026-08) a cadenza di produzione (burn-in 30gg, retrain 90gg) → **8 fit su 8 riusciti, `fail_ratio` = 0.000, copertura delle probabilità filtrate 100.0%** (16.800/16.800), quindi **margine 0.5** rispetto alla soglia e nessun rischio che il guard abortisca un rebuild legittimo. `last_fit_diagnostics` risulta popolato su un run reale, non solo nei test sintetici); **ordine di inizializzazione DLL** (`import pyarrow` ancorato in `quantsys/__init__.py`: caricare pyarrow dopo torch **e** scikit-learn provoca un'access violation al primo `read_parquet` — gli script numerati sopravvivevano solo perché importano `pandas` prima di `torch`, invariante di fatto ora reso proprietà del package e testato).

⚠ **Nota sulla natura dei due guard aggiunti il 2026-08-02:** entrambi trasformano un **fallimento silenzioso in uno esplicito** e non toccano il path numerico — a fit riusciti e con pyarrow presente l'output è bit-identico (la bit-parity B7 del regime incrementale resta verde). Non sono ottimizzazioni: sono la rimozione di due modi di sbagliare senza accorgersene, emersi dall'audit di performance (`docs/PERF_AUDIT.it.md` §7.1-7.2).

---

# Riepilogo del flusso

```
Binance REST/WS
      │
      ▼
Candele OHLCV 1h (storico 2019-01-01 → oggi, ~65k barre — pivot 2026-06-09)
      │
      ▼
Log rendimenti + 104 feature (VWAP, VP short/mid, CVD, momentum,
                                microstructure, funding, interactions, tempo, lag)
      │
      ├─── Feature macro (FRED + yFinance, 90 feature → MacroEncoder 16-dim)
      ├─── BTC → realized vol oraria → RegimeMarkovBTC (Markov-Switching causale,
      │                                                    filtered probs, 3 regimi
      │                                                    data-driven R0/R1/R2)
      │
      ▼
Finestre 120×104 normalizzate (RobustScaler globale) → dataset NPZ
      │
      ▼
Architettura selezionata con --arch (o --distill per ensemble):
      │
      ├─ lstm         → LSTM dual-stream (din. + strutt.) + attention   (legacy)
      ├─ itransformer → attention sulle feature (multi-scala ×1/×5/×15 barre)
      ├─ tcnmamba     → TCN (dil. 1-32, RF=127) + Mamba SSM (contesto 120)
      │                  └─ gated fusion → rappresentazione unificata
      ├─ nhits        → Neural Hierarchical Interpolation (pure-MLP, stack 8/4/1)
      │
      ├─ [--distill] Multi-Teacher Knowledge Distillation:
      │              archs da config/default.yaml → scoring → soft labels
      │              shuffle-safe → student con 60% epoch
      │
      ▼
Output: μ + σ + ν  in z-score  (μ = 1° momento se target=ret, log-RV se target=log_rv)
      │
      ├─ target = log_rv  (PRODUZIONE):
      │     inversione completa  log_rv = μ_z·scale + center  →  RV = exp(log_rv)
      │     → QLIKE vs HAR-RV  →  segnale RV-vs-IV  →  straddle Deribit (04b)
      │
      └─ target = ret  (LEGACY, KILLED OOS):
            PipelineState.denormalize_predictions(μ, σ)  →  spazio raw
                  │
                  ▼
            Monte Carlo 2000 scenari × 30 barre (30h a 1h; GJR-GARCH per volatilità)
                  │
                  ▼
            Conviction score (direzione × ampiezza × calibrazione × regime)
                  │
                  ▼
            RiskManager (Kelly size, ATR stop, trailing, circuit breaker 15% MtM)
                  │
                  ▼
            Segnale: BUY / SELL / HOLD  +  size  +  stop loss  +  take profit
```
