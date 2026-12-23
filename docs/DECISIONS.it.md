🇮🇹 Italiano · [🇬🇧 English](DECISIONS.md)

# Registro delle decisioni

Ogni voce: cosa si è deciso, perché, con quali prove, cosa si è scartato, come tornare indietro. Gli esiti completi stanno in [THEORY.it.md](../THEORY.it.md) §12.3-bis.

## 2026-12-22

**D-01 · Correggere la finestra live e ritirare D1.** Le previsioni live finivano 30 ore prima dell'ultima candela. *Prove:* la finestra live coincide (differenza 0.0) con quella di training di 29 etichette prima. *Scartato:* lasciare D1 pubblicato con una nota, perché la conclusione «regime» era falsa. *Indietro:* `git revert 7cdceb4 ef5d8a4`.

**D-02 · Non ricalcolare i verdetti di v1, v2 hedged, MFIV v2 ed E1.** Restano chiusi, con un'errata: giudicano il sistema com'era in esecuzione. *Perché:* rifarli a esiti noti sarebbe una seconda lettura dello stesso campione. La domanda di fondo ha già una risposta pre-registrata (D1-bis, ENC2). *Scartato:* il ricalcolo retroattivo.

**D-03 · Ricostruire la vol implicita a 30h dall'archivio pubblico Deribit.** *Perché:* porta il campione da 4 a 18 mesi, gratis. *Prove:* contro la serie registrata, copertura 98.9%, bias +0.2%, correlazione 0.983. Lo stimatore è stato scelto solo su questi numeri, senza guardare esiti. *Limite:* IV da trade, non da quote. *Indietro:* cancellare `data/deribit_trades_hist/` e `data/iv_hist/`; nessun percorso di produzione li legge.

**D-04 · Provare cinque strategie insieme, come una sola famiglia.** *Perché:* più strade aumentano la probabilità di trovarne una buona, ma anche quella di un falso positivo; dichiararle insieme con Holm su 5 controlla il secondo effetto. *Esito:* nessuna passa. *Scartato:* il vol targeting guidato dal modello, perché il beneficio atteso è più piccolo di quello rilevabile.

**D-05 · Non usare il modello come segnale contro la vol implicita.** *Prove:* ENC2 test, rapporto 0.975 contro lo 0.95 richiesto. *Conseguenza dichiarata prima dei numeri.* Per le opzioni a 30h il previsore di riferimento è la vol implicita da sola: HAR-C non la migliora (1.002).

**D-06 · Riaddestramento recente (RT1), in sandbox e pre-registrato.** *Perché:* il guadagno sull'implicita è forte su val e debole 9-17 mesi dopo il training. *Scartato:* architetture nuove prima di sapere se conta l'età del modello. *Esito:* FAIL, rapporto 1.007. Il modello in uso resta quello congelato; niente retrain periodico.

**D-07 · Accelerare il training tenendo il dataset sulla GPU** (`QUANTSYS_GPU_DATA=1`, spento di default). *Prove:* 20.3 → 14.5 ms per passo, 27 → circa 13 s per epoca. *Limite:* l'ordine dei batch cambia, quindi i run non sono bit-identici al percorso classico.

**D-08 · Non avviare FT1.** *Perché:* richiede 16 settimane di esecuzione 24/7, e il VPS si spegne a metà gennaio 2027. Il difetto della gamba rifiutata resta aperto e documentato: non si corregge codice che non girerà. *Indietro:* un nuovo host e una nuova istruzione esplicita.

**D-09 · Riservare i dati dal 2026-10-22 in poi.** La pre-registrazione diceva 20/10, ma D1-bis ha ereditato la finestra di D1 e letto bersagli fino al 21/10 18:00 (senza quelli: β 0.784, t 4.63, esito invariato). L'inizio è spostato in avanti, non il contrario. I dati contengono il crollo da 82k a 45k e nessun esito è stato guardato. Servono a confermare un solo candidato finale. *Indietro:* impossibile, una volta letti.

**D-10 · Correggere `01_update_data.py`.** Mancava `target_type`: un aggiornamento completo avrebbe sostituito il dataset di varianza con uno di rendimenti. Un test confronta ora i parametri dei due script.

**D-12 · Far verificare le correzioni da una revisione indipendente e da mutazioni.** Il ricalcolo indipendente conferma ENC2 val e D1-bis e non trova lookahead. Aveva però mostrato che i test non coprivano i punti di chiamata: ora 11 difetti reintrodotti di proposito vengono tutti intercettati.

