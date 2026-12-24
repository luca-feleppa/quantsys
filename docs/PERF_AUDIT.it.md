🇮🇹 Italiano · [🇬🇧 English](PERF_AUDIT.md)

# Audit di performance

Dove va il tempo di calcolo, quali ottimizzazioni sono state provate e che cosa resta aperto. Misure del 2026-08-02 su un i7-9700K con 15.9 GB di RAM e una RTX 2070 SUPER (torch 2.5.1, Windows 11), salvo dove è indicata un'altra data. Le sonde sono in `scripts/archive/perf_probe/`. Le sezioni 7.1, 7.2 e 10 conservano il numero che avevano nella prima versione, perché altri documenti le citano.

## 1. Dove va il tempo

| Percorso | Costo |
|---|---|
| Preparazione dei dati, 66k barre orarie (`01`, rete esclusa) | 14.6 s, di cui feature 1.7 s, finestre 4.3 s, scrittura dell'npz da 3.3 GB 5.8 s |
| Training, 5 semi (`02`) | circa 27 min: 18 s per epoca, più 36 s di limiti di clip e 4 s di caricamento, una volta per esecuzione |
| Inferenza in blocco, 5 membri su 6.485 campioni | 2.0 s |
| Ciclo a eventi del backtest direzionale (`03`) | meno di 1 s |
| Import di `quantsys.utils` | 2.2 s, perché carica torch |

**Il training è limitato dal lancio dei kernel, non dall'aritmetica.** Il modello è piccolo (676k parametri, 24 passi temporali dopo il patching). Da batch 32 a batch 128 l'aritmetica quadruplica e il tempo per passo cresce del 16%, con la GPU al 5-15% di utilizzo a batch 64. La curva diventa lineare solo da batch 512 in su. Quindi un'ottimizzazione che riduce l'aritmetica non tocca il collo di bottiglia.

## 2. Ottimizzazioni provate

