🇮🇹 Italiano · [🇬🇧 English](MODEL_IMPROVEMENTS.md)

# QUANTSYS — Miglioramenti modello

Solo ciò che è ancora aperto: implementato e spento di default, oppure mai avviato. Ciò che è in uso è documentato in [THEORY.it.md](../THEORY.it.md) e [START.it.md](../START.it.md); gli esiti dei gate chiusi sono in THEORY.it.md §12; il lavoro residuo della linea volatilità è in [ROADMAP_VOL_BOOK.it.md](ROADMAP_VOL_BOOK.it.md). Questo documento non autorizza alcun esperimento: ognuno richiede la propria pre-registrazione.

---

## A3 — Regime-MoE (mixture of universes)

**Stato: implementato, spento di default, parcheggiato.** Eseguito il 2026-07-19 con esito **nessuna conclusione**: su val il regime r1 aveva 657 osservazioni contro le 800 richieste. L'effetto descrittivo era −2.02%, sotto la soglia del 3%. Per riaprirlo servono tre cose:

1. un campione con abbastanza osservazioni in ogni regime: sulla val attuale il solo conteggio decide l'esito in anticipo;
2. un razionale nuovo: quello originale (un vantaggio short-vol concentrato nel regime Trending) è stato ritirato il 2026-12-22;
3. un `regime_probs.parquet` rigenerato: in training le teste vedevano etichette che cambiavano significato fra una ristima e l'altra ([THEORY.it.md](../THEORY.it.md) §4).

**Come funziona.** Un backbone iTransformer condiviso e tre teste di uscita, una per regime, mescolate da un gate esterno causale: le probabilità filtrate di `RegimeMarkovBTC`, mai apprese.

- **Attivazione.** Chiave `model.head_type`: assente o `"single"` è il percorso storico, bit-identico; `"regime_moe"` accende le teste. Esempio in `config/arch/itransformer_regime_moe.yaml`, mai in `config/default.yaml`.
- **Mescolamento.** Percorso quantile: media di ogni livello pesata dal gate, poi riordino monotono. Percorso t-Student: legge della varianza totale, `σ²_mix = Σ g_k·σ²_k + Σ g_k·(μ_k−μ_mix)²`. ⚠ Il percorso quantile, quello di produzione, non ha un termine per il disaccordo fra le teste: lì un gate QLIKE misura il centro della previsione, non la calibrazione di σ.
- **Causalità.** `quantsys/model/regime_gate.py` allinea con un `merge_asof` all'indietro sul tempo di **disponibilità**: la riga `t` del parquet contiene la barra `[t, t+1h)`, quindi l'indice è spostato di un'ora. Regimi più vecchi di 168 ore danno un gate uniforme, e oltre il 20% di righe vecchie l'esecuzione si ferma.
- **Ingresso obbligatorio.** In valutazione il gate va passato: senza, il modello si ferma con un errore. Il ripiego uniforme esiste solo in training.
- **Esclusioni, tutte con arresto esplicito.** Solo iTransformer; non insieme al MoE appreso (`n_output_experts > 1`), a `use_revin` o a `--distill`; non in `02b_walkforward_validate.py`.
- **Test.** `tests/test_regime_moe.py`, solo CPU. Il giudice `scripts/vol/dev_vols_qlike.py` legge già `head_type` dal `config.json` del modello.

---

## A7 — Risk layer sulle greche

**Stato: scheletro, non collegato a `04b`.** `quantsys/trading/greeks_risk.py` contiene limiti su vega, delta e gamma, un interruttore sulle perdite di vega con isteresi e una simulazione prudente del margine inverse, ancora da validare contro la piattaforma. Test in `tests/test_greeks_risk.py`. Il gate delta-hedged, chiuso FAIL il 2026-08-11, non autorizza né l'uso di questo strato né il dimensionamento sul q90 dell'HAR: servono una decisione e una pre-registrazione separate.

---

## Kernel CUDA per il ramo Mamba

**Stato: non avviato; riguarda solo la velocità.** `quantsys/model/tcn_mamba.py` calcola la scansione selettiva in puro PyTorch (`SimplifiedMambaBlock._parallel_scan_chunk`). Il pacchetto `mamba-ssm` offre un kernel CUDA fuso; il guadagno atteso, 3-5× sul ramo Mamba, è una stima e qui non è stato misurato. Su Windows richiede il CUDA Toolkit corrispondente a `torch.version.cuda` e gli strumenti di compilazione MSVC, e i checkpoint esistenti non sarebbero compatibili. Ha senso solo se TCN+Mamba torna a essere riaddestrato spesso: oggi non è sulla linea volatilità.