**D-11 · Piano di spegnimento del VPS.** (1) Deploy della correzione, fatto il 22/12 alle 19:23 UTC: le ultime settimane producono previsioni corrette, come campione separato. (2) Una settimana prima della fine: fermare `04b` subito dopo un settlement, senza posizione aperta. (3) Pull completo e confronto dei conteggi per giorno fra VPS e casa. (4) Cancellare dal VPS credenziali, chiavi e dati. (5) Disdire la chiave API del testnet se non serve più. Dopo lo spegnimento: candele, DVOL e trade di opzioni restano scaricabili a posteriori; **si perdono** la chain con bid/ask e il book L2. Non si spostano i collector sul PC di casa: avrebbero buchi a ogni spegnimento e nessun esperimento aperto li usa.

**D-13 · Chiudere STRAT2 senza varianti.** *Prove:* 0 su 5; la migliore (media delle regole) ha p 0.031 contro lo 0.010 di Holm e t 0.57 dal 2025. *Perché:* un segno favorevole ma non significativo invita a ritoccare finestre e pesi, e quello sarebbe una nuova famiglia scelta sui numeri visti. *Scartato:* usare il campione riservato su X4 o X5, perché spetta solo a un candidato che ha passato il suo gate. *Indietro:* una nuova pre-registrazione con un'ipotesi diversa.

**D-14 · Aggiungere la stima compilata dei regimi, senza passarvi la produzione.** *Prove:* stesso regime nel 99.1% delle ore, storia completa in circa 3 minuti invece di ~3 ore; l'unico blocco che differisce è una soluzione collassata nel file attuale. *Perché spenta di default:* rigenerare il file cambia il significato delle etichette, quindi è una scelta a parte. Nessun compilatore C/C++ o Rust installato: il prototipo in C andava alla stessa velocità di Numba. *Indietro:* `macro.regime_fit_backend: "statsmodels"`, che è il default.

**D-15 · Rigenerare il file dei regimi di produzione con la stima compilata.** Richiesto dall'utente il 22/12/2026. *Prove:* stesso indice e formato, continuazione dal checkpoint identica bit per bit, etichette in ordine di volatilità in 32 blocchi su 32 (prima: tre ordini diversi). *Effetto:* nessuno sulle previsioni di volatilità, che non leggono i regimi. *Indietro:* i tre file precedenti sono in `data/regime_backup_2026-12-22/`.

**D-16 · Ritirare «Trending-driven» e correggere la dimensione del premio storico.** *Prove:* etichette raggruppate su più ristime (38% dei trade col nome sbagliato) e due premi simulati di 8.1 e 4.0 BTC contro una mediana di 0.024. *Scartato:* pubblicare l'ordinamento inverso dei regimi, perché poggia sugli stessi due trade. *Ancora aperto:* un pricer limitato, al posto dell'esclusione a posteriori.

**D-17 · Riaddestrare il modello canonico su macro causali con 20 semi per braccio (CM1).** *Perché:* i pesi pubblicati vengono da un solo sorteggio di 5 semi e da macro in anticipo di un giorno; in FAM3 l'errore da seme era il 4.6%. *Regola:* la banda si riesprime qualunque sia il segno, così non c'è selezione. *Scartato:* un solo riaddestramento a 5 semi, perché non distinguerebbe la correzione dal caso. *Indietro:* cancellare `data/sandbox_cm1`; la produzione non cambia.

**D-18 · Pricer limitato per il backtest short-vol storico, scritto prima di rieseguirlo.** *Perché:* il premio in BTC era la media di `(K−S)/S`, che non ha limite superiore. Il prezzo corretto cambia numerario: `E[(K−S)+]/S₀` per la put, parità put-call per la call, deriva di martingala esatta a ogni passo. Nessun parametro da scegliere. *Corretto insieme:* consegna alle 08:00 invece che alle 09:00, volatilità della prima barra tenuta. *Lettura dichiarata prima:* si pubblicano media e intervallo a blocchi al 90% su **tutti** i trade, qualunque sia il segno, al posto dell'esclusione a posteriori (0.0030). *Interpretazione dichiarata prima:* a VRP zero un guadagno medio positivo misura quanto il simulatore sovrapprezza, non un premio pagato dal mercato; il lato mercato è il rapporto con la vol implicita osservata da 11/2024. *Atteso:* straddle fra 0.002 e 0.0035, nessun premio sopra 0.5. *Scartato:* tagliare i premi oltre una soglia, perché la soglia sarebbe scelta a esiti noti. *Indietro:* `git revert`.