| Leva | Risultato | Decisione |
|---|---|---|
| Dataset residente sulla GPU (`QUANTSYS_GPU_DATA=1`) | 20.3 → 14.5 ms per passo, 27 → circa 13 s per epoca (altro dataset, dicembre 2026) | **disponibile, spenta di default**: l'ordine dei batch cambia, quindi le esecuzioni non sono bit-identiche al percorso classico |
| Batch 128 senza accumulo del gradiente, al posto di 64 con 2 passi | training 1.61× più veloce (28.5 → 17.7 min) | **respinta**: ha spostato il rapporto con l'HAR-C su val di 0.0068, oltre la tolleranza di 0.005 scritta prima |
| `torch.compile`, backend `cudagraphs` | 1.91× per passo di ottimizzatore a batch 64; a batch 128 non aggiunge quasi nulla (da 1.79× a 1.81×) | **non adottata**: un'esecuzione riproduce sé stessa bit per bit, ma con l'accumulo del gradiente i pesi differiscono dal percorso non compilato (ordine delle somme in virgola mobile) |
| `torch.compile`, backend predefinito | richiede Triton, non installabile da PyPI su Windows | non utilizzabile |
| Clamp sul posto e caricamento senza copia (`02`) | −2.59 GB e −2.42 GiB di memoria di picco, bit-identico | **applicata**, con `tests/test_npz_load_aliasing.py` |
| Limiti di clip sulle barre distinte | 31 s → 0.16 s | non adottata, §10 |
| Stima del regime compilata con numba (`macro.regime_fit_backend`) | da circa 3 ore a 3-5 minuti per la ricostruzione completa | **applicata** |
| Polars al posto di pandas nelle feature | al massimo 0.3 s recuperati; tre delle sette colonne portate cambiano valore, una del 7.7% (stimatore distorto dell'asimmetria) | respinta |
| `channels_last` | il modello non ha convoluzioni 2D | non si applica |
| Estensione nativa (Rust, C++) | nessun componente è insieme pesante e isolato; chi clona avrebbe bisogno di un compilatore | respinta |
| Precisione mista dove oggi è spenta | spenta per instabilità numerica documentata | lasciare così |

⚠ Una modifica che altera i pesi addestrati è un esperimento, non una pulizia: si giudica contro una baseline riaddestrata sullo stesso dataset, con una pre-registrazione.

## 7. Difetti trovati durante l'audit

### 7.1 Ordine di import: `pyarrow` prima di torch e scikit-learn

**Corretto il 2026-08-02.** Se torch **e** scikit-learn vengono caricati prima di `pyarrow`, il primo `pd.read_parquet` termina con un'access violation (codice di uscita 139) senza traceback Python; con uno solo dei due no. La causa probabile è un conflitto fra le librerie OpenMP che ciascuno porta con sé. Gli script numerati funzionavano solo perché importavano pandas per primo, per caso. Ora `quantsys/__init__.py` importa `pyarrow` all'inizio. `tests/test_import_order.py` controlla il codice di uscita in un sottoprocesso, perché un'access violation non si intercetta come eccezione.

### 7.2 La stima del regime degradava in silenzio

**Corretto il 2026-08-02.** Nella stima walk-forward del regime un fit fallito lasciava solo un avviso, e in un caso nemmeno quello. Con tutti i fit falliti la funzione restituiva probabilità uniformi, come se fossero una stima. Ora zero fit riusciti fermano l'esecuzione, la ferma anche una quota di fallimenti oltre `max_fit_failure_ratio` (default 0.5), e la diagnostica è in `last_fit_diagnostics`. Test in `tests/test_regime_fit_guard.py`.

## 8. Ancora aperto

- **Finestre generate al volo.** `create_windows` scrive ogni barra 120 volte: 3.3 GB su disco per 66k barre. Un dataset che indicizza la matrice delle barre lo eviterebbe, ma cambierebbe il formato dell'npz, che è il contratto fra `01`, `02` e i giudici.
- **Più semi in parallelo sulla stessa GPU.** Non misurato. Il limite è la RAM più che la memoria video.
- **Non verificati:** `torch.compile` su N-HiTS e TCN+Mamba, e sul ramo t-Student, che usa `spectral_norm`; i tempi di inferenza sulla CPU del VPS.

## 10. Limiti di clip sulle barre distinte: provata e non adottata

I limiti di clip sono i percentili 0.1 e 99.9 di ogni feature, calcolati su 6.2 milioni di righe che sono 52.358 barre distinte ripetute fino a 120 volte. Calcolarli sulle barre distinte richiede 0.16 s invece di 31 s.

- **La ricostruzione ovvia è sbagliata in silenzio.** `create_windows` scarta le finestre con valori mancanti, quindi il tensore di training è fatto di 4 blocchi contigui, non di uno. Gestendo i blocchi la ricostruzione è bit-identica: il tensore espanso non contiene informazione in più, pesa solo di meno 952 barre ai bordi (1.82%).
- **Le due stime sono indistinguibili.** In un bootstrap sulle barre lo z mediano è 0.008, e solo 9 limiti su 208 differiscono di più di una deviazione standard. A valle, lo 0.145% delle celle viene tagliato in modo diverso.
- **Perché non è adottata.** Farebbe risparmiare l'1.9% del tempo di training, dipenderebbe da una struttura a blocchi che cambia a ogni ricostruzione del dataset e modificherebbe il `PipelineState`. Se mai servisse, il posto giusto è `01_download_data.py`, dove la matrice delle barre esiste già.

⚠ **Vale in ogni caso:** i limiti poggiano su circa 52 mila osservazioni, non su 6.2 milioni. La deviazione standard bootstrap del limite superiore è 0.036, con un IQR mediano delle feature di 1.004. Sonda: `scripts/archive/perf_probe/test_clip_bounds_correctness.py`.