**Esito di D-18.** Straddle 0.0023 (dentro l'atteso), premio massimo 0.18. Inatteso: contro 111 chain reali il simulatore sovrapprezza di 1.24 volte lo straddle e di oltre 2 volte gli strangle, quindi il premio storico degli strangle è ritirato come evidenza.

**D-19 · Tre gate in parallelo mentre CM1 si addestra: HV1, TAB1, DIR2.** *Perché:* HV1 conferma o chiude l'unica lettura positiva rimasta di DIR1 (esito: FAIL). TAB1 chiede se un modello da CPU basta al posto della rete, confronto mai fatto. DIR2 riprova la direzione cambiando solo l'esecuzione, perché con fee maker nulle il pareggio scende sotto i 4 bps lordi misurati. *Scartato:* altre architetture neurali, perché FAM3 e RT1 non hanno trovato margine lì. *Rischio dichiarato:* sono famiglie separate nello stesso giorno, quindi un PASS marginale va confermato sul campione riservato.

**D-20 · Fermare CM1 a metà e rifarlo su macro alle date di pubblicazione.** *Prove:* una revisione indipendente ha trovato, e la verifica sui dati ha confermato, che 34 colonne FRED entravano prima della pubblicazione. *Perché subito:* nessun esito era stato letto, quindi l'emendamento non può essere scelto sui numeri. *Corretto insieme:* TAB1 usava una barra in più della rete; i giudici ora si fermano se mancano semi, invece di consumare la lettura; gli errori di rete del downloader non stampano più l'URL con la chiave. *Aggiunto:* WIN1, perché la stessa revisione ha mostrato che la rete ignora un'ora già nota. *Scartato:* misurare subito l'effetto sui pesi vecchi, perché CM1 lo misura con 20 semi. *Costo:* 15 minuti di GPU buttati. *Indietro:* `git revert`; `data/macro_*.parquet` di produzione non sono stati toccati.

**D-21 · Congelare oggi il candidato e pre-registrarne la conferma (CONF1).** *Perché ora:* i pesi si fissano prima che esista un motivo per sceglierli, e ogni mese di attesa sarebbe un mese di campione perso. *Scelte:* tre ipotesi in ordine fisso, invece di Holm, perché rispondono a domande in sequenza e nessuna perde potenza; una lettura sola a 12 mesi, perché a 6 la rete da sola avrebbe una potenza del 34-66%. *Candidato senza macro:* CM1 non le ha dimostrate utili, e una revisione indipendente ha mostrato che una serie FRED sospesa avrebbe bloccato o falsato la lettura. *Corretto dalla stessa revisione:* una candela mancante non ferma più il giudice, una fonte di funding ferma sì. *Scartato:* leggere subito i due mesi già disponibili, perché sono troppo pochi. *Anche deciso:* WIN1 e DIR2 chiusi senza varianti. *Indietro:* prima della lettura il gate si può ritirare, dichiarandolo.

## 2026-12-23

**D-22 · Provare la ricetta su dieci altre monete (PAN1).** *Perché:* è l'unico campione mai letto disponibile prima di ottobre 2027, e il training su più monete è l'unica leva con molti più dati a costo quasi nullo. *Scelte:* universo fissato dai volumi 2021-2024, prima del periodo di valutazione; una sola serie di perdite medie, perché dieci test su monete correlate conterebbero dieci volte la stessa evidenza. *Scartato:* addestrare la rete su più monete prima di sapere se il training comune aiuta gli alberi, che costano minuti. *Limite:* non è un altro periodo, quindi non anticipa CONF1. *Indietro:* cancellare `data/pan1`; la produzione non cambia.

**Esito di D-22.** Il claim resta dichiarato solo per BTC, perché i pesi congelati non battono l'HAR-C altrove. Il modello comune passa ma non si adotta per BTC: lì non aiuta. Una revisione indipendente prima della lettura ha trovato 26 ore di DOGE che dominavano la perdita del modello comune: tolte con un emendamento, a fit interrotto.

**D-23 · Non correggere `open_straddle` in `04b`.** *Perché:* la correzione seria richiede l'esecutore con journal e un deploy, il servizio chiude a metà gennaio 2027 e il difetto non è mai stato osservato. *Indietro:* se `04b` avrà un nuovo host, è la prima cosa da fare.

**D-24 · Copia di `data/conf1/frozen` su un secondo disco.** *Perché:* era unica e senza di essa CONF1 non si può leggere. *Prove:* gli hash della copia coincidono con quelli committati. Solo in locale.

**D-25 · Rendere verificabile il punto 3 di D-11.** *Perché:* chain e book L2 non si rigenerano e la cancellazione del VPS è definitiva; il confronto dei conteggi a mano non prova che ogni riga sia a casa. *Come, a servizi fermi:* `pull_vps_data.ps1 -Days 400`, poi lo stesso con `-NoMerge`, poi `python scripts/vps/verify_vps_pull.py`: si cancella solo se esce con 0. *Prove:* provato il 23/12 sugli ultimi due giorni, segnala solo il file ancora in scrittura.
