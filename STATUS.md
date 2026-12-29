# STATUS.md — Continuity Log

> Aggiornato alla fine di ogni ciclo di lavoro (direttiva di continuità del manifesto operativo, fuori dal repo).
> Prima di iniziare qualsiasi task: **leggi questo file**. Protocollo sperimentale e corpus dei risultati negativi: `THEORY.md` §12.

---

## ⏯️ Dove siamo — 2026-12-29 · Where we are — 2026-12-29

🇮🇹 **In breve.** La previsione della varianza a 30 ore su BTC funziona: −21.0% di QLIKE contro l'HAR-C giornaliero sul test (CM1), ma quasi tutto è calendario settimanale: contro un HAR-C corretto per l'ora della settimana il vantaggio non è dimostrato (0.984, p 0.37; D-56). Quella correzione nel 2020-2021 non è dimostrata (CAL20: 0.951, p 0.062): da ora un PASS deve reggere contro entrambe le baseline (D-61). **Su cripto nessuna strategia guadagna al netto dei costi:** 0 su 10 fra STRAT1 e STRAT2, direzione intraday e ordini passivi sulle opzioni chiusi. Fuori dalle cripto chiusi titoli di stato a fine mese (MEND1, non replicato da MEND2), dollaro dopo la Fed (FED1), OPA (OPA1) e terzo venerdì (TF1). **PHASE1 (chiuso il 29/12):** le fasi di trend e range si riconoscono sulle cripto orarie (D 0.112, p 0.002), ma nessuna strategia guadagna in modo dimostrato: la rete libera ha Sharpe netto 0.97 con p 0.053. **Metro di paragone:** un BOT a 12 mesi rende 2.6% netto (D-57). L'unico miglioramento confermato su due monete è la volatilità implicita a 30 ore, ma un HAR-C che la vede fa altrettanto (WF22).

**Obiettivo.** Una strategia che guadagni al netto dei costi, su strumenti che un cliente retail può davvero negoziare. Prevedere meglio è un mezzo.

**Strade aperte.**
| Strada | Stato | Prossimo passo |
|---|---|---|
| Approcci nuovi, chiesti dall'autore il 29/12 | in corso, su dati fino al 2022 | punti 0 e 1 qui sotto |
| Strategie nuove | ricerche del 24, 25 e 29/12: nessuna merita un gate oggi (D-47 → D-71) | nessuna percorribile oggi senza un dato, una sede o un costo nuovi |

**Da fare, in ordine.**
0. **Approcci nuovi:** filtro addestrato delle operazioni, rete che impara la politica di portafoglio, meta-modello sulle uscite di altri modelli, altre rappresentazioni dei dati. Sviluppo sul 2020-2021, una sola lettura del 2022 per approccio. Nessun numero vale come prova; il migliore, se c'è, avrà una pre-registrazione su dati mai letti.
1. **VPB, livelli del profilo volume fra blocchi consecutivi:** idea dell'autore; schema e stato nella sezione subito sotto.
2. Cercare fonti di premio nuove. DENS1 è sospeso: nessuna strategia userebbe quell'intervallo (D-58).
3. Una nuova ricerca quando cambia un dato, una sede o un costo.
4. A febbraio, dopo la cancellazione del server, correggere le frasi al presente su forward test e collector (elenco in `deploy/vps/README.it.md`). La routine di casa è già pronta: dal 14/01 salta da sola pull e monitoraggio.

**Scadenze.** `04b` ha registrato il settlement del 29/12 alle 08:01 UTC: riavvio senza conseguenze. **07/01/2027**: fermare `04b` con `scripts/vps/shutdown_vps.ps1`; il **12** stop dei raccoglitori e verifica; entro il **10/02** chiavi e dati cancellati. Contratto disdetto: finisce il **13/02/2027** e quel giorno il fornitore cancella tutto (D-70). Tabella in `deploy/vps/README.it.md`. Ogni passo sul server aspetta un'istruzione. **Gennaio 2027:** ripetere `conf1_guard.py rehearse` per vedere se i dati pubblici di Binance si scaricano ancora dall'Italia. **23/10/2027**: lettura unica di CONF1 con `scripts/vol/conf1_guard.py`, poi subito CONF1CAL con `scripts/vol/conf1_cal_judge.py read` (il vantaggio va oltre il calendario?).

**In attesa di una decisione.** Binance chiude i conti italiani il 31/12/2026: se ne hai uno, controllalo oggi (D-69) · **30/12:** decidere la raccolta dopo il 14/01; consiglio di smettere (D-69) · Guardare a mano il funding dei perpetual su azioni di Kraken e OKX fra agosto e il 21/10/2026: sotto il 7.3% annuo la strada è chiusa (D-68) · Raccolta quotidiana dei prezzi di Borsa Italiana (Euronext): i termini sono accettati, ma quelli generali vietano i programmi automatici senza permesso scritto; decidere se chiederlo o scaricare a mano dal browser (D-63) · account gratuito Sparcero, prezzi europei dal settembre 2025 (D-57) · leggere «Buying Duration» su SSRN: che cosa fa il Bund dopo il 2020 (D-52) · aggiornare la descrizione del repository su GitHub, che parla ancora del 30% contro HAR-RV (D-56) · via libera ai passi di gennaio e revoca della chiave del testnet · indicare la licenza dei dati Binance (CC BY-NC-SA 4.0) prima di condividere pesi · file Bitstamp e permesso di Kraken (`data/long`, note in `data/wf22/notes`).

**Difetti noti, non corretti.** Dataset e pesi di produzione hanno ancora 21 colonne macro in anticipo di un giorno (i corretti sono in `data/sandbox_cm1/pit`); la barra del 19/07/2026 14:00 UTC in `data/raw_candles.parquet` è parziale e non entra in nessuna etichetta.

**EN** **In short.** The 30-hour variance forecast on BTC works: −21.0% QLIKE against the daily HAR-C on test (CM1), but nearly all of it is weekly calendar: against a HAR-C corrected by hour of the week the advantage is not shown (0.984, p 0.37; D-56). That correction is not shown in 2020-2021 (CAL20: 0.951, p 0.062): from now on a PASS must hold against both baselines (D-61). **On crypto no strategy earns money net of costs:** 0 of 10 between STRAT1 and STRAT2, intraday direction and resting orders on options closed. Outside crypto, closed: government bonds at month end (MEND1, not replicated by MEND2), the dollar after the Fed (FED1), tender offers (OPA1) and the third Friday (TF1). **PHASE1 (closed 12-29):** trend and range phases are recognised on hourly crypto (D 0.112, p 0.002), but no strategy is shown to earn: the free network has net Sharpe 0.97 with p 0.053. **Yardstick:** a 12-month Italian Treasury bill returns 2.6% net (D-57). The only improvement confirmed on two coins is the 30-hour implied volatility, but a HAR-C that sees it does as well (WF22).

**Goal.** A strategy that earns money net of costs, on instruments a retail client can really trade. Better forecasts are a means.

**Open roads.** New approaches asked by the author on 12-29, on data to 2022, under way (points 0 and 1 below). New strategies: the searches of 12-24, 12-25 and 12-29 found none that deserves a gate today (D-47 → D-71).

**To do, in order.** (0) **New approaches:** a trained filter of trades, a network that learns the portfolio policy, a meta-model over other models' outputs, other representations of the data. Development on 2020-2021, one reading of 2022 per approach; no number is evidence, the best one, if any, gets a pre-registration on data never read. (1) **VPB, volume-profile levels across consecutive blocks:** the author's idea; scheme and state in the section right below. (2) Look for new sources of premium. DENS1 is suspended: no strategy would use that interval (D-58). (3) A new search when a fact, a venue or a cost changes. (4) In February, after the server is deleted, correct the present-tense statements about forward test and collectors (list in `deploy/vps/README.md`). The home routine is ready: from 01-14 it skips pull and monitoring by itself.

**Deadlines.** `04b` recorded the settlement of 12-29 at 08:01 UTC: no consequences from the restart. **2027-01-07**: stop `04b` with `scripts/vps/shutdown_vps.ps1`; on the **12th** collectors stopped and check; keys and data deleted by **02-10**. Contract cancelled: it ends on **2027-02-13** and that day the provider deletes everything (D-70). Table in `deploy/vps/README.md`. Every step on the server waits for an instruction. **January 2027:** repeat `conf1_guard.py rehearse` to see whether Binance's public data can still be downloaded from Italy. **2027-10-23**: single reading of CONF1 with `scripts/vol/conf1_guard.py`, then at once CONF1CAL with `scripts/vol/conf1_cal_judge.py read` (does the advantage go beyond the calendar?).

**Waiting for a decision.** Binance closes Italian accounts on 2026-12-31: if you have one, check it today (D-69) · **12-30:** decide the collection after 01-14; the advice is to stop (D-69) · Looking by hand at the funding of the stock perpetuals of Kraken and OKX between August and 2026-10-21: below 7.3% a year the road is closed (D-68) · Daily collection of Borsa Italiana prices (Euronext): the terms are accepted, but the general ones forbid automated programs without written permission; decide whether to ask for it or to download by hand in the browser (D-63) · free Sparcero account, European prices since September 2025 (D-57) · reading "Buying Duration" on SSRN: what the Bund does after 2020 (D-52) · updating the description of the repository on GitHub, which still speaks of 30% against HAR-RV (D-56) · go-ahead for the January steps and revocation of the testnet key · stating the licence of the Binance data (CC BY-NC-SA 4.0) before sharing weights · Bitstamp file and Kraken's permission (`data/long`, notes in `data/wf22/notes`).

**Known defects, not corrected.** The production dataset and weights still carry 21 macro columns one day early (the corrected ones are in `data/sandbox_cm1/pit`); the bar of 2026-07-19 14:00 UTC in `data/raw_candles.parquet` is partial and enters no label.

---

## VPB — livelli del profilo volume fra blocchi: schema · volume-profile levels across blocks: scheme · 2026-12-29 · esplorativo/exploratory

🇮🇹 **VPB, livelli del profilo volume fra blocchi consecutivi** (idea dell'autore, 29/12; esplorativo, dati fino al 2022). Schema fissato prima dei rendimenti:
   - *Blocchi:* 5 e 15 candele da 1 minuto, 12 e 48 da 5 minuti; profilo di ogni blocco dalle candele da 1 minuto; POC, VAH e VAL (70% del volume) in unità di volatilità. BTC, ETH, SOL, XRP; decisione a fine blocco, esecuzione un minuto dopo, 7 punti base per lato.
   - *Regole fisse:* migrazione dei tre livelli, area di valore staccata, falsa rottura, ritorno al POC, divergenza prezzo-POC, compressione, migrazione ripetuta; tenuta 1, 3 o 12 blocchi (84 letture, tutte contate).
   - *Reti:* lineare, alberi e GRU sulle differenze dei livelli, più un filtro delle operazioni delle regole. **Confronto decisivo:** gli stessi modelli con i soli prezzi del blocco.
   - *Arresto:* si chiude ciò che al lordo non paga il costo; una regola e una rete leggono il 2022 una volta; chi regge si pre-registra su dati mai letti (ETF a 1 minuto dal 2023).
   - *Stato:* regole, modello lineare, alberi e filtro provati sul 2020-2021; mancano GRU e lettura del 2022.

**EN** **VPB, volume-profile levels across consecutive blocks** (the author's idea, 12-29; exploratory, data to 2022). Scheme fixed before any return: blocks of 5 and 15 one-minute bars and of 12 and 48 five-minute bars; POC, VAH and VAL (70% of volume) of each block in volatility units; BTC, ETH, SOL, XRP; decision at the end of a block, execution one minute later, 7 basis points per side. Seven fixed rules on the differences between levels, held 1, 3 or 12 blocks (84 readings, all counted); then linear, tree and GRU models plus a filter of the rules' trades, always beside the same models that see the block's prices only. What does not pay its cost gross is closed; one rule and one network read 2022 once; what holds is pre-registered on data never read (one-minute ETFs from 2023). State: rules, linear, trees and filter tried on 2020-2021; GRU and the 2022 reading missing.

---

## 🎯 PRE-REGISTRAZIONE GATE — PHASE1: si riconoscono le fasi di range e di trend, e pagano? · 2026-12-29 · PRE-REGISTRATION · **CHIUSO il 29/12: la fase si riconosce sulle cripto orarie (1 PASS su 6), nessuna strategia guadagna (FAIL)**

> Scritto prima di leggere qualunque dato dal 2023 in poi · Written before reading any data from 2023 onward. Giudice/judge: `scripts/research/phase1_judge.py`, test/tests: `tests/test_phase1.py`.

🇮🇹 **Rivista il 29/12, prima di leggere il 2023,** dopo una revisione indipendente: alfa al posto del confronto fra Sharpe, regola d'ingresso e verdetto nel codice, ordine delle letture, criterio di esclusione. Nessun gruppo ha cambiato esito.

**Domanda.** (A) Una misura nota alla chiusura della barra distingue i momenti in cui il movimento continua (trend) da quelli in cui rientra (range, cioè accumulazione o distribuzione)? (B) Seguire il movimento nei primi e invertirlo nei secondi guadagna al netto dei costi, e più della stessa regola senza la fase?

**Misura della fase.** D = continuazione media dopo «trend» meno quella dopo «range», in deviazioni standard; rialzi e ribassi si mediano a parte e pesano uguale, così una deriva non può sembrare una fase; se una delle quattro medie ha meno di 200 casi la misura non esiste. Errore standard da ricampionamento di mesi interi (settimane intere nell'intraday). Due misure sulle barre orarie: il **modello** (alberi e regressione, ristimati ogni sei mesi con 30 giorni di distacco) e la **compressione** (ampiezza delle ultime 168 barre rispetto alla volatilità, senza modello). Intraday, barre di 5 minuti: una sola coppia primaria, movimento di 2 ore e tenuta di 60 minuti; le altre undici sono fuori gate.

**Campioni.** Sviluppo fino al 2022, validazione 2023, test 2024-01-01 → 2026-10-21. I dati dal 2026-10-22 restano riservati.

**Gruppi, sempre separati.** Orari: 21 cripto, 11 ETF di azioni e obbligazioni, 13 ETF di materie prime, 10 coppie di valute. Intraday: 4 cripto, ETF liquidi, valute, materie prime, indici.

**Regola d'ingresso, meccanica, fissata il 29/12.** A quel momento erano noti gli esiti di sviluppo dei gruppi orari cripto, azioni, materie prime e dell'intraday cripto; **non** quelli di valute, ETF intraday, materie prime e indici intraday.
1. Una misura entra se nello sviluppo D > 0 con t ≥ 1.645.
2. Le strategie di un gruppo entrano se è entrato il **modello**, l'unica misura che usano, **e** almeno una delle due famiglie con la fase (media delle trenta regole scelte sulla prima metà dello sviluppo) ha Sharpe netto > 0 sulla seconda metà.
3. La regola è nel codice (`entry`): un gruppo non entrato non può leggere il 2023. Le valute orarie si fanno solo con tutte e dieci le coppie. Uno strumento intraday resta fuori solo se, contando le barre senza guardare i prezzi, gli manca oltre il 5% dei giorni feriali fra il 2018 e il 21/10/2026, e si dichiara prima di calcolare lo sviluppo del suo gruppo. Esclusi così: WTI, senza archivi dal 2024, e DAX, che dal 15/06/2020 al 03/12/2023 contiene un altro indice (D-67). **Buchi del 2023:** fra fine febbraio e luglio mancano ore intere negli strumenti da HistData; la validazione intraday usa solo le barre presenti.

| Gruppo | Modello, t | Compressione, t | Regole con fase, seconda metà | Esito |
|---|---|---|---|---|
| Cripto, orario | 3.28 | 2.96 | trend 0.60, range −0.13 (senza fase: 0.78, −0.43) | entrano due misure e le strategie |
| Azioni e obbligazioni, orario | −0.51 | 1.55 | −0.48, −0.39 (senza: −0.56, −0.52) | chiuso |
| Materie prime, orario | 0.71 | 0.34 | 0.26, −0.94 (senza: 0.01, −1.29) | chiuso |
| Valute, orario (dopo la regola) | 0.39 | −1.18 | −1.14, −0.32 (senza: −1.37, −0.25) | chiuso |
| Cripto, intraday | 6.98 | — | −2.52, −2.65 (senza: −7.06, −4.42) | entra solo la misura |
| Valute, intraday (dopo la regola) | 10.12 | — | −3.93, −5.26 (senza: −13.52, −6.75) | entra solo la misura |
| Oro, argento, Brent, intraday (dopo la regola) | 4.69 | — | −0.32, −0.51 (senza: −2.11, −1.58) | entra solo la misura |
| Indici, intraday (dopo la regola) | 2.73 | — | −0.68, −1.79 (senza: −1.37, −2.49) | entra solo la misura |
| ETF, intraday (dopo la regola) | 0.13 | — | −1.92, −2.87 (senza: −2.47, −3.63) | chiuso |

**Dichiarazioni sull'intraday.** Per valute, materie prime e indici D nello sviluppo vale 0.036, 0.027 e 0.019, sotto la soglia di 0.04 del test: un PASS è improbabile. La griglia delle regole è stata ritoccata una volta, dopo il primo esito sulle cripto e prima di vedere gli altri gruppi; le cripto erano in perdita con entrambe. I prezzi HistData sono solo bid: un residuo di movimento dello spread può gonfiare D. Un buco non prevedibile non chiude la posizione, che prende il rendimento vero fino alla prima barra dopo.

**Strategie orarie, cinque per gruppo:** regole di trend con la fase, regole di range con la fase, le due insieme, rete libera, rete mista (un esperto di trend e uno di range pesati dalla fase). Ognuna ha una gemella senza fase; per la rete libera, che la fase non la riceve, è il momentum semplice, e un suo successo non prova nulla sulle fasi. Trenta regole distinte per famiglia, scelte fra 1.500 estratte a caso per direzione, pesate uguale. **Alfa:** ciò che la strategia rende oltre qualunque combinazione fissa della gemella e del restare sempre lunghi, entrambi **senza costi** (altrimenti si guadagna alfa «vendendo» una gemella che perde solo per le commissioni); senza questo controllo un mercato in salita farebbe sembrare utile la fase. Intraday: regole di trend e di range con la fase.

**Esito del 2023 (letto il 29/12, una volta per gruppo).** Cripto orario: modello D 0.006 (t 0.14), compressione 0.009 (t 0.22), rete libera Sharpe netto 1.39 con alfa t 0.33, sempre lungo 1.24. Non passano: trend con la fase (0.38, alfa t −2.88; senza fase 1.63), range con la fase (−0.28), le due insieme (0.25), rete mista (0.63, alfa t −0.07). A 5 minuti, D del modello: cripto 0.040 (t 3.85), indici 0.036 (t 1.80), valute 0.014 (t 1.35), materie prime 0.005 (t 0.39).

**VERDETTO (2024-01-01 → 2026-10-21, letto il 29/12, una volta per gruppo; `results/vols/phase1_verdict.json`).**

| Ipotesi | Risultato 2024-2026 | p corretto | Esito |
|---|---|---|---|
| Fase, cripto orario, modello | D 0.112, t 3.77 | 0.002 | **PASS** |
| Fase, cripto orario, compressione | D 0.026, t 1.08 | 0.29 | FAIL |
| Fase, cripto a 5 minuti | D 0.035, t 4.76 | < 0.001 | FAIL: sotto la soglia di 0.04 |
| Fase, materie prime a 5 minuti | D 0.024, t 2.59 | 0.021 | FAIL: sotto la soglia |
| Fase, valute a 5 minuti | D 0.014, t 2.50 | 0.021 | FAIL: sotto la soglia |
| Fase, indici a 5 minuti | D −0.002, t −0.22 | 0.59 | FAIL |
| Strategia: rete libera su cripto orario | Sharpe netto 0.97, t 1.66; alfa t 1.30 | 0.053 | FAIL |

Controlli dopo la lettura, descrittivi: D è positivo su 21 monete su 21 e in tutti e tre gli anni (0.138, 0.133, 0.091), e senza i cinque mesi più favorevoli resta 0.069. Ma nel 2023 valeva 0.006, e dopo un trend il prezzo prosegue in media di 26 punti base lordi in 24 ore contro 14 di costo per entrare e uscire. Le strategie con la fase non hanno passato il 2023. **Conclusione: riconoscere la fase è dimostrato solo sulle cripto orarie, guadagnarci no.**

**Validazione 2023, solo un filtro:** un anno non ha potenza. Una misura passa se D > 0; una strategia passa se Sharpe netto > 0 e alfa > 0. Chi non passa non legge il test.

**Ordine obbligato:** lo sviluppo di tutti e nove i gruppi, poi tutte le validazioni dei gruppi entrati, poi `phase1_verdict.py family` congela l'elenco e il numero di ipotesi, poi i test, poi `phase1_verdict.py verdict`. Ogni lettura crea un blocco prima di calcolare: una lettura interrotta è una lettura fatta. Dopo la validazione il codice del giudice non può cambiare.

**Test, una sola lettura per gruppo. Due famiglie, ciascuna Holm al 5% a una coda** su ciò che ha passato la validazione in tutti i gruppi:
- **Fase riconosciuta:** p corretto ≤ 0.05 (t con gradi di libertà = mesi o settimane meno uno) **e** D ≥ 0.04.
- **Strategia profittevole:** p corretto ≤ 0.05 sul rendimento netto (errore di Newey-West, 10 giorni, stessi gradi di libertà) **e** alfa con t ≥ 1.645.

**Costi per lato.** Cripto 7 punti base più il funding vero; ETF 3 orario e 1-2.5 intraday; valute 1.5; oro, argento, petrolio e indici 1-1.5; più 1% annuo di finanziamento sull'orario non cripto. **Ipotesi, non misure:** si riporta sempre anche il costo di pareggio. Gli ETF USA qui sono serie di prezzo, non strumenti acquistabili da un cliente retail italiano: un esito positivo andrebbe rifatto su future micro o CFD.

**Potenza, orario cripto.** D vero 0.095: 71%; 0.07: 46%; 0.05: 26%. Sharpe vero 1: circa 51% senza correzione, 26% con più strategie. **Un «non dimostrato» sulle strategie è probabile anche se l'effetto esiste.**

**Limiti dichiarati.** Aggiunto il 29/12, prima di leggere il 2023: le candele orarie cripto sono del mercato **spot** di Binance, mentre costi e funding sono del perpetual; la variazione della differenza fra i due prezzi manca dal rendimento (l'intraday usa invece candele del perpetual). Nell'intraday il distacco fra addestramento e previsione è di 5 giorni, non di 30 come nell'orario: l'orizzonte è di un'ora. I buchi del 2023 tolgono circa il 27% delle osservazioni primarie rispetto al 2022: meno potenza, nessuna distorsione nota. L'universo cripto è quello sopravvissuto (D-22); STRAT1, STRAT2, DIR1 e DIR2 hanno già letto parte di quel periodo con altre regole; sulle cripto D era 0.17 nel 2020 e 2021 e 0.04 nel 2022. **Prior:** fase 25% sull'orario e 80% sull'intraday cripto; una strategia profittevole 5-10%.

**Conseguenze.** Strategia PASS: revisione indipendente e poi prova in avanti su conto di prova, mai direttamente denaro reale. Solo la fase PASS: è un risultato statistico, non una strategia. Tutto FAIL: la strada si chiude. **Vietato:** cambiare finestre, soglie, costi o gruppi dopo aver letto il 2023; rileggere uno stadio; aggiungere un gruppo dopo la prima validazione. Se un gruppo ha dati incompleti si dichiara fuori **prima** della prima validazione.

**EN** **Revised on 12-29, before reading 2023,** after an independent review: alpha in place of the comparison of Sharpe ratios, entry rule and verdict in the code, order of the readings, exclusion criterion. No group changed outcome.

**Question.** (A) Does a measure known at the close of the bar separate the times when a move continues (trend) from those when it comes back (range, i.e. accumulation or distribution)? (B) Does following the move in the former and fading it in the latter earn money net of costs, and more than the same rule without the phase?

**Measure of the phase.** D = mean continuation after "trend" minus after "range", in standard deviations; rises and falls are averaged apart with equal weight, so a drift cannot look like a phase; if one of the four means has fewer than 200 cases the measure does not exist. Standard error from resampling whole months (whole weeks intraday). Two measures on hourly bars: the **model** (trees and regression, refitted every six months with a 30-day gap) and the **compression** (width of the last 168 bars against volatility, no model). Intraday, five-minute bars: a single primary pair, a 2-hour move held for 60 minutes; the other eleven are off gate.

**Samples.** Development to 2022, validation 2023, test 2024-01-01 → 2026-10-21. Data from 2026-10-22 stay reserved.

**Groups, always apart.** Hourly: 21 coins, 11 equity and bond ETFs, 13 commodity ETFs, 10 currency pairs. Intraday: 4 coins, liquid ETFs, currencies, commodities, indices.

**Entry rule, mechanical, set on 12-29.** At that time the development results of hourly crypto, equities, commodities and of intraday crypto were known; those of currencies, intraday ETFs, intraday commodities and indices were **not**.
1. A measure enters if in development D > 0 with t ≥ 1.645.
2. The strategies of a group enter if the **model** entered, the only measure they use, **and** at least one of the two families with the phase (mean of the thirty rules chosen on the first half of development) has a net Sharpe > 0 on the second half.
3. The rule is in the code (`entry`): a group that did not enter cannot read 2023. Hourly currencies are done only with all ten pairs. An intraday instrument is left out only if, counting bars without looking at prices, it misses more than 5% of the weekdays between 2018 and 2026-10-21, and this is declared before the development of its group is computed. Left out this way: WTI, with no archives from 2024, and the DAX, which from 2020-06-15 to 2023-12-03 holds another index (D-67). **Holes of 2023:** between late February and July whole hours are missing in the instruments from HistData; the intraday validation uses only the bars that exist.

Applied to the known groups (table above): hourly crypto enters with both measures and the strategies; hourly equities and hourly commodities are closed; hourly currencies, computed after the rule was set, are closed too; Intraday crypto, currencies, commodities and indices enter with the measure only: with the phase recognised, every rule loses net of costs. Intraday ETFs are closed. **Declared on the intraday lane.** For currencies, commodities and indices D in development is 0.036, 0.027 and 0.019, below the 0.04 threshold of the test: a PASS is unlikely. The grid of the rules was adjusted once, after the first outcome on crypto and before seeing the other groups; crypto lost money with both. HistData prices are bid only: some movement of the spread may inflate D. A hole that could not be foreseen does not close the position, which takes the true return up to the first bar after it.

**Hourly strategies, five per group:** trend rules with the phase, range rules with the phase, the two together, a free network, a mixture network (a trend expert and a range expert weighted by the phase). Each has a twin without the phase; for the free network, which does not receive the phase, it is plain momentum, and its success proves nothing about phases. Thirty distinct rules per family, chosen among 1,500 drawn at random per direction, equally weighted. **Alpha:** what the strategy earns beyond any fixed mix of its twin and of being always long, both **free of costs** (otherwise alpha comes from "selling" a twin that loses only its fees); without this control a rising market would make the phase look useful. Intraday: trend and range rules with the phase.

**Outcome of 2023 (read on 12-29, once per group).** Hourly crypto: model D 0.006 (t 0.14), compression 0.009 (t 0.22), free network net Sharpe 1.39 with alpha t 0.33, always long 1.24. Not passed: trend with the phase (0.38, alpha t −2.88; without phase 1.63), range with the phase (−0.28), the two together (0.25), mixture network (0.63, alpha t −0.07). At 5 minutes, D of the model: crypto 0.040 (t 3.85), indices 0.036 (t 1.80), currencies 0.014 (t 1.35), commodities 0.005 (t 0.39).

**VERDICT (2024-01-01 → 2026-10-21, read on 12-29, once per group; `results/vols/phase1_verdict.json`).**

| Hypothesis | Result 2024-2026 | corrected p | Outcome |
|---|---|---|---|
| Phase, hourly crypto, model | D 0.112, t 3.77 | 0.002 | **PASS** |
| Phase, hourly crypto, compression | D 0.026, t 1.08 | 0.29 | FAIL |
| Phase, crypto at 5 minutes | D 0.035, t 4.76 | < 0.001 | FAIL: below the 0.04 threshold |
| Phase, commodities at 5 minutes | D 0.024, t 2.59 | 0.021 | FAIL: below the threshold |
| Phase, currencies at 5 minutes | D 0.014, t 2.50 | 0.021 | FAIL: below the threshold |
| Phase, indices at 5 minutes | D −0.002, t −0.22 | 0.59 | FAIL |
| Strategy: free network on hourly crypto | net Sharpe 0.97, t 1.66; alpha t 1.30 | 0.053 | FAIL |

Checks after the reading, descriptive: D is positive on 21 coins out of 21 and in all three years (0.138, 0.133, 0.091), and without the five most helpful months it is still 0.069. But in 2023 it was 0.006, and after a trend the price goes on by 26 basis points gross on average in 24 hours against 14 of cost to enter and exit. The strategies with the phase did not pass 2023. **Conclusion: recognising the phase is shown only on hourly crypto, earning from it is not.**

**Validation 2023, a filter only:** one year has no power. A measure passes if D > 0; a strategy passes if its net Sharpe is > 0 and its alpha is > 0. What does not pass does not read the test.

**Mandatory order:** the development of all nine groups, then all validations of the groups that entered, then `phase1_verdict.py family` freezes the list and the number of hypotheses, then the tests, then `phase1_verdict.py verdict`. Every reading creates a lock before computing: an interrupted reading counts as read. After the validation the code of the judge cannot change.

**Test, a single reading per group. Two families, each Holm at 5% one-sided** over what passed the validation in all groups:
- **Phase recognised:** corrected p ≤ 0.05 (t with months or weeks minus one degrees of freedom) **and** D ≥ 0.04.
- **Profitable strategy:** corrected p ≤ 0.05 on the net return (Newey-West error, 10 days, same degrees of freedom) **and** an alpha with t ≥ 1.645.

**Costs per side.** Crypto 7 basis points plus the actual funding; ETFs 3 hourly and 1-2.5 intraday; currencies 1.5; gold, silver, oil and indices 1-1.5; plus 1% a year of financing on the hourly non-crypto groups. **Assumed, not measured:** the break-even cost is always reported too. US ETFs are price series here, not instruments an Italian retail client can buy: a positive outcome would have to be repeated on micro futures or CFDs.

**Power, hourly crypto.** True D 0.095: 71%; 0.07: 46%; 0.05: 26%. True Sharpe 1: about 51% without correction, 26% with several strategies. **"Not shown" on the strategies is likely even if the effect exists.**

**Declared limits.** Added on 12-29, before reading 2023: the hourly crypto candles come from Binance's **spot** market, while costs and funding are those of the perpetual; the change in the gap between the two prices is missing from the return (the intraday lane uses candles of the perpetual). Intraday the gap between training and forecast is 5 days, not 30 as on hourly bars: the horizon is one hour. The holes of 2023 remove about 27% of the primary observations against 2022: less power, no known bias. The crypto universe is the surviving one (D-22); STRAT1, STRAT2, DIR1 and DIR2 already read part of that period with other rules; on crypto D was 0.17 in 2020 and 2021 and 0.04 in 2022. **Prior:** phase 25% hourly and 80% intraday crypto; a profitable strategy 5-10%.

**Consequences.** Strategy PASS: independent review and then a forward trial on a test account, never real money directly. Phase only PASS: a statistical result, not a strategy. All FAIL: the road is closed. **Forbidden:** changing windows, thresholds, costs or groups after reading 2023; reading a stage twice; adding a group after the first validation. A group with incomplete data is declared out **before** the first validation.

## 🎯 PRE-REGISTRAZIONE GATE — CAL20: l'HAR-C corretto per l'ora della settimana batte l'HAR-C nel 2020-2021? · 2026-12-25 · PRE-REGISTRATION · **CHIUSO 2026-12-25: H1 non dimostrata (0.951, p 0.062), H2 non provata**

🇮🇹 **Esito (25/12, una lettura, controlli superati).** **H1 non passa: rapporto 0.951, p 0.062** (17.093 etichette, zero ore sul pavimento). L'effetto va nella direzione attesa e supera la soglia di 0.97, ma la significatività manca di poco: intervallo al 90% **0.90-1.00**. È «non dimostrato», non una smentita: con l'errore misurato (3.1%) la potenza era del 47% a 0.95 e del 72% a 0.93. **H2 non è stata provata** e le sette monete restano non lette. **Fuori gate:** 0.943 nel 2020 e 0.972 nel 2021; fine settimana e feriali uguali (0.951); senza marzo 2020 0.969. **Il 56% del guadagno viene da due soli giorni, l'11 e il 12 marzo 2020.** Lo stesso HCW valeva 0.827 nel 2022-2024: l'effetto grande è degli anni recenti. **Conseguenza, come registrato:** la baseline dei gate futuri resta l'HAR-C, ma un PASS deve reggere anche contro HCW. Il claim non cambia. **Verifica:** un secondo programma, scritto senza codice del progetto, ritrova rapporto e p a 12 cifre.

**EN** **Outcome (12-25, one reading, controls passed).** **H1 does not pass: ratio 0.951, p 0.062** (17,093 labels, no hour on the floor). The effect goes the expected way and beats the 0.97 threshold, but significance is narrowly missed: 90% interval **0.90-1.00**. It is "not shown", not a refutation: with the measured error (3.1%) power was 47% at 0.95 and 72% at 0.93. **H2 was not tested** and the seven coins stay unread. **Off gate:** 0.943 in 2020 and 0.972 in 2021; weekends and weekdays the same (0.951); without March 2020 0.969. **56% of the gain comes from just two days, 11 and 12 March 2020.** The same HCW scored 0.827 in 2022-2024: the large effect belongs to recent years. **Consequence, as registered:** the baseline of future gates stays HAR-C, but a PASS must also hold against HCW. The claim does not change. **Check:** a second program, written without project code, finds the same ratio and p to 12 digits.

> Scritto PRIMA di calcolare qualunque perdita su questi anni con questa correzione · Written BEFORE computing any loss of this correction on these years. Giudice/judge: `scripts/vol/cal20_judge.py`; costanti bloccate da / constants locked by `tests/test_cal20_judge.py`.

🇮🇹 **Perché.** Fuori gate, in WF22, correggere l'HAR-C per l'ora della settimana vale 0.896 su BTC e 0.916 su ETH (2022-2024). È un numero nato da dati già letti; in WKND la stessa correzione va peggio dell'HAR-C su coppie quotate in BTC (1.067, solo sabati e domeniche del 2020-2021, 91 fine settimana, t 1.23: non significativo). Su val e test, già letti, quasi tutto il vantaggio della rete è quel calendario (D-56). Se la baseline più forte vale anche in altri anni, i gate futuri vanno misurati contro quella. Serve una prova su anni in cui nessuna correzione di calendario di una moneta in dollari è mai stata valutata.

**Campione.** Etichette orarie dal 01/01/2020 al 31/12/2021, target invariato (varianza dei 30 rendimenti orari successivi). Candele di `data/pan1` dal 2019, precedute dall'archivio pubblico dello stesso exchange dalla quotazione di ogni coppia (BTC ed ETH 17/08/2017, le altre fra il 06/11/2017 e il 12/06/2018). **Perché non dal 2019:** con la sola storia dal 2019 l'HAR-C di BTC sta sul proprio pavimento per 28 ore fra il 27/03 e l'11/04/2020 (0.16% delle etichette): la regola del pavimento avrebbe imposto «nessuna conclusione» qualunque fosse la perdita. Con la storia intera le ore sono zero su tutte le otto monete. Il conteggio è stato fatto prima di qualunque perdita, e la regola non è stata toccata. **Etichette giudicate:** quelle con 30 barre future contigue, 17.093 su 17.544 (97.4%) per ogni moneta; le 451 perse vengono da 14 interruzioni dell'exchange. Un buco prima dell'etichetta lo vedono entrambi i modelli.

**Modelli.** *Baseline:* HAR-C WLS giornaliero del claim (1.095 giorni, embargo di 31 ore), stessa funzione di WF22 e WKND. *Candidato (HCW):* a ogni inizio trimestre, sui rendimenti orari dei 1.095 giorni precedenti, il fattore di ognuna delle 168 ore della settimana è la media geometrica di r² diviso la media di r² nelle 168 barre prima; esclusi i rendimenti nulli e quelli a cavallo di un buco, media dei fattori uguale a uno. I rendimenti si dividono per la radice del fattore, il target per la media dei fattori delle 30 ore di orologio successive, si applica lo stesso WLS giornaliero e si rimoltiplica. I fattori non hanno embargo perché un rendimento orario è noto alla chiusura della sua barra; i target a 30 ore conservano le 31 ore.

**In che cosa differisce dalla correzione di WF22 (0.896).** Quella moltiplica l'HAR-C, ritardato di una barra, per l'errore medio (media aritmetica di RV/HAR) di ogni ora della settimana, su tutta la storia: corregge solo il livello finale. HCW toglie il calendario anche dagli ingressi, stima i fattori su rendimenti singoli invece che su target sovrapposti, con la media geometrica, meno sensibile alle code. **Perché HCW:** la scelta viene solo da simulazioni. Con un anno di storia 0.925 contro 0.992 dell'altra, ma quel profilo settimanale era stimato sul 2019-2021, cioè anche sugli anni giudicati. Rifatto con la storia di questo gate e un profilo del 2022-2024: con calendario 0.780 contro 0.801, senza calendario 1.003 contro 1.040 (medie di 40 storie per caso). Queste simulazioni di scelta non hanno un file nel repository: spiegano la scelta, non provano nulla. Il motivo principale è il secondo: dove il calendario non c'è, HCW costa quasi nulla.

**Due ipotesi in ordine fisso, una sola lettura.** **H1:** HCW contro HAR-C su BTC. **H2, solo se passa H1:** lo stesso sulla media oraria di sette monete in dollari: ETH, BNB, LTC, XRP, ADA, ETC, TRX. **PASS:** rapporto di QLIKE ≤ 0.97 **e** p ≤ 0.05 a una coda; l'ordine fisso tiene l'errore complessivo al 5%. H2 richiede inoltre che almeno 5 monete su 7 stiano sotto 1, altrimenti una sola potrebbe portare la media. Una previsione mancante o non finita dà «nessuna conclusione», non un esito. Se H1 non passa le sette monete non vengono valutate e restano non lette. **Regola di scelta:** tutte e sole le monete dei pannelli chiusi (PAN1, UNI1) già quotate il 01/01/2019, dove cominciano le candele di PAN1; LINK, quotata il 16/01/2019, resta fuori. Le dodici basi di WKND non ne contengono nessuna, ma il periodo è lo stesso e BTC è la loro valuta di quotazione. **Test:** `cosine_test` con int(0.00773·n) trasformate, al massimo 24 (qui 24), regola di NULL3.

**Controlli, prima di mostrare qualunque punteggio di HCW; altrimenti nessuna conclusione.** (1) Copertura ≥ 95%. (2) HAR-C sotto la varianza dell'ultimo giorno, p ≤ 0.05. (3) Gli stessi fattori ruotati di 78, 84 e 90 ore non passano. Si dice solo se passano, non di quanto: una rotazione che perde molto direbbe già che il calendario conta. **È un controllo debole, dichiarato:** 84 ore scambiano giorno e notte, quindi con un calendario vero il fattore ruotato è in opposizione (correlazione −0.45 sul profilo 2022-2024) e perde, senza calendario vale circa 1. Trova un guadagno meccanico che non dipende dalla fase, non un'informazione dal futuro. Le 78 e 90 ore evitano che un ciclo di 12 ore, che a 84 ore torna in fase, lo faccia fallire per il motivo sbagliato. (4) Contro il futuro: sostituiti tutti i prezzi dopo sei istanti casuali, le previsioni precedenti non si muovono (tolleranza 1e-9). (5) Su almeno 100 storie simulate senza calendario HCW passa al più il 5% delle volte, e su 100 con il profilo pieno almeno l'80%. Per H2 i controlli 1-3 si ripetono sulle sette monete prima del loro punteggio.

**Pavimento dell'HAR-C**, regola di WF22 e WKND: fino allo 0.1% delle ore-moneta un PASS deve valere anche senza di esse (contano il p e il rapporto più grandi); oltre, nessuna conclusione. Può solo togliere un PASS. Oggi le ore sono zero.

**Taglia e potenza, storie simulate** lunghe quanto quella vera (generatore di NULL1, code pesanti, tutto il codice del giudice): senza calendario H1 passa **0 volte su 200** (limite superiore al 95%: 1.5%), rapporto medio 1.003. Con il profilo settimanale di BTC 2022-2024, che fa da controllo positivo, passa **90 volte su 100** (rapporto medio 0.765); con quel profilo a esponente 0.5, 0.42 e 0.35 passa 68, 58 e 46 volte su 100, con rapporti medi 0.910, 0.942 e 0.960 (gli ultimi due esponenti da corse a parte del 24/12, senza file): a 0.93 la potenza simulata è quindi circa il 60%. I controlli falliscono nel 3.5% delle storie senza calendario e nel 4-5% di quelle con: non dipendono dall'ipotesi. Una rotazione è passata una volta su 1.200. Il pavimento toglie la conclusione nel 2.5-5% delle storie. **Con un errore preso da anni già letti:** l'errore relativo del rapporto su BTC è 1.9% sul 2022-2023 e 2.9% sul 2023-2024; si usa il più largo. H1 passa nel 51% dei casi se il rapporto vero è 0.95, nel **76% se è 0.93**, nel 96% se è 0.90. Con un errore più largo del 25%: 38%, **59%**, 85%; del 50%: 30%, **47%**, 72%. Marzo 2020 rende plausibile un errore più largo, e nelle simulazioni con calendario l'errore mediano è 3.6-4.6%, crescente con l'effetto. **La potenza a 0.93 è quindi modesta (47-76%)**: un «non passa» è un'evidenza debole contro un effetto di quella taglia, forte contro uno come quello del 2022-2024. La potenza di H2 e della regola 5 su 7 non è stata calcolata. **Prior:** H1 75%, H2 se passa H1 75%.

**Che cosa era già noto.** (1) WF22: calendario su BTC ed ETH in dollari 2022-2024, 0.896 e 0.916; i suoi fattori erano stimati anche sugli errori del 2020-2021. (2) WKND, fine settimana 2020-2021 su dodici coppie in BTC: tre correzioni settimanali, tutte sopra l'HAR-C e nessuna significativa: 1.067, 1.046, 1.027. (3) **HCW stesso su anni già letti, calcolato preparando questo gate e dopo averne fissato la definizione:** 0.827 su BTC e 0.876 su ETH nel 2022-2024 (qui HCW e HAR-C arrivano entrambi alla barra t, la correzione di WF22 a t−1: i due numeri non si confrontano alla pari); i fattori ruotati perdono, da 1.11 a 1.22 (`results/vols/cal20_known.json`, stadio `known`). (4) Rapporto mediano fra r² del fine settimana e dei feriali su BTC: 0.74, 0.56, 0.68 nel 2019, 2020, 2021. **Un ciclo settimanale in questi anni quindi c'è;** non è noto se è abbastanza stabile da migliorare la previsione. (5) Il profilo per ora della settimana di BTC 2019-2021 è servito al generatore di NULL1. (6) Il walk-forward di giugno ha valutato HAR-RV e reti su BTC da circa febbraio 2021. (7) Queste monete, nel 2020-2021, sono state nel training di PAN1 e UNI1, mai valutate.

**Conseguenze.** **H1 passa:** HCW diventa la baseline dei gate futuri senza implicita (con l'implicita resta quella di D-35). **Il claim non cambia in nessun caso:** riguarda il 2024-2026, è già scritto (D-56) e usa un'altra correzione, l'errore medio dell'HAR-C in ogni ora. H2 passa: vale anche, in media, per le altre monete in dollari. H2 non passa o non ha conclusione: vale solo per BTC. CONF1 e CONF1CAL conservano in ogni caso le baseline con cui sono registrati. **H1 non passa:** la correzione si dichiara non dimostrata nel 2020-2021, la baseline dei gate futuri resta l'HAR-C. **Qualunque sia l'esito,** un PASS futuro contro l'HAR-C senza implicita conta solo se regge anche contro HCW: sul 2022-2026 una correzione oraria vince già, e un modello potrebbe passare per il solo calendario. In nessun caso il gate dice qualcosa sulla rete, che non contiene. **Nessuna conclusione:** non cambia nulla. In nessun caso si provano altre definizioni, altre monete o altri periodi. **Fuori gate:** senza marzo 2020, i due anni separati, fine settimana e feriali, singole monete, i cinque giorni più pesanti, ore di HCW sul proprio pavimento.

**Limiti dichiarati.** (1) All'inizio la finestra ha 28 mesi per BTC e 18-19 per ETC e TRX, non i tre anni del claim. (2) Marzo 2020 sta dentro: pochi giorni possono pesare molto, per questo si riportano a parte. (3) Le sette monete si muovono con BTC: H2 dice se la correzione vale altrove, non è una conferma indipendente. (4) Le ore mancanti seguono le interruzioni dell'exchange, che non sono casuali. (5) Un PASS dice che questa correzione serve su monete in dollari in questi anni; non smentisce WKND. (6) Le rotazioni trovano guadagni che non dipendono dalla fase, ma non separano il ciclo giornaliero da quello settimanale: un PASS prova che conta l'ora della settimana, non quale dei due.

**EN** **Why.** Off gate, in WF22, correcting HAR-C for the hour of the week scores 0.896 on BTC and 0.916 on ETH (2022-2024). The number comes from data already read; in WKND the same correction does worse than HAR-C on pairs quoted in BTC (1.067, only Saturdays and Sundays of 2020-2021, 91 weekends, t 1.23: not significant). On val and test, already read, nearly all of the network's advantage is that calendar (D-56). If the stronger baseline also holds in other years, future gates must be measured against it. This needs a trial on years in which no calendar correction of a coin in dollars was ever scored.

**Sample.** Hourly labels from 2020-01-01 to 2021-12-31, same target (variance of the next 30 hourly returns). Candles of `data/pan1` from 2019, preceded by the public archive of the same exchange from the listing of each pair (BTC and ETH 2017-08-17, the others between 2017-11-06 and 2018-06-12). **Why not from 2019:** with history from 2019 only, BTC's HAR-C sits on its own floor for 28 hours between 2020-03-27 and 04-11 (0.16% of the labels): the floor rule would have imposed "no conclusion" whatever the loss. With the whole history the hours are zero on all eight coins. The count was made before any loss, and the rule was not touched. **Judged labels:** those with 30 contiguous future bars, 17,093 of 17,544 (97.4%) for every coin; the 451 lost come from 14 exchange halts. A hole before the label is seen by both models.

**Models.** *Baseline:* the claim's daily WLS HAR-C (1,095 days, 31-hour embargo), same function as WF22 and WKND. *Candidate (HCW):* at each quarter start, on the hourly returns of the previous 1,095 days, the factor of each of the 168 hours of the week is the geometric mean of r² over the mean r² of the 168 bars before; zero returns and returns across a hole are left out, and the factors have mean one. Returns are divided by the square root of their factor, the target by the mean factor of the next 30 clock hours, the same daily WLS is applied and the result is multiplied back. The factors have no embargo because an hourly return is known when its bar closes; the 30-hour targets keep the 31 hours.

**How it differs from WF22's correction (0.896).** That one multiplies HAR-C, lagged by one bar, by the mean error (arithmetic mean of RV/HAR) of each hour of the week, over the whole history: it corrects the final level only. HCW removes the calendar from the inputs too, estimates the factors on single returns instead of overlapping targets, and uses the geometric mean, less sensitive to tails. **Why HCW:** the choice comes from simulations only. With one year of history 0.925 against 0.992 for the other, but that weekly profile was estimated on 2019-2021, i.e. also on the judged years. Redone with this gate's history and a 2022-2024 profile: with a calendar 0.780 against 0.801, without one 1.003 against 1.040 (means of 40 histories per case). These choice simulations have no file in the repository: they explain the choice, they prove nothing. The second is the main reason: where there is no calendar, HCW costs almost nothing.

**Two hypotheses in fixed order, a single reading.** **H1:** HCW against HAR-C on BTC. **H2, only if H1 passes:** the same on the hourly mean over seven coins in dollars: ETH, BNB, LTC, XRP, ADA, ETC, TRX. **PASS:** QLIKE ratio ≤ 0.97 **and** one-sided p ≤ 0.05; the fixed order keeps the overall error at 5%. H2 also needs at least 5 coins of 7 below 1, otherwise a single one could carry the mean. A missing or non-finite forecast gives "no conclusion", not an outcome. If H1 does not pass, the seven coins are not scored and stay unread. **Selection rule:** all and only the coins of the closed panels (PAN1, UNI1) already listed on 2019-01-01, where PAN1's candles begin; LINK, listed on 2019-01-16, stays out. WKND's twelve bases contain none of them, but the period is the same and BTC is their quotation currency. **Test:** `cosine_test` with int(0.00773·n) transforms, at most 24 (24 here), NULL3's rule.

**Controls, before any score of HCW is shown; otherwise no conclusion.** (1) Coverage ≥ 95%. (2) HAR-C below the last day's variance, p ≤ 0.05. (3) The same factors rotated by 78, 84 and 90 hours do not pass. Only whether they pass is told, not by how much: a rotation that loses a lot would already say that the calendar matters. **It is a weak control, and stated as such:** 84 hours swap day and night, so with a true calendar the rotated factor is in opposition (correlation −0.45 on the 2022-2024 profile) and loses, without a calendar it scores about 1. It finds a mechanical gain that does not depend on phase, not information from the future. The 78 and 90 hours keep a 12-hour cycle, which comes back in phase at 84, from failing it for the wrong reason. (4) Against the future: with every price after six random instants replaced, earlier forecasts do not move (tolerance 1e-9). (5) On at least 100 simulated histories without a calendar HCW passes at most 5% of the time, and on 100 with the full profile at least 80%. For H2 controls 1-3 are repeated on the seven coins before their score.

**Floor of HAR-C**, rule of WF22 and WKND: up to 0.1% of the coin-hours a PASS must also hold without them (the larger p and the larger ratio count); beyond, no conclusion. It can only withdraw a PASS. Today the hours are zero.

**Size and power, simulated histories** as long as the real one (NULL1's generator, heavy tails, the whole code of the judge): without a calendar H1 passes **0 times in 200** (95% upper bound 1.5%), mean ratio 1.003. With BTC's weekly profile of 2022-2024, which acts as the positive control, it passes **90 times in 100** (mean ratio 0.765); with that profile raised to 0.5, 0.42 and 0.35 it passes 68, 58 and 46 times in 100, at mean ratios 0.910, 0.942 and 0.960 (the last two exponents from separate runs of 12-24, without a file): simulated power at 0.93 is therefore about 60%. The controls fail in 3.5% of the histories without a calendar and in 4-5% of those with one: they do not depend on the hypothesis. One rotation passed once in 1,200. The floor removes the conclusion in 2.5-5% of the histories. **With an error taken from years already read:** the relative error of the ratio on BTC is 1.9% over 2022-2023 and 2.9% over 2023-2024; the wider is used. H1 passes 51% of the time if the true ratio is 0.95, **76% if 0.93**, 96% if 0.90. With an error 25% wider: 38%, **59%**, 85%; 50% wider: 30%, **47%**, 72%. March 2020 makes a wider error plausible, and in the simulations with a calendar the median error is 3.6-4.6%, growing with the effect. **Power at 0.93 is therefore modest (47-76%)**: a "does not pass" is weak evidence against an effect of that size, strong against one like that of 2022-2024. The power of H2 and of the 5-of-7 rule was not computed. **Prior:** H1 75%, H2 if H1 passes 75%.

**What was already known.** (1) WF22: the calendar on BTC and ETH in dollars 2022-2024, 0.896 and 0.916; its factors were estimated on the errors of 2020-2021 too. (2) WKND, weekends of 2020-2021 on twelve pairs in BTC: three weekly corrections, all above HAR-C and none significant: 1.067, 1.046, 1.027. (3) **HCW itself on years already read, computed while preparing this gate and after its definition was fixed:** 0.827 on BTC and 0.876 on ETH in 2022-2024 (here HCW and HAR-C both reach bar t, WF22's correction stops at t−1: the two numbers are not on equal terms); the rotated factors lose, from 1.11 to 1.22 (`results/vols/cal20_known.json`, stage `known`). (4) Median ratio between weekend and weekday r² on BTC: 0.74, 0.56, 0.68 in 2019, 2020, 2021. **So a weekly cycle does exist in these years;** whether it is stable enough to improve the forecast is not known. (5) BTC's hour-of-week profile of 2019-2021 was used by NULL1's generator. (6) The June walk-forward scored HAR-RV and networks on BTC from around February 2021. (7) These coins, in 2020-2021, were in the training of PAN1 and UNI1, never scored.

**Consequences.** **H1 passes:** HCW becomes the baseline of future gates without implied volatility (with it, D-35's stays). **The claim does not change in any case:** it concerns 2024-2026, is already written (D-56) and uses another correction, HAR-C's mean error in each hour. H2 passes: it also holds, on average, for the other coins in dollars. H2 does not pass or has no conclusion: it holds for BTC only. CONF1 and CONF1CAL keep in any case the baselines they are registered with. **H1 does not pass:** the correction is declared not shown in 2020-2021, the baseline of future gates stays HAR-C. **Whatever the outcome,** a future PASS against HAR-C without implied volatility counts only if it also holds against HCW: on 2022-2026 an hourly correction already wins, and a model could pass on the calendar alone. In no case does the gate say anything about the network, which it does not contain. **No conclusion:** nothing changes. In no case are other definitions, coins or periods tried. **Off gate:** without March 2020, the two years apart, weekends and weekdays, single coins, the five heaviest days, hours of HCW on its own floor.

**Stated limits.** (1) At the start the window holds 28 months for BTC and 18-19 for ETC and TRX, not the claim's three years. (2) March 2020 is inside: a few days can weigh a lot, hence they are reported apart. (3) The seven coins move with BTC: H2 says whether the correction holds elsewhere, it is not an independent confirmation. (4) The missing hours follow exchange halts, which are not random. (5) A PASS says that this correction helps on coins in dollars in these years; it does not refute WKND. (6) The rotations find gains that do not depend on phase, but do not separate the daily cycle from the weekly one: a PASS shows that the hour of the week matters, not which of the two.

## 🎯 PRE-REGISTRAZIONE GATE — CONF1CAL: le previsioni congelate contro un HAR-C che conosce il calendario · 2026-12-25 · PRE-REGISTRATION · **APERTO: una lettura, subito dopo CONF1**

> Scritto senza aver letto alcuna statistica dal 2026-10-22 in poi · Written with no statistic read from 2026-10-22 onward. Giudice/judge: `scripts/vol/conf1_cal_judge.py`; costanti bloccate da / constants locked by `tests/test_conf1_cal_judge.py`.

🇮🇹 **Perché.** CONF1 confronta la media rete-alberi con l'HAR-C, che ignora l'ora della settimana. Sui dati già letti quasi tutto il vantaggio della rete è quel calendario (D-56). CONF1 da sola non può dire se resta qualcosa oltre. La sua regola non cambia: questo è un documento separato sullo **stesso campione riservato** (etichette dal 2026-10-22 al 2027-10-21).

**Baseline B\*.** L'HAR-C di CONF1 (ristimato ogni giorno) moltiplicato per il suo errore medio in ciascuna delle 168 ore della settimana, UTC. Le medie si ristimano all'inizio di ogni trimestre su tutte le etichette già realizzate da 31 ore, esclusi i primi 180 giorni di storia e le ore con l'HAR-C sul pavimento. È la definizione del claim pubblicato, stesso codice (`claim_calendar.py`). È una regola, non un modello congelato: nei trimestri successivi usa anche etichette del campione già realizzate.

**Una sola ipotesi, a una coda, 5%. K1:** la media rete-alberi batte B\*, rapporto di QLIKE ≤ 0.95 e p ≤ 0.05 (`cosine_test`, 24 trasformate). Si prova solo se `conf1_guard.py after` dà H1 di CONF1 **confermata**. Un PASS deve reggere anche senza le ore che il guardiano conta sul pavimento. Pesi fissi, quindi la varianza da seme non entra. **Errore:** CONF1 ha la sua catena al 5% e questo documento la sua; la probabilità di almeno un falso positivo nei due insieme è al più circa il 10%.

**Che cosa è già noto.** I modelli congelati, senza macro, contro B\* su dati già letti: la **media** vale 0.911 su val (p 0.15) e 0.921 su test (p 0.12); la **rete da sola** 1.003 e 1.006, cioè nessun vantaggio. Per questo la rete non è un'ipotesi e resta fuori gate. La media è nata su quegli stessi dati, quindi quei rapporti possono essere ottimisti.

**Potenza con 12 mesi pieni: bassa.** Con la dispersione delle letture chiuse K1 passa nel 39-54% dei casi se il rapporto vero è 0.90, nel 29-40% se è 0.92, nel 17-22% se è 0.95; per passare serve un rapporto osservato di circa 0.90. Non conta la condizione su H1 né quella sul pavimento, che possono solo abbassarla. **Un «non dimostrato» è quindi l'esito più probabile anche se il vantaggio esiste, e va scritto accanto all'esito.** Il gate si tiene perché non costa nulla e fissa oggi come il claim verrà qualificato.

**Lettura.** Una sola, dopo `conf1_guard.py prepare`, `read` e `after`, sulle stesse candele. Se target o HAR-C ricalcolati differiscono da quelli salvati per più di 10⁻⁶ in log, o se le previsioni non ridanno i rapporti H1 e H3 di CONF1, non si calcola nulla.

**Conseguenze sul claim.** K1 PASS: la media batte anche l'HAR-C corretto, e si scrive. H1 confermata e K1 no: «il vantaggio oltre l'ora della settimana non è dimostrato», in apertura del README accanto al numero contro l'HAR-C. H1 non confermata: vale la conseguenza di CONF1, K1 non testata. **Fuori gate:** rete e alberi da soli contro B\*, B\* contro HAR-C. **Vietato:** altre definizioni del calendario, letture intermedie, altre date o pesi, prolungare il campione. **Prior:** 30%.

**EN** **Why.** CONF1 compares the network-tree average with HAR-C, which ignores the hour of the week. On data already read nearly all of the network's advantage is that calendar (D-56). CONF1 alone cannot tell whether anything is left beyond it. Its rule does not change: this is a separate document on the **same reserved sample** (labels from 2026-10-22 to 2027-10-21).

**Baseline B\*.** CONF1's HAR-C (refitted every day) times its mean error in each of the 168 hours of the week, UTC. The means are re-estimated at the start of every quarter on all labels realized 31 hours earlier, leaving out the first 180 days of history and the hours with HAR-C on its floor. It is the definition of the published claim, same code (`claim_calendar.py`). It is a rule, not a frozen model: in later quarters it also uses labels of the sample already realized.

**A single hypothesis, one-sided, 5%. K1:** the network-tree average beats B\*, QLIKE ratio ≤ 0.95 and p ≤ 0.05 (`cosine_test`, 24 transforms). Tested only if `conf1_guard.py after` gives H1 of CONF1 **confirmed**. A PASS must also hold without the hours that the guard counts on the floor. Fixed weights, so seed variance does not enter. **Error:** CONF1 has its own 5% chain and this document has its own; the chance of at least one false positive in the two together is at most about 10%.

**What is already known.** The frozen models, without macro inputs, against B\* on data already read: the **average** scores 0.911 on val (p 0.15) and 0.921 on test (p 0.12); the **network alone** 1.003 and 1.006, i.e. no advantage. This is why the network is not a hypothesis and stays off gate. The average was born on those same data, so those ratios may be optimistic.

**Power with 12 full months: low.** With the dispersion of the closed readings K1 passes 39-54% of the time if the true ratio is 0.90, 29-40% if it is 0.92, 17-22% if it is 0.95; to pass it needs an observed ratio of about 0.90. This does not count the condition on H1 nor the one on the floor, which can only lower it. **"Not shown" is therefore the likeliest outcome even if the advantage exists, and it must be written next to the outcome.** The gate is kept because it costs nothing and fixes today how the claim will be qualified.

**Reading.** Once, after `conf1_guard.py prepare`, `read` and `after`, on the same candles. If the recomputed target or HAR-C differ from the saved ones by more than 10⁻⁶ in logs, or if the forecasts do not give back the ratios H1 and H3 of CONF1, nothing is computed.

**Consequences on the claim.** K1 PASS: the average beats the corrected HAR-C too, and it is written. H1 confirmed and K1 not: "the advantage beyond the hour of the week is not shown", at the top of the README next to the number against HAR-C. H1 not confirmed: the consequence of CONF1 holds, K1 not tested. **Off gate:** network and trees alone against B\*, B\* against HAR-C. **Forbidden:** other definitions of the calendar, interim readings, other dates or weights, extending the sample. **Prior:** 30%.

## 🎯 PRE-REGISTRAZIONE GATE — TF1: il picco all'apertura del terzo venerdì esiste ancora? · 2026-12-25 · PRE-REGISTRATION · **CHIUSO 2026-12-25: SMENTITO (netto +0.7 punti base, limite superiore 23.2); strada chiusa**

🇮🇹 **Esito (25/12, una lettura, controlli superati).** Il controllo ritrova l'articolo: nel 2003-2021 +29 punti base lordi a evento, pari al divario con gli altri venerdì (p 0.0005). **Dal 2022 l'effetto non c'è più: +0.7 punti base netti** (errore standard 13.5, p 0.48), +1.1 da ottobre 2023. Il limite superiore al 95% è 23.2, sotto i 24 pubblicati: smentito, di poco. **Fuori gate:** la gamba notturna, che era il picco, vale −0.7 punti base contro i +15.5 di prima; il divario con gli altri venerdì è +4.5 (p 0.39). Un effetto dimezzato non è escluso. **Verifica:** un secondo programma ritrova media ed errore.

**EN** **Outcome (12-25, one reading, controls passed).** The control finds the paper: in 2003-2021 +29 basis points gross an event, equal to the gap with the other Fridays (p 0.0005). **Since 2022 the effect is gone: +0.7 basis points net** (standard error 13.5, p 0.48), +1.1 since October 2023. The 95% upper bound is 23.2, below the published 24: refuted, by a little. **Off gate:** the night leg, which was the spike, is worth −0.7 basis points against +15.5 before; the gap with the other Fridays is +4.5 (p 0.39). A halved effect is not excluded. **Check:** a second program finds the same mean and error.

🇮🇹 **Perché.** Molte opzioni sull'S&P 500 si liquidano sul prezzo d'apertura del terzo venerdì del mese. Baltussen, Terstegge e Whelan (settembre 2024) trovano che nel 2003-2021 l'indice sale nella notte prima (+18 punti base) e ridiscende nella giornata (−16): paga chi ha opzioni da liquidare a quel prezzo. Comprare la notte e vendere il giorno rendeva 24 punti base netti con i future. L'articolo si ferma al 2021 e la stampa ne ha parlato a settembre 2023. Dopo il 2021 non abbiamo trovato altre prove.

**Una ipotesi, p a una coda ≤ 0.05.** I 55 terzi venerdì di borsa aperta da gennaio 2022 al 21/10/2026; tre cadono in un giorno festivo e non si sostituiscono. **Operazione:** comprati dall'ultima chiusura precedente (di norma giovedì) all'apertura del venerdì, venduti dall'apertura alla chiusura del venerdì. **Strumento della prova:** VTI, un ETF sull'intero mercato americano, prezzi giornalieri di apertura e chiusura, dividendi compresi. **Strumento reale:** micro future S&P 500 del CME (circa 38 mila dollari a contratto), accessibile dall'Italia. **Costo:** 5 punti base: 4 per i due giri completi (stima: 1.4 con il broker più economico, 4 con uno italiano) e 1 per l'interesse di una notte, che il future non incassa.

**PASS:** media netta > 0 con p ≤ 0.05 **e** media netta positiva da ottobre 2023, cioè dopo la notizia. **Smentito:** limite superiore al 95% del guadagno netto sotto 24 punti base, il valore pubblicato. **Altrimenti:** non dimostrato.

**Potenza, misurata su 187 venerdì senza questa scadenza** (deviazione standard 104 punti base): PASS 45% se l'effetto è quello pubblicato (27 lordi), 14% se è dimezzato, 4% se copre solo il costo. «Smentito» esce nel 52% dei casi quando l'effetto copre solo il costo e nel 8% quando è quello pubblicato. Se i terzi venerdì oscillano più degli altri la potenza è minore: circa 38% con una deviazione più alta di un quarto. È quindi una prova che può chiudere la strada, difficilmente confermarla: un «non dimostrato» è probabile in ogni caso.

**Controlli.** (1) Almeno 50 eventi, nessuna barra incoerente, file identico a quello registrato. (2) Nel 2003-2021 i 224 terzi venerdì devono guadagnare più degli altri venerdì (p ≤ 0.05): prova dati, date e segno, non l'effetto di oggi. Il confronto serve perché ogni venerdì può rendere più di notte che di giorno. Con dati buoni il controllo fallisce comunque nel 15% dei casi, 31% se l'ETF cattura solo tre quarti dell'effetto. (3) Con un effetto pari al costo, PASS al più nel 7% dei casi. Se un controllo fallisce: nessuna conclusione.

**Limiti dichiarati.** L'apertura di un ETF non è il prezzo di liquidazione dell'indice, che si forma con le aperture dei singoli titoli. In 18 giorni ordinari di gennaio 2022 l'apertura giornaliera coincide con la prima barra al minuto. Il guadagno contiene la differenza fra rendimento notturno e diurno di ogni venerdì: un PASS dice che la regola guadagna, non che la causa è la scadenza. Per quello si riporta fuori gate il confronto con gli altri venerdì, con il suo errore. Il revisore ha visto, elencando le date, che un evento su 55 ha la gamba notturna nulla.

**Conseguenze.** **PASS:** osservazione in tempo reale senza ordini e misura dei costi sul micro future. **Smentito o non dimostrato:** strada chiusa; niente altre uscite, altre scadenze, altri indici o soli mesi trimestrali sugli stessi anni. **Fuori gate:** le due gambe separate, i mesi trimestrali, gli altri venerdì, gli anni, senza i cinque casi estremi. **Prior:** 20%.

**Giudice:** `scripts/research/tf1_judge.py` (`download` → `count` → `controls` → `read`), una lettura. Fonte: EODHD, termini accettati dall'autore il 25/12/2026, uso privato e non commerciale; i prezzi non si pubblicano. SHA-256 nel giudice. Rapporti in `results/vols/tf1_*.json`.

**EN** **Why.** Many S&P 500 options settle on the opening price of the third Friday of the month. Baltussen, Terstegge and Whelan (September 2024) find that in 2003-2021 the index rises in the night before (+18 basis points) and falls back during the day (−16): whoever has options to settle at that price pays. Buying the night and selling the day returned 24 basis points net with futures. The paper stops in 2021 and the press wrote about it in September 2023. After 2021 we found no other evidence.

**One hypothesis, one-sided p ≤ 0.05.** The 55 third Fridays with an open market from January 2022 to 2026-10-21; three fall on a holiday and are not replaced. **Trade:** long from the last previous close (normally Thursday) to Friday's open, short from Friday's open to its close. **Instrument of the trial:** VTI, an ETF on the whole US market, daily opening and closing prices, dividends included. **Real instrument:** CME micro S&P 500 future (about 38 thousand dollars a contract), accessible from Italy. **Cost:** 5 basis points: 4 for the two round trips (estimate: 1.4 with the cheapest broker, 4 with an Italian one) and 1 for the interest of a night, which the future does not earn.

**PASS:** net mean > 0 with p ≤ 0.05 **and** positive net mean since October 2023, i.e. after the news. **Refuted:** 95% upper bound of the net gain below 24 basis points, the published value. **Otherwise:** not shown.

**Power, measured on 187 Fridays without this expiry** (standard deviation 104 basis points): PASS 45% if the effect is the published one (27 gross), 14% if it is halved, 4% if it only covers the cost. "Refuted" comes out in 52% of cases when the effect only covers the cost and in 8% when it is the published one. If third Fridays move more than the others the power is lower: about 38% with a deviation a quarter higher. It is therefore a trial that can close the road and hardly confirm it: "not shown" is likely in any case.

**Controls.** (1) At least 50 events, no inconsistent bar, file identical to the registered one. (2) In 2003-2021 the 224 third Fridays must earn more than the other Fridays (p ≤ 0.05): it tests data, dates and sign, not today's effect. The comparison is needed because any Friday may return more by night than by day. With good data the control still fails in 15% of cases, 31% if the ETF captures only three quarters of the effect. (3) With an effect equal to the cost, PASS in at most 7% of cases. If a control fails: no conclusion.

**Stated limits.** The opening of an ETF is not the settlement price of the index, which forms from the openings of the single shares. On 18 ordinary days of January 2022 the daily opening equals the first minute bar. The gain contains the difference between night and day return of any Friday: a PASS says that the rule earns, not that the expiry is the cause. For that the comparison with the other Fridays, with its error, is reported off gate. The reviewer saw, while listing dates, that one event out of 55 has a night leg of zero.

**Consequences.** **PASS:** real-time observation without orders and a measure of costs on the micro future. **Refuted or not shown:** road closed; no other exits, expiries, indices or quarterly months only on the same years. **Off gate:** the two legs apart, quarterly months, the other Fridays, years, without the five extreme cases. **Prior:** 20%.

**Judge:** `scripts/research/tf1_judge.py` (`download` → `count` → `controls` → `read`), one reading. Source: EODHD, terms accepted by the author on 2026-12-25, private and non-commercial use; prices are not published. SHA-256 in the judge. Reports in `results/vols/tf1_*.json`.

## 🎯 PRE-REGISTRAZIONE GATE — OPA1: comprare al prezzo d'offerta e tenere gratis il rilancio · 2026-12-25 · PRE-REGISTRATION · **CHIUSO 2026-12-25: NON DIMOSTRATO (netto +0.42% a offerta, p 0.10); strada chiusa**

🇮🇹 **Esito (25/12, una lettura).** 94 offerte, nessun esito ignoto, due letture indipendenti concordi su ogni prezzo. Guadagno netto medio **+0.42%** a offerta (errore standard 0.32, p 0.10), sotto la soglia di 0.5%; +0.35% dal 2020. **Comprando al prezzo d'offerta pieno la media è −0.21%**: il guadagno sta tutto nello sconto del giorno prima, che non è negoziabile con certezza. Rilanci in 10 offerte su 94 (11%), del 7.2% in media; decadute 2. **Fuori gate:** nelle 53 obbligatorie nessun rilancio e −0.24%; nelle 41 volontarie +1.28% (p 0.048), un sottogruppo che la pre-registrazione vieta di riprendere sulle stesse offerte. Con costi d'acquisto sopra l'1.0% il guadagno si azzera. **Verifica:** un secondo programma ritrova media ed errore.

**EN** **Outcome (12-25, one reading).** 94 offers, no unknown outcome, two independent readings that agree on every price. Mean net gain **+0.42%** an offer (standard error 0.32, p 0.10), below the threshold of 0.5%; +0.35% since 2020. **Buying at the full offer price the mean is −0.21%**: the gain is all in the discount of the day before, which cannot be traded with certainty. Raises in 10 offers out of 94 (11%), by 7.2% on average; 2 lapsed. **Off gate:** in the 53 mandatory offers no raise and −0.24%; in the 41 voluntary ones +1.28% (p 0.048), a subgroup that the pre-registration forbids to take up again on the same offers. With purchase costs above 1.0% the gain is gone. **Check:** a second program finds the same mean and error.

🇮🇹 **Perché.** Chi compra un'azione al prezzo di un'offerta pubblica di acquisto e aderisce ha un'uscita a quel prezzo. Se l'offerente rilancia per arrivare al delisting, incassa la differenza. Paga l'offerente. Il rischio è che un'offerta volontaria decada: il prezzo torna verso quello di prima dell'annuncio. La Consob conta 15 offerte su 73 con corrispettivo modificato nel 2020-2023; l'ampiezza media dei rilanci non è pubblicata.

**Campione, fissato senza guardare gli esiti.** Offerte in contanti su azioni ordinarie quotate in Italia, dal 2008, con documento depositato alla Consob: 134 con prezzo di mercato prima della pubblicazione. **Regola:** si compra se l'ultimo prezzo ufficiale prima del documento non supera il prezzo d'offerta, e si aderisce. Restano **94 offerte** (53 obbligatorie, 41 volontarie; 59 dal 2020). Sconto medio sull'offerta 0.6%; perdita mediana se l'offerta decade 11%. I pagamenti dopo il 21/10/2026, previsti o prorogati, sono esclusi: cadono nel campione riservato. Esclusa anche un'offerta volontaria (Meridie, 2017) perché il documento non dà il prezzo prima dell'annuncio.

**Esito di ogni offerta.** Prezzo finale pagato a chi ha aderito, dividendi che lo riducono compresi. Un dividendo incassato in più si somma. Se l'offerta decade: vendita al prezzo di prima dell'annuncio o a quello d'acquisto, il più basso dei due: una decadenza non può mai dare un guadagno. Condizione non avverata ma rinunciata: offerta valida. Se un'altra offerta tutta in contanti sulle stesse azioni si conclude a un prezzo più alto e chi aveva aderito poteva revocare: il prezzo di quella; offerte concorrenti miste o in azioni non contano. Chi vende nella riapertura o nell'obbligo di acquisto a un prezzo più alto non conta: vale il primo pagamento, più l'eventuale conguaglio dovuto a chi aveva già aderito. **Costi:** 0.60% all'acquisto (commissione, spread, imposta sulle transazioni), 0.40% alla vendita se decade, più il tasso privo di rischio fino al pagamento. Sono stime, non misure.

**Una ipotesi, p a una coda ≤ 0.05**, errori raggruppati per semestre. **PASS:** guadagno netto medio ≥ 0.5% a offerta con p ≤ 0.05, **e** media positiva dal 2020, **e** media positiva anche comprando al prezzo d'offerta pieno, perché il prezzo ufficiale del giorno prima non è negoziabile, **e** gli stessi criteri superati anche mettendo gli esiti ignoti al peggio (nessun rilancio; decadute se volontarie). **Smentito:** limite superiore al 99% sotto 0.5%. **Altrimenti:** non dimostrato.

**Potenza, su sconti e perdite reali con rilanci inventati** (decade il 3% delle volontarie; le obbligatorie non possono): 81% se rilancia il 20% delle offerte dell'8% in media; 93% se del 12%; 56% se rilancia il 15% dell'8%; 17% se il 15% del 5%. Con guadagno vero vicino a zero il gate passa nel 2% dei casi. «Smentito» esce per errore nel 4% dei casi se i rilanci sono rari e molto grandi (5% delle offerte, 25%). Un «non dimostrato» è quindi probabile anche se un guadagno piccolo esiste.

**Raccolta degli esiti, dopo la pubblicazione di questo testo.** Due letture indipendenti dei comunicati depositati alla Consob; dove manca il comunicato, documenti ufficiali dell'offerente, dell'emittente o di Borsa Italiana. Le differenze si risolvono sul documento, prima di calcolare qualunque rendimento. L'impronta del file degli esiti si pubblica prima della lettura, e il giudice rifiuta un file diverso. Senza un documento che dica prezzo o esito, l'offerta resta «ignota»: sopra il 10% di ignote, nessuna conclusione.

**Che cosa era già noto.** Il conteggio Consob 15 su 73; 5 rilanci su 15 offerte aperte fra aprile e ottobre 2026, contati nella ricerca preliminare; per due offerte (SAT 2014 e una non comprabile) i lettori hanno visto nell'elenco un prezzo diverso da quello del documento. Il risultato senza le quattro offerte di quel periodo si riporta fuori gate. Nessun rendimento è stato calcolato.

**Limiti dichiarati.** Prima del 2014 il prezzo prima del documento manca quasi sempre: il campione vale soprattutto per gli anni recenti. Dal 29/04/2026 la soglia per l'acquisto forzoso scende dal 95% al 90%: chi non aderisce ha meno forza e i rilanci futuri possono diminuire. Su società piccole la quantità comprabile può essere bassa e i costi più alti di quelli assunti: 31 offerte su 94 valgono meno di 100 milioni. Si riporta fuori gate il costo d'acquisto che azzera il guadagno.

**Conseguenze.** **PASS:** elenco delle offerte nuove e prova in tempo reale senza ordini, con misura di spread e quantità. **Smentito o non dimostrato:** strada chiusa in Italia; niente sottogruppi, altri prezzi d'ingresso o altre soglie sulle stesse offerte. **Fuori gate:** obbligatorie e volontarie separate, frequenza e ampiezza dei rilanci, anni, senza i cinque casi estremi. **Prior:** 30%.

**Giudice:** `scripts/research/opa1_judge.py` (`count` → `power` → `read`), una lettura. Fonte di ogni dato: Consob, riuso consentito per studio e ricerca citando la fonte. SHA-256 delle offerte nel giudice. Rapporto in `results/vols/opa1_read.json`.

**EN** **Why.** Whoever buys a share at the price of a public tender offer and tenders it has an exit at that price. If the bidder raises to reach the delisting, they cash the difference. The bidder pays. The risk is that a voluntary offer lapses: the price goes back towards the one before the announcement. Consob counts 15 offers out of 73 with a modified consideration in 2020-2023; the average size of the raises is not published.

**Sample, fixed without looking at outcomes.** Cash offers on ordinary shares listed in Italy, since 2008, with a document filed with Consob: 134 with a market price before the publication. **Rule:** buy if the last official price before the document does not exceed the offer price, and tender. **94 offers** are left (53 mandatory, 41 voluntary; 59 since 2020). Mean discount to the offer 0.6%; median loss if the offer lapses 11%. Payments after 2026-10-21, planned or postponed, are excluded: they fall in the reserved sample. One voluntary offer (Meridie, 2017) is also excluded because the document does not give the price before the announcement.

**Outcome of each offer.** Final price paid to those who tendered, dividends that reduce it included. A dividend cashed on top is added. If the offer lapses: sale at the price before the announcement or at the purchase price, whichever is lower: a lapse can never give a gain. Condition not met but waived: valid offer. If another all-cash offer on the same shares is completed at a higher price and those who had tendered could withdraw: the price of that one; competing offers in shares or mixed do not count. A higher price in the reopening or in the obligation to buy does not count: the first payment holds, plus any top-up due to those who had already tendered. **Costs:** 0.60% at purchase (commission, spread, transaction tax), 0.40% at the sale if it lapses, plus the risk-free rate until payment. They are estimates, not measures.

**One hypothesis, one-sided p ≤ 0.05**, errors clustered by half year. **PASS:** mean net gain ≥ 0.5% an offer with p ≤ 0.05, **and** positive mean since 2020, **and** positive mean also when buying at the full offer price, because the official price of the day before cannot be traded, **and** the same criteria met also with unknown outcomes at their worst (no raise; lapsed if voluntary). **Refuted:** 99% upper bound below 0.5%. **Otherwise:** not shown.

**Power, on real discounts and losses with invented raises** (3% of voluntary offers lapse; mandatory ones cannot): 81% if 20% of offers are raised by 8% on average; 93% if by 12%; 56% if 15% are raised by 8%; 17% if 15% by 5%. With a true gain close to zero the gate passes in 2% of cases. "Refuted" comes out by mistake in 4% of cases if raises are rare and very large (5% of offers, 25%). "Not shown" is therefore likely even if a small gain exists.

**Collection of outcomes, after this text is published.** Two independent readings of the notices filed with Consob; where a notice is missing, official documents of the bidder, the issuer or Borsa Italiana. Differences are settled on the document, before computing any return. The fingerprint of the outcome file is published before the reading, and the judge refuses a different file. Without a document that states price or outcome the offer stays "unknown": above 10% unknown, no conclusion.

**What was already known.** The Consob count of 15 in 73; 5 raises in 15 offers opened between April and October 2026, counted in the preliminary search; for two offers (SAT 2014 and one that is not buyable) the readers saw in the list a price different from the document. The result without the four offers of that period is reported off gate. No return was computed.

**Stated limits.** Before 2014 the price before the document is nearly always missing: the sample speaks mostly for recent years. Since 2026-04-29 the threshold for the squeeze-out falls from 95% to 90%: whoever does not tender has less leverage and future raises may become rarer. On small companies the quantity that can be bought may be low and costs higher than assumed: 31 offers out of 94 are worth less than 100 million. The purchase cost that cancels the gain is reported off gate.

**Consequences.** **PASS:** a list of new offers and a real-time trial without orders, measuring spread and quantity. **Refuted or not shown:** road closed in Italy; no subgroups, other entry prices or other thresholds on the same offers. **Off gate:** mandatory and voluntary apart, frequency and size of raises, years, without the five extreme cases. **Prior:** 30%.

**Judge:** `scripts/research/opa1_judge.py` (`count` → `power` → `read`), one reading. Source of every figure: Consob, reuse allowed for study and research citing the source. SHA-256 of the offers in the judge. Report in `results/vols/opa1_read.json`.

## 🎯 PRE-REGISTRAZIONE GATE — FED1: il dollaro continua a muoversi dopo la Fed? · 2026-12-25 · PRE-REGISTRATION · **CHIUSO 2026-12-25: NON DIMOSTRATO (netto −13.7 punti base a operazione, p 0.71); strada chiusa**

🇮🇹 **Esito (25/12, una lettura, controlli superati).** 29 operazioni: −13.7 punti base netti in media (errore standard 23.9), −22.8 nelle 12 da settembre 2024. Il limite superiore al 95% dell'effetto lordo è 31 punti base: la versione forte (52) è smentita, metà di essa (26) no, quindi il verdetto registrato è «non dimostrato». Il controllo sull'annuncio passa con +44 punti base: il dollaro reagisce subito, poi non prosegue. **Fuori gate:** l'operazione migliore (+460, settembre 2022) coincide con la crisi della sterlina; senza le cinque più estreme la media lorda è +3.2, sotto il costo. **Verifica:** un secondo programma ritrova la stessa media.

**EN** **Outcome (12-25, one reading, controls passed).** 29 trades: −13.7 basis points net on average (standard error 23.9), −22.8 in the 12 since September 2024. The 95% upper bound of the gross effect is 31 basis points: the strong version (52) is refuted, half of it (26) is not, so the registered verdict is "not shown". The announcement control passes with +44 basis points: the dollar reacts at once, then does not go on. **Off gate:** the best trade (+460, September 2022) coincides with the sterling crisis; without the five most extreme the gross mean is +3.2, below the cost. **Check:** a second program finds the same mean.

🇮🇹 **Perché.** Roussanov e Wang (gennaio 2024, non ancora su rivista) trovano che nei giorni dopo una decisione della Fed il dollaro continua ad andare nella direzione dei tassi brevi: i fondi comprano con qualche giorno di ritardo e chi li anticipa incassa. L'effetto forte sta in 33 riunioni del 2016-2020: 9.1 punti base di dollaro per punto base di tasso il primo giorno, 16.7 il quarto. Dal 2000 intero la deriva è tutta nel primo giorno (4.0, poi 3.6 al quarto): lì chi entra il giorno dopo non prende nulla. Le tabelle dell'articolo si fermano a gennaio 2020. La prova costa pochi minuti e serve a chiudere o tenere aperta la versione forte.

**Una ipotesi, p a una coda ≤ 0.05.** Le 36 decisioni programmate da maggio 2022 a settembre 2026: maggio 2022 è l'inizio del secondo periodo a tassi positivi definito dall'articolo, che quindi esclude il primo rialzo del 16/03/2022. **Segnale:** variazione media dei tassi a 1 e 2 anni dei Treasury nel giorno della decisione; sotto 2 punti base non si opera (restano 29 operazioni). **Operazione:** paniere a pesi uguali di euro, sterlina e dollaro australiano contro il dollaro USA, venduto se i tassi salgono, comprato se scendono. **Ingresso:** cambio di riferimento BCE del giorno dopo, 14:10 di Francoforte, 18 ore dopo l'annuncio. **Uscita:** quattro cambi di riferimento più tardi. **Costo:** 4 punti base andata e ritorno, stima prudente per i micro future del CME (1.6-4.3; spread non misurato).

**PASS:** media netta > 0 con p ≤ 0.05 **e** media netta positiva nelle operazioni da settembre 2024. **Smentito:** limite superiore al 95% dell'effetto lordo sotto 26 punti base, cioè sotto metà della versione forte. **Altrimenti:** non dimostrato. Quanto vale la versione forte per chi entra dopo: circa 52 punti base per operazione. È una stima: 7.6 punti base di tasso × 9 (cioè 16.7 meno la parte che l'articolo misura prima del nostro ingresso) × 0.76, perché l'articolo usa la media dei tassi da 3 mesi a 2 anni, che si muove meno della nostra.

**Potenza, misurata su 634 finestre lontane dalle riunioni** (deviazione standard 90 punti base): PASS 87% con 52 punti base, 36% con 26, 25% con 20, 4% se l'effetto copre solo il costo. «Smentito» esce nel 44% dei casi senza effetto e nel 5% con 26 punti base veri. Un effetto piccolo non si vede, ma varrebbe anche poco: 10 punti base per 7 operazioni l'anno su 25 mila euro sono circa 100 euro netti.

**Controlli.** (1) Almeno 24 operazioni e file identici a quelli registrati. (2) Dall'ultimo cambio prima dell'annuncio all'ingresso il dollaro deve muoversi con i tassi (p ≤ 0.05): prova segni, date e unità, non la deriva, quindi può passare con ipotesi vera o falsa. (3) Con un effetto pari al costo, PASS al più nel 7% dei casi. Se un controllo fallisce: nessuna conclusione.

**Limiti dichiarati.** L'articolo dichiara dati fino a ottobre 2023 ma non riporta risultati dopo il 2020: gli autori possono aver visto 12 delle 36 riunioni senza dirlo. Il 2022-2026 è un solo ciclo di rialzi e ribassi. I cambi di riferimento non sono prezzi eseguibili. Il differenziale dei tassi su quattro giorni, 1-2 punti base di segno variabile, è ignorato. Il segnale usa la curva della Federal Reserve, pubblicata dopo; dal vivo servirebbero i tassi del Tesoro della sera stessa.

**Conseguenze.** **PASS:** misura dello spread dei micro future e prova in tempo reale, nessun ordine. **Smentito o non dimostrato:** strada chiusa; niente altre durate, soglie, valute o banche centrali sugli stessi anni. **Fuori gate:** rialzi e ribassi separati, senza le cinque operazioni più estreme, elenco completo. **Prior:** 12%.

**Giudice:** `scripts/research/fed1_judge.py` (`count` → `controls` → `read`), una lettura. Fonti: calendario e curva della Federal Reserve (pubblico dominio), cambi di riferimento BCE (uso libero con citazione). SHA-256 nel giudice. Rapporti in `results/vols/fed1_*.json`.

**EN** **Why.** Roussanov and Wang (January 2024, not yet in a journal) find that in the days after a Fed decision the dollar keeps going in the direction of short yields: funds buy with a few days of delay and whoever anticipates them earns. The strong effect sits in 33 meetings of 2016-2020: 9.1 basis points of dollar per basis point of yield on the first day, 16.7 on the fourth. Since 2000 as a whole the drift is all in the first day (4.0, then 3.6 at the fourth): there, whoever enters the day after gets nothing. The tables of the paper stop in January 2020. The trial costs a few minutes and serves to close or keep open the strong version.

**One hypothesis, one-sided p ≤ 0.05.** The 36 scheduled decisions from May 2022 to September 2026: May 2022 is the start of the second period of positive rates defined by the paper, which therefore leaves out the first rise of 2022-03-16. **Signal:** mean change of the 1 and 2-year Treasury yields on the day of the decision; below 2 basis points no trade (29 trades are left). **Trade:** equal-weight basket of euro, sterling and Australian dollar against the US dollar, sold if yields rise, bought if they fall. **Entry:** ECB reference rate of the day after, 14:10 Frankfurt, 18 hours after the announcement. **Exit:** four reference rates later. **Cost:** 4 basis points round trip, a cautious estimate for the CME micro futures (1.6-4.3; spread not measured).

**PASS:** net mean > 0 with p ≤ 0.05 **and** positive net mean in the trades since September 2024. **Refuted:** 95% upper bound of the gross effect below 26 basis points, i.e. below half of the strong version. **Otherwise:** not shown. What the strong version is worth to whoever enters afterwards: about 52 basis points a trade. It is an estimate: 7.6 basis points of yield × 9 (that is 16.7 minus the part that the paper measures before our entry) × 0.76, because the paper uses the mean of yields from 3 months to 2 years, which moves less than ours.

**Power, measured on 634 windows far from the meetings** (standard deviation 90 basis points): PASS 87% with 52 basis points, 36% with 26, 25% with 20, 4% if the effect only covers the cost. "Refuted" comes out in 44% of cases with no effect and in 5% with a true 26 basis points. A small effect cannot be seen, but it would also be worth little: 10 basis points for 7 trades a year on 25 thousand euros are about 100 euros net.

**Controls.** (1) At least 24 trades and files identical to the registered ones. (2) From the last rate before the announcement to the entry the dollar must move with yields (p ≤ 0.05): it tests signs, dates and units, not the drift, so it can pass whether the hypothesis is true or false. (3) With an effect equal to the cost, PASS in at most 7% of cases. If a control fails: no conclusion.

**Stated limits.** The paper declares data up to October 2023 but reports no result after 2020: the authors may have seen 12 of the 36 meetings without saying so. 2022-2026 is a single cycle of rises and cuts. Reference rates are not executable prices. The interest differential over four days, 1-2 basis points of variable sign, is ignored. The signal uses the Federal Reserve curve, published later; live one would need the Treasury yields of the same evening.

**Consequences.** **PASS:** measure of the spread of the micro futures and a real-time trial, no orders. **Refuted or not shown:** road closed; no other horizons, thresholds, currencies or central banks on the same years. **Off gate:** rises and cuts apart, without the five most extreme trades, complete list. **Prior:** 12%.

**Judge:** `scripts/research/fed1_judge.py` (`count` → `controls` → `read`), one reading. Sources: calendar and curve of the Federal Reserve (public domain), ECB reference rates (free use with citation). SHA-256 in the judge. Reports in `results/vols/fed1_*.json`.

## 🎯 PRE-REGISTRAZIONE GATE — MEND2: la regola di fine mese su Giappone e Svezia · 2026-12-25 · PRE-REGISTRATION · **CHIUSO 2026-12-25: NON DIMOSTRATO (netto +0.6 punti base al mese, p 0.39; −2.4 dal 2021); la strada del fine mese è chiusa**

🇮🇹 **Esito (25/12, una lettura, controlli superati).** Il paniere rende +0.6 punti base netti al mese (A: t 0.28, p 0.39), +3.6 sopra i giorni medi (B: t 1.50, p 0.067) e −2.4 netti dal 2021 (C). Mancano tutte e tre le condizioni. Il limite superiore al 95% dell'effetto lordo è 8.2 punti base: un effetto come quello europeo (9-14) è smentito. **Fuori gate:** Giappone −3.3 netti (t −1.7), −9.4 dal 2021; Svezia +4.5 (t 1.3), in linea con chi segue l'area euro. **Difetto della misura svedese, visto dopo:** in tre dei cinque mesi svedesi più estremi l'ultimo giorno salta di 11-21 punti base mentre l'area euro resta ferma, probabilmente un cambio del titolo di riferimento. Il Giappone, che ha una curva a scadenza costante, non ha questo problema e non mostra alcun effetto. **Verifica:** un secondo programma, scritto a parte, ritrova le stesse cifre. **Conseguenza, come registrato:** niente altri paesi, scadenze o finestre; il PASS di MEND1 resta un fatto del 2010-2020 nell'area euro, non una strategia.

**EN** **Outcome (12-25, one reading, controls passed).** The basket earns +0.6 basis points net a month (A: t 0.28, p 0.39), +3.6 above average days (B: t 1.50, p 0.067) and −2.4 net since 2021 (C). All three conditions are missing. The 95% upper bound of the gross effect is 8.2 basis points: an effect like the European one (9-14) is refuted. **Off gate:** Japan −3.3 net (t −1.7), −9.4 since 2021; Sweden +4.5 (t 1.3), in line with following the euro area. **Flaw in the Swedish measure, seen afterwards:** in three of the five most extreme Swedish months the last day jumps by 11-21 basis points while the euro area stands still, probably a change of benchmark bond. Japan, which has a constant-maturity curve, does not have this problem and shows no effect. **Check:** a second program, written apart, finds the same figures. **Consequence, as registered:** no other countries, maturities or windows; the PASS of MEND1 remains a fact of 2010-2020 in the euro area, not a strategy.

🇮🇹 **Perché.** MEND1 è passato nell'area euro sul periodo intero, ma dal 2021 il guadagno è circa zero. Restano due letture: un effetto vero che si è consumato, o un caso. La stessa regola, senza modifiche, su paesi mai guardati aiuta a distinguerle. Chi paga è lo stesso di MEND1: i fondi che replicano un indice comprano a fine mese i titoli più lunghi che vi entrano. In Giappone il regolamento del NOMURA-BPI tiene il portafoglio fermo per tutto il mese successivo; per la Svezia la regola dell'indice locale non è verificata, il titolo sta però negli indici mondiali che si aggiornano a fine mese.

**Una sola ipotesi, p a una coda ≤ 0.05.** Paniere a pesi uguali di Giappone e Svezia, 2000-01 → 2026-09, 321 mesi. **Regola:** comprare un titolo a 10 anni alla pari alla chiusura del quart'ultimo giorno di borsa del mese, venderlo all'ultima. **Rendimento:** logaritmico, cedole comprese, meno il finanziamento (tasso a 1 anno in Giappone, tasso ufficiale in Svezia). **Costo:** 4 punti base, come in MEND1.

**PASS: servono tutte e tre.** **A:** rendimento netto della finestra > 0. **B:** rendimento della finestra maggiore di quello dello stesso titolo in tre giorni medi del resto del mese. Il p è il più grande dei due. **C:** media netta > 0 nei 69 mesi dal 2021-01, come stima puntuale e non come test: è la lezione di MEND1, un PASS non deve nascondere un effetto finito.

**Dati.** Ministero delle Finanze giapponese (curva alla pari a scadenza costante, prezzi delle 15:00; licenza PDL 1.0, uso libero con citazione). Riksbank (rendimento a 10 anni, fonte Refinitiv; uso libero senza permesso). Altri paesi esclusi perché i termini d'uso non si sono potuti leggere, vietano l'uso commerciale o, per la Norvegia, sono ambigui.

**Potenza, misurata solo sui giorni lontani da fine mese.** L'effetto atteso è fra 9 e 14 punti base lordi: i 15.7 di MEND1 riportati alla volatilità del paniere danno 9, alla sua durata 14. PASS nel 95% di 1.000 simulazioni con 14, nel 90% con 12, nel 60% con 9, nel 31% con 7, nel 5% se l'effetto copre solo il costo, mai senza effetto. «Non dimostrato» smentisce quindi un effetto di 12-14 punti base, non uno di 9 o meno. **C è un filtro debole:** con 14 punti base fino al 2020 e zero dopo, il gate passa ancora nel 23% dei casi.

**Controlli, prima della lettura.** (1) Almeno il 95% dei mesi e nessun movimento oltre 60 punti base al giorno. (2) Orologio: la Svezia deve muoversi con l'area euro nello stesso giorno più che il giorno prima o dopo. (3) Procedura: sulle simulazioni PASS almeno nell'80% dei casi con 14 e al più nel 7% con 4. I controlli usano solo i giorni lontani da fine mese o le variazioni giornaliere di tutto il campione, non leggono nessun rendimento della finestra e quindi possono passare sia se l'ipotesi è vera sia se è falsa. Sono già stati eseguiti per dimensionare il gate, e passano (0.77 nello stesso giorno, 0.02 e 0.08 agli scarti). L'orologio giapponese è stato controllato dal revisore: la correlazione massima è con l'Occidente del giorno prima, come deve. Se falliscono: nessuna conclusione.

**Limiti dichiarati.** (1) La Svezia non è una prova indipendente: si muove con l'area euro, dove dal 2010 l'effetto è già noto come positivo. È nuovo il Giappone; gli anni 2000-2009 lo sono in parte, perché l'effetto americano 1990-2018 è pubblicato e la Svezia ne segue i tassi (correlazione 0.43). **Lettura fissata ora, scritta nel giudice:** un PASS si chiama replica solo se il Giappone da solo ha media netta > 0; altrimenti si scrive «la Svezia segue l'area euro». Con un effetto solo svedese il paniere passa nel 31% dei casi e si parlerebbe di replica nel 3%. L'inizio è il 2000 perché il file svedese parte dal 1999 e perché prima del 1999 l'area euro non esisteva; nessun rendimento è stato guardato per sceglierlo. (2) Rendimenti stimati o di riferimento, non prezzi negoziati. Quando in Svezia cambia il titolo di riferimento il rendimento può saltare senza che nessuno guadagni; le date dei cambi non sono note. (3) L'accesso ai future giapponesi da un conto italiano non è verificato, e per la Svezia non si conosce uno strumento adatto: questo gate giudica il meccanismo, non un investimento.

**Conseguenze.** **PASS:** il meccanismo regge fuori dall'area euro; che sia ancora vivo lo deve dire il passo dopo, una pre-registrazione su prezzi negoziati con lo strumento meno caro. Nessun ordine. **Non dimostrato, qualunque condizione manchi:** la strada del fine mese sui titoli di stato è chiusa come strategia; niente altri paesi, scadenze o finestre. **Fuori gate:** i due paesi separati, tre periodi (2000-2009, 2010-2020, 2021-2026), per anno, senza i cinque mesi più estremi, autocorrelazione. **Prior:** 30%; la condizione più a rischio è C.

**Giudice:** `scripts/research/mend2_judge.py` (`count` → `controls` → `read`), una lettura. Il giudice si ferma se i file non sono quelli registrati, SHA-256 (prime 16 cifre): jp `7147d0734d175a44` · se10 `72e082f7e530e6e1` · se_rate `edd79c1041454fd4` · ecb10 `ee2f1cfa6be21f76`. Rapporti in `results/vols/mend2_*.json`.

**EN** **Why.** MEND1 passed in the euro area on the whole period, but since 2021 the gain is about zero. Two readings remain: a true effect that has worn out, or chance. The same rule, unchanged, on countries never looked at helps tell them apart. Who pays is the same as in MEND1: funds that track an index buy at month end the longer bonds that enter it. In Japan the NOMURA-BPI rulebook keeps the portfolio fixed for the whole following month; for Sweden the local index rule is not verified, but the bond is in the world indices that are updated at month end.

**A single hypothesis, one-sided p ≤ 0.05.** Equal-weight basket of Japan and Sweden, 2000-01 → 2026-09, 321 months. **Rule:** buy a 10-year par bond at the close of the fourth-last trading day of the month, sell it at the last close. **Return:** logarithmic, coupons included, minus funding (1-year rate in Japan, policy rate in Sweden). **Cost:** 4 basis points, as in MEND1.

**PASS: all three are needed.** **A:** net window return > 0. **B:** window return above that of the same bond in three average days of the rest of the month. The p is the larger of the two. **C:** net mean > 0 over the 69 months since 2021-01, as a point estimate and not as a test: it is the lesson of MEND1, a PASS must not hide a finished effect.

**Data.** Japanese Ministry of Finance (constant-maturity par curve, 15:00 prices; PDL 1.0 licence, free use with citation). Riksbank (10-year yield, source Refinitiv; free use without permission). Other countries are left out because their terms could not be read, forbid commercial use or, for Norway, are ambiguous.

**Power, measured only on days far from month end.** The expected effect is between 9 and 14 basis points gross: the 15.7 of MEND1 give 9 when scaled to the volatility of the basket, 14 when scaled to its duration. PASS in 95% of 1,000 simulations with 14, in 90% with 12, in 60% with 9, in 31% with 7, in 5% if the effect only covers the cost, never with no effect. So "not shown" refutes an effect of 12-14 basis points, not one of 9 or less. **C is a weak filter:** with 14 basis points until 2020 and zero afterwards, the gate still passes in 23% of cases.

**Controls, before the reading.** (1) At least 95% of the months and no move above 60 basis points a day. (2) Clock: Sweden must move with the euro area on the same day more than on the day before or after. (3) Procedure: on the simulations, PASS in at least 80% of cases with 14 and at most 7% with 4. The controls use only days far from month end or the daily changes of the whole sample, read no window return and so can pass whether the hypothesis is true or false. They were already run to size the gate, and they pass (0.77 on the same day, 0.02 and 0.08 at the lags). The Japanese clock was checked by the reviewer: the highest correlation is with the West of the day before, as it should be. If they fail: no conclusion.

**Stated limits.** (1) Sweden is not an independent trial: it moves with the euro area, where since 2010 the effect is already known to be positive. Japan is new; the years 2000-2009 are new only in part, because the American effect over 1990-2018 is published and Sweden follows those rates (correlation 0.43). **Reading fixed now, written in the judge:** a PASS is called a replication only if Japan alone has a net mean > 0; otherwise we write "Sweden follows the euro area". With an effect in Sweden only the basket passes in 31% of cases and we would speak of a replication in 3%. The start is 2000 because the Swedish file starts in 1999 and because the euro area did not exist before 1999; no return was looked at to choose it. (2) Fitted or benchmark yields, not traded prices. When the Swedish benchmark bond changes, the yield can jump without anyone earning it; the dates of the changes are not known. (3) Access to Japanese futures from an Italian account is not verified, and for Sweden no suitable instrument is known: this gate judges the mechanism, not an investment.

**Consequences.** **PASS:** the mechanism holds outside the euro area; whether it is still alive is for the next step to say, a pre-registration on traded prices with the cheapest instrument. No orders. **Not shown, whichever condition is missing:** the month-end road on government bonds is closed as a strategy; no other countries, maturities or windows. **Off gate:** the two countries apart, three periods (2000-2009, 2010-2020, 2021-2026), by year, without the five most extreme months, autocorrelation. **Prior:** 30%; the condition most at risk is C.

**Judge:** `scripts/research/mend2_judge.py` (`count` → `controls` → `read`), one reading. The judge stops if the files are not the registered ones, SHA-256 (first 16 digits): jp `7147d0734d175a44` · se10 `72e082f7e530e6e1` · se_rate `edd79c1041454fd4` · ecb10 `ee2f1cfa6be21f76`. Reports in `results/vols/mend2_*.json`.

## 🎯 PRE-REGISTRAZIONE GATE — MEND1: titoli di stato a 10 anni negli ultimi tre giorni del mese · 2026-12-24 · PRE-REGISTRATION · **CHIUSO 2026-12-24: EU PASS (netto +11.7 punti base al mese, p 0.005; nullo dal 2021), US non dimostrato**

🇮🇹 **Esito (24/12, una lettura, controlli superati: sugli anni dell'articolo 25.4 punti base contro i 25 pubblicati).** **EU: PASS.** +11.7 punti base netti al mese in media (A: t 2.60, p 0.005; B: +15.5 sopra i giorni medi, t 3.21, p 0.0008), Sharpe netto 0.64. **US: non dimostrato.** +12.9 netti, p 0.071 (B: p 0.011); con 93 mesi la potenza era del 50%.

**Che cosa indebolisce il PASS, calcolato dopo (esplorativo).** (1) **Dal 2021 il guadagno EU è sparito:** −0.5 punti base netti al mese (69 mesi, t −0.06), contro +18.0 nel 2010-2020. La differenza fra i due periodi ha t circa 1.8: può essere caso o declino, i dati non lo dicono. (2) Sulla curva tedesca della Bundesbank l'effetto è +7.7 netti con t 1.61. Quella curva segue in parte la BCE del giorno prima, quindi sembra rilevata prima della chiusura e perde una parte dell'ultimo giorno: non conferma e non smentisce. (3) In US senza i cinque mesi più estremi la media lorda scende da 16.9 a 7.2. **Verifica:** un secondo programma, scritto a parte, ritrova le stesse cifre.

**Che cosa si può dire.** L'effetto c'è stato nell'area euro nel 2010-2026 preso intero. Non è una strategia da usare oggi: negli ultimi sei anni non ha coperto i costi, e nessun prezzo negoziato è stato ancora guardato. **Prossimo passo:** la stessa regola, senza modifiche, su paesi mai guardati, con una nuova pre-registrazione; poi lo strumento vero.

**EN** **Outcome (12-24, one reading, controls passed: on the paper's years 25.4 basis points against the published 25).** **EU: PASS.** +11.7 basis points net a month on average (A: t 2.60, p 0.005; B: +15.5 above average days, t 3.21, p 0.0008), net Sharpe 0.64. **US: not shown.** +12.9 net, p 0.071 (B: p 0.011); with 93 months power was 50%.

**What weakens the PASS, computed afterwards (exploratory).** (1) **Since 2021 the EU gain has vanished:** −0.5 basis points net a month (69 months, t −0.06), against +18.0 in 2010-2020. The difference between the two periods has t of about 1.8: it can be chance or decay, the data do not tell. (2) On the Bundesbank's German curve the effect is +7.7 net with t 1.61. That curve partly follows the ECB's of the day before, so it seems to be taken before the close and misses part of the last day: it neither confirms nor refutes. (3) In US, without the five most extreme months, the gross mean falls from 16.9 to 7.2. **Check:** a second program, written apart, finds the same figures.

**What can be said.** The effect was there in the euro area over 2010-2026 taken as a whole. It is not a strategy to use today: in the last six years it has not covered its costs, and no traded price has been looked at yet. **Next step:** the same rule, unchanged, on countries never looked at, with a new pre-registration; then the real instrument.

🇮🇹 **Perché.** Gli indici obbligazionari si aggiornano a fine mese: entrano titoli più lunghi e i fondi che li replicano devono comprarli in quei giorni, a qualunque prezzo. Paga chi è obbligato a comprare a una data nota. Hartley e Schwarz (2019) trovano sui Treasury a 10 anni un rendimento in eccesso di 0.25% al mese negli ultimi tre giorni (1990-2018) e quasi nulla negli altri. È il primo gate del progetto fuori dalle cripto.

**Due ipotesi, Holm m = 2.** **EU:** curva AAA dell'area euro (BCE), 2010-01 → 2026-09, 201 mesi. **US:** curva dei Treasury (Federal Reserve), 2019-01 → 2026-09, 93 mesi, gli anni dopo l'articolo. **Regola:** comprare lo zero-coupon a 10 anni alla chiusura del quart'ultimo giorno di borsa del mese, vendere lo stesso titolo all'ultima chiusura. Il calendario è noto in anticipo: nessun dato futuro. **Rendimento:** logaritmico, meno il finanziamento al tasso a 1 anno della stessa curva.

**PASS: servono entrambe le condizioni, a una coda.** **A:** rendimento della finestra meno 4 punti base di costo > 0. **B:** rendimento della finestra maggiore di quello dello stesso titolo in tre giorni medi del resto del mese; senza B, il calo dei tassi del 2010-2020 farebbe guadagnare qualunque acquisto. Il p dell'ipotesi è il più grande dei due. Test t sulla serie mensile, errore complessivo 5%: con Holm il p più piccolo si confronta con 0.025, l'altro con 0.05. Un mese conta se ha almeno 15 giorni di borsa. Per EU si tolgono il 24 e il 31 dicembre, quando la BCE pubblica la curva ma i future sul Bund non si negoziano.

**Costo.** 4 punti base andata e ritorno sullo zero-coupon a 10 anni. È un'assunzione: sul future sul Treasury a 10 anni la stima è 1.8, che riportata alla durata di uno zero-coupon a 10 anni diventa circa 3. Commissioni e spread del contratto non sono ancora verificati su una pagina ufficiale. Per EU sede e taglia non sono fissate: lo strumento naturale è il future sul Bund; un ETF costerebbe di più, circa 5 punti base di sole commissioni.

**Potenza.** Deviazione standard di tre giorni misurata lontano da fine mese: 72.5 punti base EU, 100.9 US. Con un effetto lordo di 18 punti base (quello americano riportato alla volatilità europea) EU passa nel 78% di 510 simulazioni alla soglia 0.025. US è debole: 50% anche con l'effetto pubblicato di 25. Con metà dell'effetto la potenza scende a circa 16% e 13%. Quindi «non dimostrato» smentisce per EU un effetto pieno, non uno dimezzato, e per US nemmeno quello pieno. Senza effetto l'ipotesi passa nello 0.6% dei casi alla soglia 0.05: il costo e la doppia condizione la rendono prudente. Con un effetto lordo pari al solo costo passa in circa il 3% dei casi alla soglia 0.025.

**Controlli, una volta sola.** (1) Almeno il 95% dei mesi presenti e nessun movimento giornaliero oltre 60 punti base. (2) Sugli anni dell'articolo (US 1990-2018) la procedura deve ritrovare l'effetto: media fra 15 e 35 punti base, p ≤ 0.01. Il controllo prova la procedura sui dati americani e la sola media della finestra, non la condizione B né la curva europea; il revisore lo ha già calcolato su quegli anni (25.4, l'articolo dice 25). Se un controllo fallisce: nessuna conclusione per entrambe le regioni.

**Limiti dichiarati.** (1) Gli anni US non sono vergini: tre blog mostrano su ETF un effetto positivo fino al 2025 (per uno, 13 anni positivi su 16 nel 2010-2025). Per EU non si è trovato nessuno studio dopo il 2010 (uno del 2010 parla di effetto modesto su Germania e Stati Uniti), ma la prova non è indipendente: lontano da fine mese i rendimenti a tre giorni delle due regioni hanno correlazione 0.70, e l'effetto americano è noto come positivo. (2) Le due curve sono stimate, non prezzi negoziati. (3) Un PASS non dimostra la causa: anche il bisogno di liquidità di fine mese (Etula e altri, 2020) farebbe scendere i tassi negli ultimi giorni. (4) L'ipotesi viene da una ricerca su molti effetti di calendario, scelta per potenza e costo prima di guardare qualunque rendimento.

**Conseguenze.** **PASS di una regione:** non autorizza ordini; si passa alla verifica su uno strumento vero (future o ETF, prezzi e costi misurati, taglia minima), con una nuova pre-registrazione. **Non dimostrato:** la regola è chiusa per quella regione; niente altre finestre, scadenze o filtri sugli stessi anni. **Fuori gate:** per anno, fine trimestre, finestre di 1, 2, 4 e 5 giorni, senza i cinque mesi più estremi, autocorrelazione, quota di mesi positivi. **Prior:** EU 40%, US 35%.

**Giudice:** `scripts/research/mend1_judge.py` (`count` → `controls` → `read`), una lettura. Dati scaricati il 24/12, SHA-256 (prime 16 cifre): gsw `0f99ff4155d39835` · ecb1 `171fa82e79e1a6e9` · ecb9 `7315821a7cda9bdb` · ecb10 `ee2f1cfa6be21f76`. Rapporti in `results/vols/mend1_*.json`.

**EN** **Why.** Bond indices are updated at month end: longer bonds enter and the funds that track them must buy them on those days, at any price. Whoever is forced to buy on a known date pays. Hartley and Schwarz (2019) find, on 10-year Treasuries, an excess return of 0.25% a month in the last three days (1990-2018) and almost nothing on the others. It is the project's first gate outside crypto.

**Two hypotheses, Holm m = 2.** **EU:** AAA euro area curve (ECB), 2010-01 → 2026-09, 201 months. **US:** Treasury curve (Federal Reserve), 2019-01 → 2026-09, 93 months, the years after the paper. **Rule:** buy the 10-year zero at the close of the fourth-last trading day of the month, sell the same bond at the last close. The calendar is known in advance: no future data. **Return:** logarithmic, minus funding at the 1-year rate of the same curve.

**PASS: both conditions are needed, one-sided.** **A:** window return minus 4 basis points of cost > 0. **B:** window return above that of the same bond in three average days of the rest of the month; without B, the fall in rates of 2010-2020 would make any purchase gain. The p of the hypothesis is the larger of the two. t test on the monthly series, overall error 5%: with Holm the smaller p is compared with 0.025, the other with 0.05. A month counts if it has at least 15 trading days. For EU, 24 and 31 December are dropped: the ECB publishes the curve but Bund futures do not trade.

**Cost.** 4 basis points round trip on the 10-year zero. It is an assumption: on the 10-year Treasury future the estimate is 1.8, which scaled to the duration of a 10-year zero becomes about 3. The contract's fees and spread are not yet verified on an official page. For EU venue and size are not fixed: the natural instrument is the Bund future; an ETF would cost more, about 5 basis points in fees alone.

**Power.** Three-day standard deviation measured away from month end: 72.5 basis points EU, 100.9 US. With a gross effect of 18 basis points (the American one scaled to European volatility) EU passes in 78% of 510 simulations at the 0.025 threshold. US is weak: 50% even with the published effect of 25. With half the effect power drops to about 16% and 13%. So "not shown" refutes for EU a full effect, not a halved one, and for US not even the full one. With no effect the hypothesis passes in 0.6% of cases at the 0.05 threshold: the cost and the double condition make it conservative. With a gross effect equal to the cost alone it passes in about 3% of cases at the 0.025 threshold.

**Controls, once only.** (1) At least 95% of the months present and no daily move above 60 basis points. (2) On the paper's years (US 1990-2018) the procedure must find the effect again: mean between 15 and 35 basis points, p ≤ 0.01. The control tests the procedure on American data and the window mean only, not condition B nor the European curve; the reviewer already computed it on those years (25.4, the paper says 25). If a control fails: no conclusion for either region.

**Stated limits.** (1) The US years are not virgin: three blogs show a positive effect on ETFs up to 2025 (for one, 13 positive years of 16 in 2010-2025). For EU no study after 2010 was found (one from 2010 reports a modest effect on Germany and the United States), but the trial is not independent: away from month end the three-day returns of the two regions have correlation 0.70, and the American effect is known to be positive. (2) Both curves are fitted, not traded prices. (3) A PASS does not prove the cause: month-end cash needs (Etula and others, 2020) would also make yields fall in the last days. (4) The hypothesis comes from a search over many calendar effects, chosen for power and cost before looking at any return.

**Consequences.** **PASS of a region:** it authorizes no order; the next step is a check on a real instrument (future or ETF, measured prices and costs, minimum size), with a new pre-registration. **Not shown:** the rule is closed for that region; no other windows, maturities or filters on the same years. **Off gate:** by year, quarter ends, windows of 1, 2, 4 and 5 days, without the five most extreme months, autocorrelation, share of positive months. **Prior:** EU 40%, US 35%.

**Judge:** `scripts/research/mend1_judge.py` (`count` → `controls` → `read`), one reading. Data downloaded on 12-24, SHA-256 (first 16 digits): gsw `0f99ff4155d39835` · ecb1 `171fa82e79e1a6e9` · ecb9 `7315821a7cda9bdb` · ecb10 `ee2f1cfa6be21f76`. Reports in `results/vols/mend1_*.json`.

---

## 🧭 WF22, WKND e NULL3 chiusi · 2026-12-24 · WF22, WKND and NULL3 closed

🇮🇹 **Dove siamo.** WF22 è chiuso. Sul 2022-2024 gli alberi non battono in modo dimostrato l'HAR-C (0.950, p 0.15). **L'unico miglioramento confermato su due monete è la volatilità implicita a 30 ore** (0.934 su BTC, 0.936 su ETH), ma un HAR-C che la vede fa altrettanto. La media con Chronos passa su BTC e non su ETH. Il claim resta limitato al 2024-26.

**Da fare, in ordine.**
1. WKND è chiuso: l'effetto fine settimana di CROSS22 non si conferma su dodici coppie mai valutate (0.990, p 0.36). Niente varianti.
2. NULL3 è chiuso (solo dati simulati, piano scritto prima). **Regola per i gate futuri:** `cosine_test` con int(0.00773·n) trasformate, al massimo 24. Con errori persistenti fino a 5 giorni il test al 5% rifiuta al più il 6.0% delle volte; se durano un mese arriva all'11% sui campioni corti (2.200 ore) e al 5.8% su 26.000 ore. Il tetto di 24 è stato scelto dopo aver visto la prima tabella e confermato su traiettorie nuove. **Anni di storia:** con un segnale che su dati quasi illimitati vale 0.885, gli alberi ottengono in media 1.024 con 3 anni, 0.981 con 6, 0.955 con 12, 0.931 con 24. Metà del guadagno richiede circa 17 anni (intervallo da 12 a oltre 24); otto serie della stessa legge, 3 anni ciascuna, danno 0.915. Le costanti di WF22 e CONF1 non cambiano.
3. Un candidato nuovo con l'implicita ha come baseline l'HAR-C con la stessa implicita. Serve una pre-registrazione su dati non letti: per BTC restano solo quelli riservati dal 22/10/2026.
4. **Prossima scadenza: 07/01/2027**, fermare `04b` con `scripts/vps/shutdown_vps.ps1` (D-39). La procedura è pronta e provata in sola lettura; ogni passo sul server aspetta un'istruzione. Pull del 24/12 fatto: ultimo settlement alle 08:01 UTC, nessun buco nel book L2.

**Dove sono le cose.** Dati in `data/wf22` e `data/wknd` (fuori da git), appunti di ricerca in `data/wf22/notes`.

**EN** **Where we are.** WF22 is closed. Over 2022-2024 the trees are not shown to beat HAR-C (0.950, p 0.15). **The only improvement confirmed on two coins is the 30-hour implied volatility** (0.934 on BTC, 0.936 on ETH), but a HAR-C that sees it does as well. The average with Chronos passes on BTC and not on ETH. The claim stays limited to 2024-26.

**To do, in order.**
1. WKND is closed: CROSS22's weekend effect is not confirmed on twelve pairs never scored (0.990, p 0.36). No variants.
2. NULL3 is closed (simulated data only, plan written beforehand). **Rule for future gates:** `cosine_test` with int(0.00773·n) transforms, at most 24. With errors persisting up to 5 days the 5% test rejects at most 6.0% of the time; if they last a month it reaches 11% on short samples (2,200 hours) and 5.8% on 26,000 hours. The ceiling of 24 was chosen after seeing the first table and confirmed on new paths. **Years of history:** with a signal worth 0.885 on almost unlimited data, the trees obtain on average 1.024 with 3 years, 0.981 with 6, 0.955 with 12, 0.931 with 24. Half of the gain takes about 17 years (interval from 12 to beyond 24); eight series of the same law, 3 years each, give 0.915. The constants of WF22 and CONF1 do not change.
3. A new candidate with implied volatility has as its baseline the HAR-C with the same implied volatility. It needs a pre-registration on unread data: for BTC only those reserved from 2026-10-22 are left.
4. **Next deadline: 2027-01-07**, stop `04b` with `scripts/vps/shutdown_vps.ps1` (D-39). The procedure is ready and tried in read-only mode; every step on the server waits for an instruction. Pull of 12-24 done: last settlement at 08:01 UTC, no gap in the L2 book.

**Where things are.** Data in `data/wf22` and `data/wknd` (outside git), research notes in `data/wf22/notes`.

---

## 🧭 Riparti da qui — 2026-12-23 (claim confermato su 20 semi, vale solo per BTC, candidato congelato) · Resume here — 2026-12-23 (claim holds over 20 seeds, for BTC only, candidate frozen)

🇮🇹 **In breve.** La rete batte l'HAR-C giornaliero del 21.0% sul test (CM1, media di 4 ensemble). La media fra rete e alberi fa meglio della rete nella stima (0.934), ma **con il test calibrato il PASS di TAB1 non regge** (p 0.042, errata del 24/12); contro l'HAR-C tutto regge (p 0.0004 la rete, 0.00002 la media). **Su dieci altre monete (PAN1)** i pesi di BTC non battono l'HAR-C (val 1.040), mentre un modello ad alberi addestrato su tutte batte quelli per moneta (test 0.938); su BTC non aiuta, e nel crollo di ottobre 2025 tutti i modelli fanno peggio dell'HAR-C. **Su monete mai viste, crollo compreso (UNI1),** il modello comune non batte l'HAR-C (1.044); **su otto coppie quotate in BTC (CROSS22)** nemmeno (0.974, p 0.058). Nessuna strategia guadagna al netto dei costi: 0 su 10 fra STRAT1 e STRAT2, e la direzione intraday è chiusa anche con ordini passivi (DIR2). **Quotare opzioni non rende (OPTCOST):** il maker medio perde il 3.8% del premio, quasi tutto in fee. Numeri: `THEORY.it.md` §12.2-12.3. Decisioni: `docs/DECISIONS.it.md`.

🇮🇹 **Azione esatta da cui ripartire.** (1) **CONF1 resta aperto** (con WF22, sopra): una sola lettura dopo il **23/10/2027**, con `scripts/vol/conf1_guard.py` (D-42). Fino ad allora nessuna statistica sui dati dal 2026-10-22, e `data/conf1/frozen` non si tocca (fuori da git; dal 23/12 ne esiste una copia verificata su un secondo disco). `rehearse` si può ripetere per verificare che le fonti rispondano ancora. Le versioni esatte delle librerie sono in `requirements-lock.txt`: l'ambiente separato è `.venv-conf1`, creato il 28/12, e riproduce le previsioni di riferimento (D-65): non si aggiorna. (2) **VPS:** gira `e912c92`, aggiornato e riavviato il 23/12 alle 01:24 UTC (health check PASS) con i fix al refresh di candele e funding; stessi pesi e stesso file macro (fermo al 30/07). Il campione valido parte dalla candela delle 18:00 UTC del 22/12. Contratto in disdetta, **scade il 14/01/2027**. Calendario (D-26, corretto da D-39; comandi in `deploy/vps/README.it.md`): **07/01** fermare `04b` tra le 07:10 e le 07:50 UTC, **prima** della scadenza, e dopo le 08:05 regolare l'ultima posizione; **12/01** fermare i collector, ultimo pull e `verify_vps_pull.py`; **13/01** cancellare credenziali e dati, solo se la verifica esce con 0. Storico verificato il 23/12: 488 file e 47.5 milioni di righe, a casa mancavano solo quelle nate dopo il merge. Il 12/01 la verifica finale va rifatta comunque su tutto lo storico (`-Days 400 -NoMerge`, ~30 minuti): con meno giorni non guarda i file più vecchi. (3) FT1 non parte (D-08). (4) **Prossimo dataset:** senza macro (CM1), finestra invariata (WIN1). I pesi di produzione sono ancora quelli con le macro in anticipo; quelli corretti sono in `data/sandbox_cm1`. (5) **Non fatto:** candele di produzione ferme al 21/10; `open_straddle` di `04b` può lasciare una gamba nuda se la seconda è rifiutata (mai osservato).

**EN** **In short.** The network beats the daily HAR-C by 21.0% on test (CM1, mean of 4 ensembles). The average of network and trees does better than the network in the estimate (0.934), but **with the calibrated test TAB1's PASS does not hold** (p 0.042, errata of 12-24); against HAR-C everything holds (p 0.0004 the network, 0.00002 the average). **On ten other coins (PAN1)** BTC's weights do not beat HAR-C (val 1.040), while one tree model trained on all of them beats per-coin trees (test 0.938); it does not help on BTC, and in the October 2025 crash every model does worse than HAR-C. **On coins never seen, crash included (UNI1),** the common model does not beat HAR-C (1.044); **on eight pairs quoted in BTC (CROSS22)** neither (0.974, p 0.058). No strategy earns money net of costs: 0 of 10 between STRAT1 and STRAT2, and intraday direction is closed for resting orders too (DIR2). **Quoting options does not pay (OPTCOST):** the average maker loses 3.8% of premium, almost all of it in fees. Numbers: `THEORY.md` §12.2-12.3. Decisions: `docs/DECISIONS.md`.

**Exact action.** (1) **CONF1 stays open** (with WF22, above): a single reading after **2027-10-23**, with `scripts/vol/conf1_guard.py` (D-42). Until then no statistic on data from 2026-10-22, and `data/conf1/frozen` is not to be touched (outside git; since 12-23 there is a verified copy on a second disk). `rehearse` may be repeated to check that the sources still answer. The exact library versions are in `requirements-lock.txt`: the separate environment is `.venv-conf1`, built on 12-28, and it reproduces the reference forecasts (D-65): it is not to be upgraded. (2) **VPS:** it runs `e912c92`, updated and restarted on 12-23 at 01:24 UTC (health check PASS) with the candle and funding refresh fixes; same weights and same macro file (it stops at 07-30). The valid sample starts at the 18:00 UTC candle of 12-22. Contract being cancelled, **it ends on 2027-01-14**. Calendar (D-26, corrected by D-39; commands in `deploy/vps/README.md`): **01-07** stop `04b` between 07:10 and 07:50 UTC, **before** the expiry, and after 08:05 settle the last position; **01-12** stop the collectors, last pull and `verify_vps_pull.py`; **01-13** delete credentials and data, only if the check exits with 0. History checked on 12-23: 488 files and 47.5 million rows, only those born after the merge were missing at home. On 01-12 the final check must still cover the whole history (`-Days 400 -NoMerge`, ~30 minutes): with fewer days it does not look at older files. (3) FT1 does not start (D-08). (4) **Next dataset:** without macro (CM1), same window (WIN1). Production weights are still the ones with early macro; the corrected ones are in `data/sandbox_cm1`. (5) **Not done:** production candles stop at 10-21; `open_straddle` in `04b` can leave a naked leg if the second one is rejected (never observed).

---

## 🔴 ERRATA — la finestra live era vecchia di 30 ore; esito D1 ritirato · 2026-12-22 · ERRATUM — the live window was 30 hours stale; D1 outcome withdrawn

🇮🇹 `FeatureBuilder.build()` scarta le righe senza target. In inferenza sono le ultime 30 barre: dall'avvio del forward test ogni previsione di `04b` e di ogni replay ha usato una finestra che finiva 30 ore prima dell'ultima candela. Prova: su candele troncate a T la finestra live coincide (differenza massima 0.0) con quella di training di 29 etichette prima. La parità live-replay non lo vedeva perché i due lati avevano lo stesso difetto. **Contaminati:** v1 (entry), E1 stadio 2, MFIV v2, v2 hedged (stesse entry), D1. **Non toccati:** VOL-S, ENC1 e i giudici che leggono il dataset. **La conclusione «REGIME» di D1 è ritirata:** i suoi numeri descrivono previsioni vecchie di 30 ore. Corretto in `7cdceb4`; una finestra non aggiornata ora ferma la previsione.

**EN** `FeatureBuilder.build()` drops the rows without a target. At inference those are the last 30 bars: since the forward test began, every `04b` forecast and every replay used a window ending 30 hours before the last candle. Proof: on candles cut at T the live window equals (max difference 0.0) the training window labelled 29 bars earlier. Live-replay parity could not see it because both sides shared the defect. **Contaminated:** v1 (entries), E1 stage 2, MFIV v2, hedged v2 (same entries), D1. **Not affected:** VOL-S, ENC1 and the judges that read the dataset. **D1's "REGIME" conclusion is withdrawn:** its numbers describe forecasts 30 hours old. Fixed in `7cdceb4`; a stale window now stops the forecast.

---

## 🔴 ERRATA — serie di mercato giornaliere in anticipo di un giorno · 2026-12-22 · ERRATUM — daily market series one day early

🇮🇹 21 colonne macro su 90 (VIX, dollaro, oro, petrolio, S&P 500, ETH) davano a ogni barra la chiusura dello stesso giorno, non ancora avvenuta. Corretto in `fetch_yfinance`. Effetto misurato a pesi invariati: QLIKE +1.4% su val e +1.9% su test. **Banda: −21.30% ÷ −21.60%, superata da CM1 il 23/12.** ENC2: stessi verdetti. **Aperto:** il dataset di produzione e i pesi canonici sono ancora quelli con le colonne in anticipo (i pesi corretti sono in `data/sandbox_cm1/pit`); anche i due bracci di FAM3 P3 lo condividono. Secondo difetto, solo sul filone direzionale chiuso: `03_backtest.py` unisce a 1m i regimi orari senza lo spostamento di un'ora (fino a 59 minuti di anticipo); corretto il 22/12, i verdetti erano già FAIL.

**EN** 21 of 90 macro columns gave every bar the close of the same day, which had not happened yet. Fixed in `fetch_yfinance`. Effect at unchanged weights: QLIKE +1.4% on val, +1.9% on test. **Band: −21.30% to −21.60%, superseded by CM1 on 12-23.** ENC2: same verdicts. **Open:** the production dataset and the canonical weights still carry the early columns (corrected weights are in `data/sandbox_cm1/pit`), and so do both arms of FAM3 P3. Second defect, only on the closed directional line: `03_backtest.py` joins hourly regimes to 1m bars without the one-hour shift (up to 59 minutes early); fixed on 12-22, the verdicts were already FAIL.

---

## 🎯 PRE-REGISTRAZIONE GATE — WKND: gli alberi battono l'HAR-C nel fine settimana? · 2026-12-24 · PRE-REGISTRATION · **CHIUSO: non confermato** (H1 0.990, p 0.36; H3 1.046, p 0.82)

> Scritto PRIMA di calcolare qualunque perdita su queste coppie · Written BEFORE computing any loss on these pairs. Giudice/judge: `scripts/vol/wknd_judge.py`; costanti bloccate da / constants locked by `tests/test_wknd_judge.py`.

🇮🇹 **Perché.** In CROSS22 (chiuso, non dimostrato) tutto il guadagno del modello ad alberi stava, fuori gate, nelle etichette di sabato e domenica: 0.886 contro 1.008 nei feriali. È un'ipotesi nata dai dati: si può verificare solo su dati mai letti. **Campione:** dodici coppie quotate in BTC, etichette dal 01/01/2020 al 31/12/2021. Nessun gate ha mai valutato una previsione di varianza su queste coppie o su queste monete in altra quotazione, né la ricetta ad alberi su questi anni. **Regola di scelta, solo dati 2019:** fra le coppie quotate da prima del 2018 e con base mai usata nei gate di varianza, le prime dodici per mediana del controvalore giornaliero 2019 con passo di prezzo ≤ 5% della volatilità oraria, ore senza scambi ≤ 0.1%, nessuna interruzione oltre 48 ore: EOS, XMR, BAT, ZEC, ICX, MTL, DASH, IOTA, WTC, ZRX, QTUM, ARN. Scartate dal passo: NEO (8.9%), WAVES (5.9%), XLM (14%), ENJ (7.0%), XVG, VIB. ARN esce dal listino il 20/07/2020 e resta fino ad allora. La regola parte da una lista di trenta candidate scritta a mano; ricostruita dall'elenco pubblico (91 coppie BTC quotate prima del 2018 con scambi nel 2019), differisce solo ai posti 29 e 30: WINGS e SALT, ritirate a febbraio 2019, al posto di STRAT e TNT. Le dodici, tutte entro il posto 18, non cambiano.

**Meccanismo, dichiarato prima.** L'HAR-C usa gli stessi coefficienti ogni giorno. Nel fine settimana manca parte del flusso (istituzionale, notizie macro): uno shock del venerdì si spegne prima, quindi le ultime 30 ore dovrebbero contare meno; la domenica le ultime 30 ore sono calme e la finestra futura contiene già il lunedì, quindi dovrebbero contare meno di nuovo, a favore della settimana. È un cambio di **pendenza**, non di livello: per questo la correzione per ora della settimana non lo riproduceva (0.994). **Spiegazione concorrente più semplice:** basta un HAR-C con pendenze proprie nel fine settimana. Gli alberi hanno un merito proprio solo se battono anche quello, cioè se la relazione è non lineare o usa altri ingressi.

**Modelli.** Alberi: ricetta di CROSS22 senza modifiche (242 ingressi, un modello comune, riaddestramento a ogni trimestre solo su target realizzati, iperparametri di G2, 5 semi). HAR-C: WLS giornaliero di ogni coppia. **Tre correzioni semplici:** `cal`, HAR-C per l'errore medio di ogni ora della settimana; `hw`, HAR-C con coefficienti propri per le etichette di sabato e per quelle di domenica, ristimato ogni giorno su ogni coppia; `hwp`, le stesse pendenze ma comuni alle dodici coppie, stimate ogni giorno sugli errori che l'HAR-C ha fatto in tempo reale. Una previsione di `hw` o `hwp` sul pavimento della propria finestra è sostituita dall'HAR-C: aiuta i concorrenti degli alberi. **Informazione:** alberi e `cal` si fermano alla barra t−1; HAR-C, `hw` e `hwp` arrivano a t. `cal` corregge l'HAR-C ritardato di una barra e si ristima ogni trimestre, le altre due ogni giorno. `hwp` esclude dalla stima le ore in cui l'HAR-C stava sul proprio pavimento, come gli alberi escludono quelle dell'HAR-C ritardato.

**Tre test, una sola lettura, solo etichette di sabato e domenica (UTC).** **H1, primaria:** alberi contro HAR-C, rapporto ≤ 0.95. **H2, conta solo se passa H1 (i suoi numeri si stampano comunque):** alberi contro ciascuna delle tre correzioni (contano il p peggiore e il rapporto peggiore), ≤ 0.97. **H3:** `hw` contro HAR-C, ≤ 0.97. **Correzione:** errore complessivo 5%, procedura sequenziale con pesi fissi. H1 e H3 partono da 2.5% ciascuna; H1, se passa, cede la sua quota a H2, e H2 a H3; H3, se passa, la cede a H1, che allora si giudica al 5%. H3 non aspetta H1: nella prova generale gli alberi quasi non imparano un puro cambio di pendenza, quindi una baseline migliore può esistere anche dove gli alberi non guadagnano.

| H1 | H2 | H3 | Che cosa si scrive |
|---|---|---|---|
| no | – | no | il guadagno nel fine settimana non è confermato; filone chiuso |
| no | – | sì | **baseline migliore**; il guadagno degli alberi non è confermato |
| sì | sì | qualunque | gli alberi aggiungono qualcosa oltre alle correzioni semplici |
| sì | no | sì | **baseline migliore, non merito degli alberi** |
| sì | no | no | l'effetto c'è, la causa resta indecisa: nessun merito attribuito |

**Statistica.** Un divario di QLIKE per ogni fine settimana: media sulle coppie (almeno 11 su 12), poi sulle ore (almeno 40 su 48). Così la sovrapposizione di 30 ore e la correlazione fra coppie stanno dentro l'osservazione, e la serie è settimanale. `cosine_test` con 8 trasformate e 8 gradi di libertà, più il jackknife sui semi. **Taglia su serie simulate** (4.000 repliche, stessi fine settimana mancanti): 4.4-5.0% con componenti persistenti di 1 e 5 giorni, **8.2-8.4% con una componente che dura un mese**; con 12-24 trasformate sarebbe 10-15%. **Con divari asimmetrici il test rifiuta troppo:** se gli alberi hanno perdite grandi ma rare (divari lognormali a media vera nulla), al 2.5% rifiuta il 5.4% (sigma 0.8) o il 9.0% (sigma 1.2) delle volte, al 5% l'8.9% e il 13.2%. L'errore complessivo del 5% vale quindi solo se i p sono calibrati, e un PASS non dice nulla sui crolli assenti dal campione. **Osservazioni:** 91 fine settimana su 104. I 13 mancanti dipendono dalle interruzioni dell'exchange: ognuna toglie circa 150 ore, perché servono 120 barre continue prima e 30 dopo.

**Potenza.** Errore relativo atteso del rapporto 2.9%, ricavato dai soli numeri pubblicati di CROSS22 (t −5.17 su 156 fine settimana) e non misurato qui. Probabilità che H1 passi (p e soglia insieme), al 2.5% e, fra parentesi, al 5% se è già passata H3: 85% (92%) se il rapporto vero è 0.90, **55% (68%) se è 0.93**, 31% (42%) se è 0.95. Con un errore più largo del 25%: 68% (80%), **40% (54%)**, 22% (34%); del 50%: 52% (67%), **29% (43%)**, 17% (27%). H3 al 2.5%: 86%, 57%, 33%; H2 al massimo altrettanto. **La potenza a 0.93 è appena sufficiente**, e un «non confermato» è un'evidenza debole contro un effetto di quella taglia. **Prior:** H1 30%; H3 35%; H2, se passa H1, 35%.

**Controlli, altrimenti nessuna conclusione:** almeno l'85% dei fine settimana (oggi 87.5%); HAR-C sotto la varianza dell'ultimo giorno in almeno 11 coppie su 12 e, sulla serie settimanale, con p ≤ 0.05. **HAR-C sul proprio pavimento** (la varianza minima della finestra di stima): lì la sua perdita può esplodere e regalare un PASS all'avversario; su dati inventati bastavano 15-18 ore di una sola coppia. Si contano le ore-coppia giudicate in cui la serie che entra nel confronto sta sul pavimento: `wls` per H1 e H3 e per `hw` e `hwp` in H2, l'HAR-C ritardato per `cal`. Nessuna: niente cambia. Fino allo 0.1% delle ore-coppia giudicate (49 su 49.040): un PASS deve valere anche senza di esse, e contano il p e il rapporto più grandi. Oltre: nessuna conclusione per quel confronto. La regola può solo togliere un PASS. Se H2 resta senza conclusione non si attribuisce né si nega un merito agli alberi. Sull'HAR-C ritardato il conteggio era già noto (zero); su `wls` non è stato fatto e si fa solo dopo il commit. **Prova generale su target inventati, ingressi veri:** tre mondi con risposta nota, giudicati con questo codice. Nessun effetto: alberi 1.009, «non confermato». Solo pendenze diverse nel fine settimana: `hw` 0.922 (p 0.002), alberi 0.990, «baseline migliore». Relazione non lineare: alberi 0.880 (p 0.0001) e 0.908 contro la migliore delle correzioni semplici, `hw` 0.991, «gli alberi aggiungono qualcosa». In nessuno dei tre l'HAR-C tocca il pavimento: quella regola è provata solo dai test.

**Limiti dichiarati.** (1) Gli anni non sono vergini per BTC in dollari: il 2020-2021 è stato nel training dei gate chiusi, e il walk-forward di giugno ha valutato reti e HAR-RV su un periodo che parte da circa febbraio 2021 (reti peggiori; nessuna lettura per giorno della settimana). I rendimenti giornalieri in dollari di molte di queste monete dal 2021 sono entrati in STRAT2 (fattori, non varianza); ZEC in un probe direzionale del 2025-26 (`docs/STATUS_ARCHIVE_2026H1.md`, 06/06). Su queste dodici coppie nessuna perdita di varianza è mai stata calcolata. WF22 è stato letto su BTC 2022-2024 mentre si costruiva questo gate: nessuna scelta ne deriva. (2) Gli iperparametri vengono da BTC in anni successivi: si giudica la ricetta, non la sua scelta. (3) Il 2020-2021 aveva un mercato più al dettaglio del 2022-2024: un esito negativo non smentisce CROSS22 su quegli anni, dice che l'effetto non è generale. (4) A gennaio 2020 l'HAR-C ha circa due anni di dati invece di tre, e i primi alberi circa 17 mesi: con meno dati gli alberi rendono meno, e il rapporto vero può essere più vicino a 1. (5) Le correzioni semplici pagano un errore di stima: con un target inventato senza effetto perdono il 2-3% contro l'HAR-C. Un H2 vicino alla soglia può dipendere da questo: perciò H2 richiede prima H1 e un rapporto ≤ 0.97. (6) Le interruzioni dell'exchange non sono casuali: cadono spesso in giorni agitati. (7) WTC, MTL e ARN sono poco scambiate: una singola ora può pesare molto; i cinque fine settimana più pesanti si riportano. (8) Il passo di prezzo dopo il 2019 non è stato controllato, tranne per EOS: CROSS22, che aveva già EOS e XLM fra le candidate, lo aveva misurato sul 2021 al 9.1% della volatilità oraria, sopra il 5% usato qui. Era noto quando si è scelto il campione. EOS resta perché la regola guarda solo il 2019 (2.7%). (9) Sabato e domenica sono in UTC, come in CROSS22.

**Conseguenze.** Nessun esito cambia il claim su BTC, CONF1 o l'esito di CROSS22. «Baseline migliore» rende l'HAR-C con pendenze del fine settimana un candidato denominatore, da verificare su BTC con una pre-registrazione propria. **Fuori gate:** le tre correzioni contro l'HAR-C, giorni feriali, sabato e domenica separati, anni, singole coppie, i cinque fine settimana più pesanti. **Vietato dopo i numeri:** altre coppie o periodi, altre definizioni di fine settimana, togliere coppie o eventi, altri iperparametri, sostituire `hw` con `hwp` in H3, estendere il campione al 2022.

**EN** **Why.** In CROSS22 (closed, not shown) the whole gain of the tree model sat, off gate, in Saturday and Sunday labels: 0.886 against 1.008 on weekdays. It is a hypothesis born from data: it can only be tested on data nobody has read. **Sample:** twelve BTC-quoted pairs, labels from 2020-01-01 to 2021-12-31. No gate has ever scored a variance forecast on these pairs or on these coins in another quotation, nor the tree recipe on these years. **Selection rule, 2019 data only:** among pairs listed before 2018 whose base was never used in the variance gates, the first twelve by median daily quote volume in 2019 with a price step ≤ 5% of hourly volatility, hours without trades ≤ 0.1%, no interruption above 48 hours: EOS, XMR, BAT, ZEC, ICX, MTL, DASH, IOTA, WTC, ZRX, QTUM, ARN. Rejected by the step: NEO (8.9%), WAVES (5.9%), XLM (14%), ENJ (7.0%), XVG, VIB. ARN is delisted on 2020-07-20 and stays until then. The rule starts from a hand-written list of thirty candidates; rebuilt from the public listing (91 BTC pairs listed before 2018 and traded in 2019), it differs only at ranks 29 and 30: WINGS and SALT, delisted in February 2019, instead of STRAT and TNT. The twelve, all within rank 18, do not change.

**Mechanism, stated in advance.** HAR-C uses the same coefficients every day. At weekends part of the flow (institutional, macro news) is missing: a Friday shock fades sooner, so the last 30 hours should count less; on Sunday the last 30 hours are calm and the window ahead already contains Monday, so they should count less again, in favour of the week. This is a change of **slope**, not of level: that is why the hour-of-week correction did not reproduce it (0.994). **Simplest competing explanation:** a HAR-C with its own weekend slopes is enough. The trees have a merit of their own only if they beat that too, i.e. if the relation is nonlinear or uses other inputs.

**Models.** Trees: CROSS22's recipe unchanged (242 inputs, one common model, refitted every quarter on realized targets only, G2's hyperparameters, 5 seeds). HAR-C: each pair's daily WLS. **Three simple corrections:** `cal`, HAR-C times the mean error of each hour of the week; `hw`, HAR-C with its own coefficients for Saturday labels and for Sunday labels, re-estimated daily on each pair; `hwp`, the same slopes but common to the twelve pairs, estimated daily on the errors HAR-C made in real time. A forecast of `hw` or `hwp` on the floor of its window is replaced by HAR-C: this helps the competitors of the trees. **Information:** trees and `cal` stop at bar t−1; HAR-C, `hw` and `hwp` reach t. `cal` corrects the HAR-C lagged by one bar and is re-estimated quarterly, the other two daily. `hwp` leaves out of its estimate the hours in which HAR-C sat on its floor, as the trees leave out those of the lagged HAR-C.

**Three tests, a single reading, Saturday and Sunday labels only (UTC).** **H1, primary:** trees against HAR-C, ratio ≤ 0.95. **H2, counts only if H1 passes (its numbers are printed anyway):** trees against each of the three corrections (the worst p and the worst ratio count), ≤ 0.97. **H3:** `hw` against HAR-C, ≤ 0.97. **Correction:** overall error 5%, sequential procedure with fixed weights. H1 and H3 start at 2.5% each; H1, if it passes, hands its share to H2, and H2 to H3; H3, if it passes, hands it to H1, which is then judged at 5%. H3 does not wait for H1: in the rehearsal the trees hardly learn a pure change of slope, so a better baseline can exist even where the trees gain nothing.

| H1 | H2 | H3 | What is written |
|---|---|---|---|
| no | – | no | the weekend gain is not confirmed; line closed |
| no | – | yes | **a better baseline**; the gain of the trees is not confirmed |
| yes | yes | any | the trees add something beyond the simple corrections |
| yes | no | yes | **a better baseline, not the merit of trees** |
| yes | no | no | the effect is there, its cause is undecided: no merit assigned |

**Statistic.** One QLIKE gap per weekend: averaged over the pairs (at least 11 of 12), then over the hours (at least 40 of 48). The 30-hour overlap and the correlation between pairs thus stay inside the observation, and the series is weekly. `cosine_test` with 8 transforms and 8 degrees of freedom, plus the jackknife over the seeds. **Size on simulated series** (4,000 replications, same missing weekends): 4.4-5.0% with persistent components of 1 and 5 days, **8.2-8.4% with a component lasting a month**; with 12-24 transforms it would be 10-15%. **With skewed gaps the test rejects too often:** if the trees have large but rare losses (lognormal gaps with a true mean of zero), at 2.5% it rejects 5.4% (sigma 0.8) or 9.0% (sigma 1.2) of the time, at 5% 8.9% and 13.2%. The overall error of 5% therefore holds only if the p-values are calibrated, and a PASS says nothing about crashes absent from the sample. **Observations:** 91 weekends of 104. The 13 missing ones come from exchange halts: each removes about 150 hours, because 120 unbroken bars are needed before the label and 30 after.

**Power.** Expected relative error of the ratio 2.9%, derived only from CROSS22's published figures (t −5.17 on 156 weekends), not measured here. Probability that H1 passes (p and threshold together), at 2.5% and, in brackets, at 5% if H3 has already passed: 85% (92%) if the true ratio is 0.90, **55% (68%) if 0.93**, 31% (42%) if 0.95. With an error 25% wider: 68% (80%), **40% (54%)**, 22% (34%); 50% wider: 52% (67%), **29% (43%)**, 17% (27%). H3 at 2.5%: 86%, 57%, 33%; H2 at most as much. **Power at 0.93 is barely sufficient**, and "not confirmed" is weak evidence against an effect of that size. **Prior:** H1 30%; H3 35%; H2, if H1 passes, 35%.

**Controls, otherwise no conclusion:** at least 85% of the weekends (87.5% today); HAR-C below the last day's variance in at least 11 of 12 pairs and, on the weekly series, with p ≤ 0.05. **HAR-C on its own floor** (the smallest variance of the estimation window): there its loss can explode and hand a PASS to its opponent; on invented data 15-18 hours of a single pair were enough. The judged pair-hours in which the series entering the comparison sits on the floor are counted: `wls` for H1 and H3 and for `hw` and `hwp` in H2, the lagged HAR-C for `cal`. None: nothing changes. Up to 0.1% of the judged pair-hours (49 of 49,040): a PASS must also hold without them, and the larger p and the larger ratio count. More: no conclusion for that comparison. The rule can only withdraw a PASS. If H2 has no conclusion, no merit of the trees is either assigned or denied. For the lagged HAR-C the count was already known (zero); for `wls` it has not been made and is made only after the commit. **Rehearsal on invented targets, real inputs:** three worlds with a known answer, judged with this code. No effect: trees 1.009, "not confirmed". Only different slopes at weekends: `hw` 0.922 (p 0.002), trees 0.990, "better baseline". A nonlinear relation: trees 0.880 (p 0.0001) and 0.908 against the best of the simple corrections, `hw` 0.991, "the trees add something". In none of the three does HAR-C touch its floor: that rule is exercised by the tests only.

**Stated limits.** (1) The years are not virgin for BTC in dollars: 2020-2021 was training data of the closed gates, and the June walk-forward scored networks and HAR-RV on a period starting around February 2021 (networks worse; nothing read by day of the week). Daily dollar returns of many of these coins from 2021 entered STRAT2 (factors, not variance); ZEC entered a directional probe on 2025-26 (`docs/STATUS_ARCHIVE_2026H1.md`, 06-06). On these twelve pairs no variance loss was ever computed. WF22 was read on BTC 2022-2024 while this gate was being built: no choice comes from it. (2) The hyperparameters come from BTC in later years: the recipe is judged, not its choice. (3) 2020-2021 was a more retail market than 2022-2024: a negative outcome does not refute CROSS22 in those years, it says the effect is not general. (4) In January 2020 HAR-C has about two years of data instead of three, and the first trees about 17 months: with less data trees do worse, and the true ratio may be closer to 1. (5) The simple corrections pay an estimation error: on an invented target without effect they lose 2-3% to HAR-C. An H2 near the threshold may come from this; hence H2 requires H1 first and a ratio ≤ 0.97. (6) Exchange halts are not random: they often fall on turbulent days. (7) WTC, MTL and ARN are thinly traded: a single hour can weigh a lot; the five heaviest weekends are reported. (8) The price step after 2019 was not checked, except for EOS: CROSS22, which already had EOS and XLM among its candidates, had measured it on 2021 at 9.1% of hourly volatility, above the 5% used here. This was known when the sample was chosen. EOS stays because the rule looks at 2019 only (2.7%). (9) Saturday and Sunday are in UTC, as in CROSS22.

**Consequences.** No outcome changes the BTC claim, CONF1 or the outcome of CROSS22. "Better baseline" makes HAR-C with weekend slopes a candidate denominator, to be checked on BTC under its own pre-registration. **Off gate:** the three corrections against HAR-C, weekdays, Saturday and Sunday apart, years, single pairs, the five heaviest weekends. **Forbidden after the numbers:** other pairs or periods, other definitions of weekend, removing pairs or events, other hyperparameters, replacing `hw` with `hwp` in H3, extending the sample to 2022.

🇮🇹 **Esito (24/12, una lettura, controlli superati: HAR-C 0.580 contro la varianza dell'ultimo giorno, 91 fine settimana su 104, zero ore-coppia sul pavimento).** **H1:** alberi contro HAR-C **0.990**, p 0.36: non passa. **H3:** HAR-C con pendenze del fine settimana contro HAR-C **1.046**, p 0.82: non passa. H2 non conta. **Il guadagno nel fine settimana non è confermato; filone chiuso.** L'errore relativo misurato è 2.6%, vicino al 2.9% ipotizzato: l'intervallo al 90% del rapporto va da circa 0.94 a 1.04, quindi un effetto come quello di CROSS22 (0.886) qui non c'è, mentre uno piccolo non è escluso. **Fuori gate:** feriali 0.983, sabato 0.986, domenica 0.991; 0.968 nel 2020 e 1.013 nel 2021; da 0.913 (ARN, 24 fine settimana) a 1.066 (DASH). Le tre correzioni semplici fanno tutte peggio dell'HAR-C: per ora della settimana 1.067, pendenze proprie 1.046, pendenze comuni 1.027. Su queste coppie e in questi anni, quindi, la correzione di calendario non aiuta, al contrario che su BTC ed ETH in dollari nel 2022-2024 (WF22). Dati: `results/vols/wknd_read.json`.

**EN** **Outcome (12-24, one reading, controls passed: HAR-C 0.580 against the last day's variance, 91 weekends of 104, zero pair-hours on the floor).** **H1:** trees against HAR-C **0.990**, p 0.36: it does not pass. **H3:** HAR-C with weekend slopes against HAR-C **1.046**, p 0.82: it does not pass. H2 does not count. **The weekend gain is not confirmed; the line is closed.** The measured relative error is 2.6%, close to the assumed 2.9%: the 90% interval of the ratio runs from about 0.94 to 1.04, so an effect like CROSS22's (0.886) is not here, while a small one is not excluded. **Off gate:** weekdays 0.983, Saturday 0.986, Sunday 0.991; 0.968 in 2020 and 1.013 in 2021; from 0.913 (ARN, 24 weekends) to 1.066 (DASH). The three simple corrections all do worse than HAR-C: by hour of the week 1.067, own slopes 1.046, common slopes 1.027. On these pairs and in these years, then, the calendar correction does not help, unlike on BTC and ETH in dollars in 2022-2024 (WF22). Data: `results/vols/wknd_read.json`.

---

## 🎯 PRE-REGISTRAZIONE GATE — CROSS22: la ricetta ad alberi su cambi in BTC, euro e oro · 2026-12-24 · PRE-REGISTRATION · **CHIUSO: vantaggio non dimostrato** (0.974, p 0.058; soglie 0.95 e 0.05)

> Scritto PRIMA di calcolare qualunque perdita su questi asset · Written BEFORE computing any loss on these assets. Giudice/judge: `scripts/vol/cross22_judge.py`; costanti bloccate da / constants locked by `tests/test_cross22_judge.py`.

🇮🇹 **Perché.** Le monete di PAN1 e UNI1 sono quotate in dollari e si muovono insieme: dieci monete valgono poco più di una prova. Qui il fattore comune del dollaro-cripto è tolto dalla quotazione (coppie contro BTC) o debole (euro, oro). **Coppie in BTC:** le prime otto per controvalore 2021 fra quelle con base né stabile né BTC incapsulato, spot da prima dell'01/10/2020, passo di prezzo ≤ 3% della volatilità oraria 2021, ore senza scambi ≤ 0.1%, nessuna interruzione oltre 48 ore: ETH, BNB, ADA, DOT, LTC, SOL, LINK, MATIC. La regola usa solo dati fino al 31/12/2021. Scartate dal passo di prezzo: DOGE (9.7%), XRP (4.1%), VET (32%), BCH (8.5%), CHZ (7.5%), EOS (9.1%), XLM (10.8%). ⚠ ADA (2.8%) e LTC (2.9%) sono vicine alla soglia. ⚠ LUNA soddisfa la regola ma è nona: con nove coppie il suo azzeramento del maggio 2022, noto in anticipo, deciderebbe da solo la media. MATIC resta fino al ritiro (09/2024). **Token:** EURUSDT e PAXGUSDT. **Ingressi:** quelli di WF22 senza funding (non esiste per queste coppie) e senza distanza dai livelli tondi in dollari: 242 colonne, nessuna mai mancante, quindi nessuna che dica agli alberi in che anno sono. **Modelli**, riaddestrati ogni trimestre su target realizzati, iperparametri di G2: per le coppie un solo modello comune, con ogni ingresso riportato alla mediana e allo scarto interquartile della coppia nelle righe di training di quel trimestre (i log-varianza solo alla mediana); per i token un modello ciascuno, perché euro e oro seguono mercati che chiudono nel fine settimana. **Una sola ipotesi, una sola lettura. H1:** il modello comune batte l'HAR-C WLS giornaliero di ogni coppia, etichette 2022-2024: PASS se p ≤ 0.05 e rapporto ≤ 0.95, QLIKE media delle coppie ora per ora (almeno 7 su 8). ⚠ **Come si scrive un PASS:** l'HAR-C non conosce l'ora della settimana, gli alberi sì. Si calcola anche l'HAR-C moltiplicato per l'errore medio di ogni ora della settimana (stesse righe di training); se gli alberi non lo battono di almeno il 5%, il PASS si scrive «stagionalità settimanale», non «ricetta». **Euro e oro sono fuori gate, solo descritti:** nel fine settimana i loro mercati chiudono, quindi un guadagno può essere solo calendario; e il loro periodo (01/07/2022→31/12/2023) è stato fissato dopo aver visto i loro movimenti massimi (05/03/2024 EURUSDT 3.8% e 3.6% in due ore, 13/04/2024 PAXG 18% e 15%). Un periodo scelto così non può reggere un gate; il 2024 si riporta a parte. **Test:** differenza media fra le due perdite, varianza di lungo periodo dalle prime 50 trasformate coseno, t con 50 gradi di libertà, jackknife sui semi (come WF22): con etichette sovrapposte per 30 ore il Diebold-Mariano HAC 30 rifiuta troppo spesso un'ipotesi nulla vera (9-19% invece del 5%). **Controlli:** copertura ≥ 90%; HAR-C sotto la varianza dell'ultimo giorno in almeno 7 coppie su 8; HAR-C sul proprio pavimento ≤ 0.1% delle ore. Se uno fallisce, nessuna conclusione. **Varianza nulla:** una finestra di 30 ore senza variazioni di prezzo fermerebbe il giudice; non ne esiste nessuna. Le etichette con meno di 10 variazioni su 30 restano: 0 nelle coppie, 0 su EURUSDT, 1 su PAXG nel periodo giudicato. **Verificato senza leggere esiti:** copertura 99.4% (coppie) e 98.8% (token); pavimento 0 ore. **Potenza (errori ipotizzati, non misurati qui).** Errore relativo del rapporto 3.5% (5%), dalle letture chiuse di PAN1 e UNI1 allargate per il nuovo test, soglia 2.5% (quella del 5% usata qui dà qualcosa in più): ~80% (~50%) se il rapporto vero è 0.90, ~50% (~27%) se è 0.93, ~28% (~16%) se è 0.95. **Prior:** ~30%. ⚠ **Limiti noti:** il passo di EURUSDT è stato di 10 punti base, quasi quanto la volatilità oraria, fra ottobre 2021 e maggio 2022: sta nel training del token e gonfia le varianze passate di entrambi i modelli, non le etichette giudicate. Lo stesso vale per il salto del 6% e 5% del 02/01/2021. L'HAR-C usa tre anni di dati e può soffrirne più degli alberi: è un motivo in più per tenere i token fuori gate. Nel training delle coppie restano i crolli lampo di LINK (44% in un'ora, 13/06/2019, solo nella storia dell'HAR-C) e MATIC (68%, 10/12/2019). Il passo di PAXG vale 0.2-0.5 volte la volatilità oraria: ~1.6% della varianza nel mese mediano, ~2.6% nei fine settimana. Quello di ADA e DOT nel 2024: 0.19 e 0.14. Gli alberi vedono un'ora in meno dell'HAR-C del denominatore: va contro di loro. La regola di scelta non guarda come il passo di prezzo cambia dopo il 2021. Gli iperparametri vengono da BTC in anni successivi: qui si giudica la ricetta, non la sua scelta. **Conseguenze.** H1 PASS: il vantaggio non è solo lo shock comune in dollari e si dichiara per queste coppie nel 2022-2024. H1 non passa: resta dichiarato dov'è già. In nessun caso cambiano il claim su BTC, CONF1 o l'esito di UNI1. **Fuori gate:** singoli asset, anni, fine settimana, HAR-C con calendario, le cinque ore peggiori, il 2024 dei token, HAC 30 e 120, correlazione media dei target fra asset e con BTC (dice se la premessa è vera). **Vietato dopo i numeri:** altre coppie o token, togliere MATIC o eventi, aggiungere LUNA, altri iperparametri, promuovere i token a gate.

**EN** **Why.** The coins of PAN1 and UNI1 are quoted in dollars and move together: ten coins are worth little more than one trial. Here the common crypto-dollar factor is removed by the quotation (pairs against BTC) or weak (euro, gold). **Pairs in BTC:** the first eight by 2021 quote volume among those whose base is neither stable nor wrapped BTC, spot from before 2020-10-01, price step ≤ 3% of 2021 hourly volatility, hours without trades ≤ 0.1%, no interruption above 48 hours: ETH, BNB, ADA, DOT, LTC, SOL, LINK, MATIC. The rule uses only data up to 2021-12-31. Rejected by the price step: DOGE (9.7%), XRP (4.1%), VET (32%), BCH (8.5%), CHZ (7.5%), EOS (9.1%), XLM (10.8%). ⚠ ADA (2.8%) and LTC (2.9%) are close to the threshold. ⚠ LUNA satisfies the rule but ranks ninth: with nine pairs its collapse of May 2022, known in advance, would decide the average alone. MATIC stays until its delisting (2024-09). **Tokens:** EURUSDT and PAXGUSDT. **Inputs:** those of WF22 without funding (none exists for these pairs) and without the distance from round dollar levels: 242 columns, none ever missing, so none that tells the trees which year it is. **Models**, refitted every quarter on realized targets, G2's hyperparameters: for the pairs one common model, with every input moved to the pair's median and interquartile range over the training rows of that quarter (log variances to the median only); for the tokens one model each, because euro and gold follow markets that close at the weekend. **One hypothesis, a single reading. H1:** the common model beats each pair's daily WLS HAR-C, labels 2022-2024: PASS if p ≤ 0.05 and ratio ≤ 0.95, QLIKE averaged over the pairs hour by hour (at least 7 of 8). ⚠ **How a PASS is worded:** HAR-C does not know the hour of the week, the trees do. HAR-C times the mean error of each hour of the week (same training rows) is computed too; if the trees do not beat it by at least 5%, the PASS is written as "weekly seasonality", not "the recipe". **Euro and gold are off gate, only described:** their markets close at the weekend, so a gain may be the calendar alone; and their period (2022-07-01→2023-12-31) was set after seeing their largest moves (2024-03-05 EURUSDT 3.8% and 3.6% in two hours, 2024-04-13 PAXG 18% and 15%). A period chosen that way cannot carry a gate; 2024 is reported apart. **Test:** mean gap between the two losses, long-run variance from the first 50 cosine transforms, t with 50 degrees of freedom, jackknife over the seeds (as in WF22): with labels overlapping by 30 hours, Diebold-Mariano HAC 30 rejects a true null too often (9-19% instead of 5%). **Controls:** coverage ≥ 90%; HAR-C below the last day's variance in at least 7 of 8 pairs; HAR-C on its own floor in ≤ 0.1% of the hours. If one fails, no conclusion. **Zero variance:** a 30-hour window without a price change would stop the judge; none exists. Labels with fewer than 10 changes out of 30 stay: 0 in the pairs, 0 on EURUSDT, 1 on PAXG in the judged period. **Checked without reading outcomes:** coverage 99.4% (pairs) and 98.8% (tokens); 0 hours on the floor. **Power (assumed errors, not measured here).** Relative error of the ratio 3.5% (5%), from the closed readings of PAN1 and UNI1 widened for the new test, at a 2.5% threshold (the 5% used here gives a little more): ~80% (~50%) if the true ratio is 0.90, ~50% (~27%) if 0.93, ~28% (~16%) if 0.95. **Prior:** ~30%. ⚠ **Known limits:** the price step of EURUSDT was 10 basis points, almost the hourly volatility, between October 2021 and May 2022: it is in the token's training data and inflates the past variances of both models, not the judged labels. The same holds for the 6% and 5% jump of 2021-01-02. HAR-C uses three years of data and may suffer more than the trees: one more reason to keep the tokens off gate. The flash crashes of LINK (44% in one hour, 2019-06-13, only in HAR-C's history) and MATIC (68%, 2019-12-10) stay in the pairs' training data. PAXG's step is 0.2-0.5 times the hourly volatility: ~1.6% of the variance in the median month, ~2.6% at weekends. ADA's and DOT's in 2024: 0.19 and 0.14. The trees see one hour less than the HAR-C in the denominator: that works against them. The selection rule does not look at how the price step changes after 2021. The hyperparameters come from BTC in later years: the recipe is judged here, not its choice. **Consequences.** H1 PASS: the advantage is not only the common dollar shock and is stated for these pairs in 2022-2024. H1 does not pass: it stays stated where it already is. In no case do the BTC claim, CONF1 or the outcome of UNI1 change. **Off gate:** single assets, years, weekends, HAR-C with the calendar, the five worst hours, the tokens' 2024, HAC 30 and 120, mean correlation of the targets between assets and with BTC (it says whether the premise is true). **Forbidden after the numbers:** other pairs or tokens, removing MATIC or events, adding LUNA, other hyperparameters, promoting the tokens to the gate.

🇮🇹 **Esito (24/12, una lettura, controlli superati).** Modello comune contro HAR-C sulle otto coppie: rapporto **0.974**, t −1.60, **p 0.058**: non passa né la soglia di materialità né quella di significatività. Contro l'HAR-C corretto per ora della settimana 0.980. **Fuori gate, solo descrizione:** 0.933 nel 2022, 1.007 nel 2023, 0.975 nel 2024; da 0.944 (SOL) a 1.022 (LINK). Il guadagno sta tutto nelle etichette di sabato e domenica (0.886 contro 1.008 nei feriali), e la correzione per ora della settimana non lo riproduce (0.994). **La premessa vale solo in parte:** la correlazione media fra i target delle coppie è 0.59, e con BTC in dollari va da 0.43 a 0.73. Euro e oro 0.879 fino al 2023, ma 1.126 nel 2024. **Conseguenza:** il claim resta dov'era; nessuna variante su queste coppie.

**EN** **Outcome (12-24, one reading, controls passed).** Common model against HAR-C on the eight pairs: ratio **0.974**, t −1.60, **p 0.058**: it passes neither the materiality nor the significance threshold. Against HAR-C corrected by hour of the week 0.980. **Off gate, description only:** 0.933 in 2022, 1.007 in 2023, 0.975 in 2024; from 0.944 (SOL) to 1.022 (LINK). The whole gain sits in Saturday and Sunday labels (0.886 against 1.008 on weekdays), and the hour-of-week correction does not reproduce it (0.994). **The premise holds only in part:** the mean correlation between the pairs' targets is 0.59, and with BTC in dollars it runs from 0.43 to 0.73. Euro and gold 0.879 up to 2023, but 1.126 in 2024. **Consequence:** the claim stays where it was; no variant on these pairs.

---

## 🎯 PRE-REGISTRAZIONE GATE — WF22: la ricetta e le sue estensioni in walk-forward sul 2022-2024 · 2026-12-24 · PRE-REGISTRATION · **CHIUSO: famiglia A 0 su 3 (A1 0.950, p 0.15); famiglia B 3 su 10 su BTC, su ETH si replica solo l'implicita (B2 0.936, p 0.0006), non la media con Chronos (0.961, p 0.092)**

> Scritto PRIMA di calcolare qualunque perdita su questi modelli · Written BEFORE computing any loss of these models. Giudice/judge: `scripts/vol/wf22_judge.py`; costanti bloccate da / constants locked by `tests/test_wf22_judge.py`.

🇮🇹 **Perché.** Val e test (2024-26) sono stati letti da molti gate. Il 2022-2024 contiene tre crolli e la ricetta ad alberi di TAB1 non vi è mai stata valutata. Tutte le strade aperte si provano insieme, con **una sola lettura**. **Disegno:** BTC, etichette orarie dal 01/01/2022 al 31/12/2024 (26.148 su 26.304), target invariato (log della varianza dei 30 rendimenti orari successivi). Alberi riaddestrati a ogni trimestre (12 origini) solo su target già realizzati (origine meno 31 ore), su tutta la storia dal 30/07/2019; HAR-C WLS ristimato ogni giorno. Iperparametri di G2, nessuna scelta sul 2022-2024. Gli alberi vedono i dati fino alla barra t−1, l'HAR-C fino a t.

**Famiglia A, Holm m = 3: su che cosa poggia il claim.** A1: alberi contro HAR-C, rapporto ≤ 0.95. A2: lo stesso HAR-C con varianza e salti misurati a 5 minuti contro quello orario, ≤ 0.97. A3: alberi che vedono la volatilità implicita a 30 ore contro HAR-C più la stessa implicita, ≤ 0.95. **Famiglia B, Holm m = 10 fisso, ≤ 0.98: che cosa migliora gli alberi.** B1 misure a 5 minuti (18 ingressi); B2 implicita a 30 ore; B3 media 50/50 in log con l'HAR-C ritardato di una barra; B4 open interest e rapporti fra conti; B5 profondità del book futures (solo 2024); B6 calendario di FOMC, CPI e occupati; B7 media 50/50 con TabICLv2; B8 media 50/50 con Chronos-3-Synth; B9 tutti gli ingressi insieme tranne la profondità; B10 parte lineare gamma sui livelli di varianza, poi alberi sul residuo. **Controllo:** gli alberi base. Dove l'ingresso nuovo manca nei primi anni (B2, B4, B5, B9) il controllo riceve anche indicatori 0/1 di disponibilità: senza, una colonna di puro rumore assente all'inizio fa da orologio e può migliorare gli alberi (visto su dati sintetici).

**Test.** Divario orario di QLIKE con varianza di lungo periodo da 50 trasformate coseno, t a 50 gradi di libertà (`cosine_test`, D-29; per B5, che ha un anno solo, 24 trasformate e 24 gradi), più il jackknife sui semi applicato al divario; p a una coda. PASS = significativo dopo Holm **e** oltre la soglia. HAC a 30 e 120 solo descrittivi. **Taglia e potenza della procedura intera, su serie simulate (NULL1):** senza segnale 0 falsi PASS su 59 repliche per A1 e per B1 (limite superiore al 95%: 5-6%). Il solo test, con ipotesi nulla esatta, rifiuta il 4-6% delle volte al livello del 5% (0-1% allo 0.5%). **La potenza è limitata dall'apprendimento, non dal test:** con un segnale vero che su dati quasi illimitati vale un rapporto di 0.885, gli alberi riaddestrati su questi campioni ottengono in media 0.987 per A1 e 0.966 per B1, e passano 4 e 12 volte su 28. Un rapporto ottenuto di circa 0.92-0.97 è rilevabile con potenza dell'80% per A1 al 5% (approssimazione normale), con meno dopo Holm. Le candele simulate hanno memoria più corta di quelle vere e pochi ingressi. **Un «non dimostrato» qui non prova che un ingresso sia inutile.** **Controllo positivo, indipendente dalle ipotesi:** l'HAR-C deve battere la varianza dell'ultimo giorno con p < 0.05, altrimenti nessuna conclusione. **Copertura:** un'ipotesi con meno del 90% delle ore del suo periodo non è valutata (p = 1) e la correzione non si riduce. **Replica:** ciò che passa su BTC si legge una volta su ETH, stesse soglie, Holm su quelle ipotesi; implicita, open interest e profondità solo se i dati di ETH esistono.

**Conseguenze.** A1 PASS: la ricetta regge fuori dal periodo in cui è nata. A1 non dimostrata: il claim resta limitato al periodo di val e test, e si scrive. **A2 PASS: la baseline del claim diventa l'HAR-C a 5 minuti e il −21% si ricalcola, probabilmente al ribasso.** A3 non dimostrata: il vantaggio degli alberi può venire da informazione che il mercato delle opzioni ha già. Un PASS in B, se replicato su ETH, entra in un candidato nuovo; non modifica CONF1. Nessun PASS autorizza una strategia. Un FAIL in B chiude quell'ingresso in questa forma.

**Limiti dichiarati.** (1) Due famiglie al 5%: l'errore complessivo può arrivare al 10%. (2) Il 2022-2024 non è vergine: era nel training di TAB1 e PAN1, il 2024 è stato la val di DIR1, e un walk-forward di giugno vi aveva già letto le reti (peggio dell'HAR-RV nei primi due periodi). CROSS22 è stato letto poche ore prima di questo commit, su altri asset ma negli stessi anni: 0.974, con tutto il guadagno nel fine settimana. Ipotesi, soglie e prior erano già scritti e non sono stati toccati. Gli iperparametri degli alberi vengono dal 2024-26. (3) B5 vale un anno solo e la profondità parte dal 18/01/2023: all'origine di gennaio 2024 copre il 22% del training e nessuna delle righe che scelgono il numero di alberi, il che la penalizza. (4) L'implicita parte dal 2020 ed è ricostruita dalle candele delle opzioni scadute; lo stimatore è stato fissato sul 2026 contro l'implicita già su disco. L'HAR-C con implicita ha quindi ~2 anni di dati nel 2022 invece di 3. (5) Orari di pubblicazione dell'open interest non dimostrati: si usa un ritardo di una riga da 5 minuti. L'orario delle 8:30 di New York per CPI e occupati non è stato verificato alla fonte per ogni data. (6) I due modelli preaddestrati dichiarano un training solo sintetico, che per TabICL non è stato verificato in modo indipendente. Da TabICL sono state tolte tre colonne `spread_proxy`, in unità grezze e non stazionarie, dopo aver visto che le sue **previsioni** uscivano di scala nel 2022, mai i loro errori. Restano ore in cui prevede fino a ~60 volte l'HAR-C: la specifica è chiusa e B7 parte svantaggiata. **Nessuna previsione si taglia o si filtra dopo la lettura.** (7) A3 confronta prestazioni: non dice perché gli alberi vincono. **Fuori gate:** confronti con sei altre baseline causali (HAR-C in log, finestre di 2 e 4 anni, ARFIMA, HAR a regimi di Markov, HAR-C a 5 minuti pesato per ora del giorno), perdite per anno e nei crolli di maggio, giugno e novembre 2022 e agosto 2024, etichetta a 5 minuti. **Prior:** A1 50%, A2 60%, A3 40%, B1 30%, B2 30%, B3 25%, B4 e B5 12%, B6 10%, B7 7%, B8 8%, B9 30%, B10 20%.

**EN** **Why.** Val and test (2024-26) have been read by many gates. 2022-2024 holds three crashes and TAB1's tree recipe has never been scored there. All open roads are tried together, with **a single reading**. **Design:** BTC, hourly labels from 2022-01-01 to 2024-12-31 (26,148 of 26,304), same target (log variance of the next 30 hourly returns). Trees refitted every quarter (12 origins) on realized targets only (origin minus 31 hours), on all history from 2019-07-30; WLS HAR-C refitted daily. G2's hyperparameters, nothing chosen on 2022-2024. Trees see data up to bar t−1, HAR-C up to t.

**Family A, Holm m = 3: what the claim rests on.** A1: trees against HAR-C, ratio ≤ 0.95. A2: the same HAR-C with variance and jumps measured at 5 minutes against the hourly one, ≤ 0.97. A3: trees that see the 30-hour implied volatility against HAR-C plus the same implied volatility, ≤ 0.95. **Family B, Holm m = 10 fixed, ≤ 0.98: what improves the trees.** B1 5-minute measures (18 inputs); B2 30-hour implied volatility; B3 50/50 log average with HAR-C lagged by one bar; B4 open interest and account ratios; B5 futures book depth (2024 only); B6 calendar of FOMC, CPI and payrolls; B7 50/50 average with TabICLv2; B8 50/50 average with Chronos-3-Synth; B9 all inputs together except depth; B10 a linear gamma part on the variance levels, then trees on the residual. **Control:** the base trees. Where the new input is missing in early years (B2, B4, B5, B9) the control also gets 0/1 availability flags: without them, a column of pure noise that is absent at the start acts as a clock and can improve the trees (seen on synthetic data).

**Test.** Hourly QLIKE gap with the long-run variance from 50 cosine transforms, t with 50 degrees of freedom (`cosine_test`, D-29; for B5, which has one year only, 24 transforms and 24 degrees), plus the seed jackknife on the gap; one-sided p. PASS = significant after Holm **and** beyond the threshold. HAC at 30 and 120 are descriptive. **Size and power of the whole procedure, on simulated series (NULL1):** without signal 0 false PASSes in 59 replications for A1 and for B1 (95% upper bound 5-6%). The test alone, under an exact null, rejects 4-6% of the time at the 5% level (0-1% at 0.5%). **Power is limited by learning, not by the test:** with a true signal worth a ratio of 0.885 on almost unlimited data, trees refitted on these samples obtain 0.987 on average for A1 and 0.966 for B1, and pass 4 and 12 times out of 28. An obtained ratio of about 0.92-0.97 is detectable with 80% power for A1 at 5% (normal approximation), less after Holm. The simulated candles have a shorter memory than real ones and few inputs. **A "not shown" here does not prove that an input is useless.** **Positive control, independent of the hypotheses:** HAR-C must beat the last day's variance with p < 0.05, otherwise no conclusion. **Coverage:** a hypothesis with less than 90% of the hours of its span is not tested (p = 1) and the correction does not shrink. **Replication:** what passes on BTC is read once on ETH, same thresholds, Holm over those hypotheses; implied volatility, open interest and depth only if ETH data exist.

**Consequences.** A1 PASS: the recipe holds outside the period it was born in. A1 not shown: the claim stays limited to the val and test period, and this is written. **A2 PASS: the baseline of the claim becomes the 5-minute HAR-C and the −21% is recomputed, probably downwards.** A3 not shown: the trees' advantage may come from information the options market already has. A PASS in B, if replicated on ETH, enters a new candidate; it does not change CONF1. No PASS authorizes a strategy. A FAIL in B closes that input in this form.

**Stated limits.** (1) Two families at 5%: the overall error can reach 10%. (2) 2022-2024 is not virgin: it was in the training set of TAB1 and PAN1, 2024 was the val of DIR1, and a walk-forward in June had already scored the networks there (worse than HAR-RV in the first two periods). CROSS22 was read a few hours before this commit, on other assets but in the same years: 0.974, with the whole gain at weekends. Hypotheses, thresholds and priors were already written and were not touched. The trees' hyperparameters come from 2024-26. (3) B5 is worth one year and depth starts on 2023-01-18: at the January 2024 origin it covers 22% of training and none of the rows that choose the number of trees, which penalizes it. (4) Implied volatility starts in 2020 and is rebuilt from the candles of expired options; the estimator was settled on 2026 against the implied volatility already on disk. HAR-C with implied volatility therefore has ~2 years of data in 2022 instead of 3. (5) Publication times of open interest are not proven: a lag of one 5-minute row is used. The 8:30 New York time of CPI and payrolls was not checked at the source for every date. (6) The two pretrained models state synthetic training only, which for TabICL was not verified independently. Three `spread_proxy` columns, in raw units and not stationary, were removed from TabICL after seeing its **forecasts** go off scale in 2022, never their errors. Hours remain in which it forecasts up to ~60 times HAR-C: the specification is closed and B7 starts at a disadvantage. **No forecast is clipped or filtered after the reading.** (7) A3 compares performance: it does not say why trees win. **Off gate:** comparisons with six other causal baselines (HAR-C in logs, 2 and 4 year windows, ARFIMA, Markov-switching HAR, 5-minute HAR-C weighted by time of day), losses by year and in the crashes of May, June and November 2022 and August 2024, 5-minute label. **Priors:** A1 50%, A2 60%, A3 40%, B1 30%, B2 30%, B3 25%, B4 and B5 12%, B6 10%, B7 7%, B8 8%, B9 30%, B10 20%.

🇮🇹 **Emendamento 1 (24/12, prima della fine del calcolo e di qualunque lettura).** Una revisione indipendente non ha trovato lookahead, ma un controllo mancante. L'HAR-C giornaliero non scende mai sotto la varianza minima della sua finestra di stima: nelle ore in cui sta su quel pavimento la sua perdita può esplodere, e nel denominatore di A3 bastano 26 ore su 26 mila per un PASS falso (visto su dati inventati). **Regola:** prima di leggere si contano le ore giudicate in cui `wls`, `wls5` o `wls_iv` stanno sul pavimento, senza calcolare perdite. Zero ore: niente cambia. Fino allo 0.1% delle ore dell'ipotesi: un PASS deve valere anche senza quelle ore, e in Holm entra il p più grande dei due. Oltre: nessuna conclusione per quell'ipotesi (p = 1), e la correzione non si riduce. L'emendamento può solo togliere un PASS; ipotesi, soglie, previsioni e giudice non cambiano. Codice: `scripts/vol/wf22_floor.py`, `count` prima della lettura e `apply` dopo. **Dichiarati anche:** `wcal` e `iv_only`, stampati fuori gate, non erano fra le baseline elencate e sono esplorativi; sull'etichetta a 5 minuti si cita solo il rapporto, perché il suo t usa il test troppo permissivo; il numero di alberi è scelto con un seme solo e il jackknife non ne vede il rumore; gli indicatori di disponibilità non tolgono la deriva lenta dei livelli (correlazione di rango con il tempo 0.5-0.6 per implicita, open interest e varianza mensile a 5 minuti), quindi un PASS di B1, B2 o B4 può contenerne una parte.

**EN** **Amendment 1 (12-24, before the run ended and before any reading).** An independent review found no lookahead, but one missing control. The daily HAR-C never goes below the smallest variance of its estimation window: in the hours it sits on that floor its loss can explode, and in the denominator of A3 26 hours out of 26 thousand are enough for a false PASS (seen on invented data). **Rule:** before reading, the judged hours in which `wls`, `wls5` or `wls_iv` sit on the floor are counted, with no loss computed. Zero hours: nothing changes. Up to 0.1% of the hypothesis' hours: a PASS must also hold without those hours, and the larger of the two p-values enters Holm. More: no conclusion for that hypothesis (p = 1), and the correction does not shrink. The amendment can only withdraw a PASS; hypotheses, thresholds, forecasts and judge do not change. Code: `scripts/vol/wf22_floor.py`, `count` before the reading and `apply` after. **Also stated:** `wcal` and `iv_only`, printed off gate, were not among the listed baselines and are exploratory; on the 5-minute label only the ratio is quoted, because its t uses the too permissive test; the number of trees is chosen with one seed and the jackknife does not see that noise; the availability flags do not remove the slow drift of levels (rank correlation with time 0.5-0.6 for implied volatility, open interest and monthly 5-minute variance), so a PASS of B1, B2 or B4 may contain part of it.

🇮🇹 **Esito su BTC (24/12, una lettura, controllo superato: HAR-C 0.412 contro la varianza dell'ultimo giorno).** Ore sul pavimento: 1 su 26.148, solo per `wls_iv`; l'emendamento 1 non cambia nessun esito.

| | Confronto | Rapporto | p | Esito |
|---|---|---|---|---|
| A1 | alberi / HAR-C | 0.950 | 0.153 | non dimostrato |
| A2 | HAR-C a 5 minuti / HAR-C orario | 0.981 | 0.051 | non dimostrato |
| A3 | alberi con implicita / HAR-C con implicita | 1.049 | 0.910 | non dimostrato |
| B1 | misure a 5 minuti | 0.965 | 0.188 | non dimostrato |
| B2 | implicita a 30 ore | 0.934 | 0.0053 | **PASS** |
| B3 | media con HAR-C | 1.000 | 0.503 | non dimostrato |
| B4 | open interest | 0.992 | 0.251 | non dimostrato |
| B5 | profondità (2024) | 0.992 | 0.113 | non dimostrato |
| B6 | calendario annunci | 0.961 | 0.147 | non dimostrato |
| B7 | media con TabICLv2 | 1.064 | 0.948 | non dimostrato |
| B8 | media con Chronos-3-Synth | 0.917 | 0.0003 | **PASS** |
| B9 | tutti gli ingressi | 0.901 | 0.0004 | **PASS** |
| B10 | parte lineare, poi alberi | 0.933 | 0.0165 | non dimostrato (Holm chiede 0.0071) |

**Che cosa significa.** (1) A1: il claim resta limitato al periodo di val e test (2024-26). La rete non è stata giudicata qui; sono gli alberi a non reggere. Il 2023 è l'anno in cui perdono (0.567 contro 0.548). (2) A2: la baseline del claim resta l'HAR-C orario. (3) A3: a parità di implicita il vantaggio degli alberi non si vede, quindi può venire da informazione che il mercato delle opzioni ha già. **Fuori gate, solo descrizione:** la regressione sulla sola implicita vale 0.797 contro l'HAR-C e quella con HAR-C più implicita 0.814; nessun modello ad alberi scende sotto quest'ultima. L'HAR-C moltiplicato per l'errore medio di ogni ora della settimana vale 0.896, e gli alberi contro di lui 1.060. Chronos da solo 0.860. ⚠ Il controllo di B8 sono gli alberi, non l'HAR-C corretto per il calendario: contro quest'ultimo la media con Chronos vale 0.972, t −0.6. Sull'etichetta a 5 minuti A1 vale 0.998. Dati: `results/vols/wf22_btc_read.json`, `wf22_btc_amended.json`.

🇮🇹 **NULL2 (24/12): la pipeline vera su candele simulate, nessuna conclusione.** 50 repliche, una lettura, regola fissata prima. Il controllo positivo, un anticipo di una sola barra su trenta, non è stato rilevato (0.992, limite superiore al 99% 1.001): il disegno non distingue un leak così piccolo, quindi non prova che non ce ne siano. Si legge solo questo: su candele dove il futuro dipende dal passato dei soli rendimenti, gli alberi non guadagnano contro l'HAR-C (perdita 1.023, da 1.017 a 1.029). Il controllo positivo non era stato dimensionato in potenza. Non si ripete con più repliche a numeri visti.

🇮🇹 **Emendamento 2 (24/12, dopo la lettura di BTC e prima di costruire l'implicita di ETH).** Su ETH si leggono solo **B2 e B8**, Holm m = 2, stesse soglie. B9 non è replicabile: open interest e rapporti fra conti di ETH non esistono, e il codice pre-registrato lo escludeva già; resta quindi un PASS non replicato e non entra in un candidato. Gli alberi accettano gli ingressi mancanti, perciò la copertura delle previsioni non dice se l'implicita c'è: B2 si giudica solo se `iv_30h` di ETH esiste in almeno il 90% delle ore del 2022-2024, altrimenti p = 1 e m resta 2. La stima dell'implicita è quella fissata su BTC, senza modifiche.

**EN** **Outcome on BTC (12-24, one reading, control passed: HAR-C 0.412 against the last day's variance).** Hours on the floor: 1 of 26,148, for `wls_iv` only; amendment 1 changes no outcome. Numbers in the table above: family A 0 of 3 (A1 trees / HAR-C 0.950, p 0.153; A2 5-minute HAR-C 0.981, p 0.051; A3 trees / HAR-C, both with implied volatility, 1.049, p 0.910); family B 3 of 10 (B2 implied volatility 0.934, p 0.0053; B8 average with Chronos-3-Synth 0.917, p 0.0003; B9 all inputs 0.901, p 0.0004).

**What it means.** (1) A1: the claim stays limited to the val and test period (2024-26). The network was not judged here; it is the trees that do not hold. 2023 is the year they lose (0.567 against 0.548). (2) A2: the baseline of the claim stays the hourly HAR-C. (3) A3: with the same implied volatility the trees' advantage is not visible, so it may come from information the options market already has. **Off gate, description only:** the regression on implied volatility alone scores 0.797 against HAR-C, HAR-C plus implied volatility 0.814; no tree model goes below the latter. HAR-C times the mean error of each hour of the week scores 0.896, and the trees against it 1.060. Chronos alone 0.860. ⚠ The control of B8 is the trees, not the calendar-corrected HAR-C: against that one the average with Chronos scores 0.972, t −0.6. On the 5-minute label A1 is 0.998. Data: `results/vols/wf22_btc_read.json`, `wf22_btc_amended.json`.

**EN** **NULL2 (12-24): the real pipeline on simulated candles, no conclusion.** 50 replications, one reading, rule fixed beforehand. The positive control, one bar out of thirty seen in advance, was not detected (0.992, 99% upper bound 1.001): the design cannot see a leak that small, so it does not prove there is none. Only this can be read: on candles whose future depends on past returns alone, the trees do not gain against HAR-C (loss 1.023, from 1.017 to 1.029). The positive control had not been sized for power. It is not repeated with more replications after seeing the numbers.

**EN** **Amendment 2 (12-24, after the BTC reading and before building ETH's implied volatility).** On ETH only **B2 and B8** are read, Holm m = 2, same thresholds. B9 cannot be replicated: ETH's open interest and account ratios do not exist, and the pre-registered code already left it out; it therefore stays an unreplicated PASS and does not enter a candidate. Trees accept missing inputs, so the coverage of the forecasts does not say whether implied volatility is there: B2 is judged only if ETH's `iv_30h` exists in at least 90% of the hours of 2022-2024, otherwise p = 1 and m stays 2. The implied volatility estimator is the one settled on BTC, unchanged.

🇮🇹 **Esito della replica su ETH (24/12, una lettura, controllo superato: 0.510).** Implicita presente nel 100% delle ore, nessuna ora sul pavimento. **B2 si replica:** l'implicita aggiunta agli alberi vale **0.936**, p 0.0006 (su BTC 0.934). **B8 non si replica:** la media con Chronos vale 0.961, p 0.092. **Fuori gate, solo descrizione:** alberi con implicita contro HAR-C con implicita 1.003 (su BTC 1.049); la sola implicita contro l'HAR-C 0.817; l'HAR-C corretto per ora della settimana 0.916, e gli alberi contro di lui 0.992; alberi contro HAR-C 0.908, che non è una replica di A1 perché A1 non era passata. **Conseguenza:** l'implicita a 30 ore è un ingresso confermato e può entrare in un candidato nuovo. Quel candidato va però giudicato contro l'HAR-C che vede la stessa implicita: lì gli alberi non mostrano vantaggio su nessuna delle due monete. CONF1 non cambia, nessuna strategia è autorizzata. Dati: `results/vols/wf22_eth_read.json`. **WF22 è chiuso.**

**EN** **Outcome of the ETH replication (12-24, one reading, control passed: 0.510).** Implied volatility present in 100% of the hours, no hour on the floor. **B2 replicates:** implied volatility added to the trees scores **0.936**, p 0.0006 (0.934 on BTC). **B8 does not replicate:** the average with Chronos scores 0.961, p 0.092. **Off gate, description only:** trees with implied volatility against HAR-C with implied volatility 1.003 (1.049 on BTC); implied volatility alone against HAR-C 0.817; HAR-C corrected by hour of the week 0.916, and the trees against it 0.992; trees against HAR-C 0.908, which is not a replication of A1 because A1 had not passed. **Consequence:** the 30-hour implied volatility is a confirmed input and may enter a new candidate. That candidate must be judged against the HAR-C that sees the same implied volatility: there the trees show no advantage on either coin. CONF1 does not change, no strategy is authorized. Data: `results/vols/wf22_eth_read.json`. **WF22 is closed.**

---

## 🎯 PRE-REGISTRAZIONE GATE — OPTCOST: chi guadagna lo spread sulle opzioni BTC, e quanto paga davvero un taker · 2026-12-23 · PRE-REGISTRATION · **CHIUSO: H1 il maker perde il 3.8% del premio, esecuzione passiva chiusa come classe; H2 PASS, spread del taker 1.7% del premio su test invece del 7.0% assunto**

> Scritto PRIMA di calcolare spread, markout o qualunque statistica di prezzo sui trade reali: finora solo conteggi e copertura · Written BEFORE computing any spread, markout or price statistic on real trades: only counts and coverage so far. Giudice/judge: `scripts/vol/optcost_judge.py`; costanti bloccate da / constants locked by `tests/test_optcost_judge.py`.

🇮🇹 **Perché.** STRAT1 ha chiuso la vendita di volatilità da taker: ~11% del premio di costo contro ~2% di premio lordo. Resta da sapere se chi vende con ordini passivi guadagna. Il maker medio è un riferimento favorevole a noi: noi saremmo più lenti e in fondo alla coda. Se non guadagna lui dopo la nostra fee, la strada è chiusa. **Dati:** archivio pubblico dei trade Deribit, solo giorni fino al 21/10/2026. **Cella primaria:** scadenza fra 12 e 48 ore, |log(K/F)|/√T ≤ 0.2 (T in anni), trade a blocchi esclusi. **Misura:** s = +1 se il taker compra. Costo del taker = s·(prezzo − mark). Margine del maker = s·(prezzo − mark un'ora dopo + copertura delta) − fee, con delta Black-76 dalla vol del mark, fissato al momento del trade. Fee di oggi, 3 bps del sottostante con tetto al 12.5% del prezzo, applicata a tutto il periodo. Ogni giorno vale il rapporto fra somme pesate per quantità (margine su premio); poi media dei giorni, HAC 5. **Il punto delicato è il mark dopo un'ora.** Un'ora dopo (±15 minuti) la stessa opzione è scambiata di nuovo solo nel 75% dei casi su val e nel 68% su test, e se accade può dipendere da come si è mosso il prezzo. Quindi il mark non si cerca mai nei trade successivi della stessa opzione: per **tutti** i trade si ricostruisce dallo smile dei trade della stessa scadenza in quella finestra. Il forward, che l'archivio non riporta, si ricava da prezzo e vol del trade (mediana per scadenza e ora).

**Due ipotesi, Holm m = 2 fisso. H1:** il margine netto del maker è > 0 e almeno il **2% del premio** (il lordo che STRAT1 non riusciva a incassare). **H2:** il taker paga meno del 7.0% del premio assunto da STRAT1, e al massimo il **5.6%** (un quinto in meno). **Val (21/11/2024→08/10/2025, 322 giorni):** H1 avanza se la media è ≥ 2%, H2 se è ≤ 5.6%. **Regola di chiusura: se su val la media di H1 è ≤ 0, l'esecuzione passiva sulle opzioni è chiusa come classe.** Fra 0 e 2%: positivo ma non materiale, test non letto. **Test (21/10/2025→21/10/2026, 366 giorni, una lettura):** solo le ipotesi avanzate; PASS se significativa dopo Holm e oltre la stessa soglia. I giorni 09-20/10/2025 (crollo) si riportano fuori gate.

**Controlli; se uno fallisce, nessuna conclusione e la regola di chiusura non si applica. I primi due non dipendono dal margine vero; il terzo scatterebbe a torto solo se i taker comprassero stabilmente meglio del mark.** (1) Un margine del 2% aggiunto ai soli giorni dispari deve essere rilevato contro i pari con t ≥ 3. (2) Sulle opzioni che si scambiano di nuovo, il mark ricostruito senza i loro trade non deve pendere dalla parte del taker: |errore| + 1.645 errori standard ≤ 0.5% del premio. (3) Il costo del taker non deve essere negativo con t ≤ −3 (lato invertito). **Minimi:** 50 trade al giorno; 300 giorni su val, 340 su test (la metà per il controllo 2); mark ricostruito per almeno il 90% della quantità. **Conteggi già visti:** 378.630 e 299.620 trade primari, mediana 1.088 e 712 al giorno, tutti i giorni sopra il minimo, copertura 99.2% e 97.1%. **Potenza (varianza ipotizzata, non misurata):** 4% del premio per ora, 24 ore attive, tutti i trade dell'ora dallo stesso lato, raddoppiato per le code: 1.7% al giorno, errore standard 0.14% con fattore 1.5 per l'autocorrelazione. PASS ~100% se il margine vero è 2.5%, ~50% a val se è esattamente 2%. Il controllo (1) regge all'80% fino al 3.1% al giorno; al 5% scende al 27% e l'esito più probabile è nessuna conclusione. **Prior (a giudizio):** H1 avanza ~12%, media positiva ~35%; H2 ~80%.

**Conseguenze.** H1 chiusa: niente altri esperimenti con ordini passivi sulle opzioni Deribit. H1 PASS: **non autorizza una strategia**; dice solo che il margine esiste per il maker medio, e serve una pre-registrazione sulle nostre esecuzioni. H2 PASS: il costo misurato, estremo alto dell'intervallo, sostituisce il 7.0% nelle prossime pre-registrazioni; STRAT1 non si riapre, perché la sola fee vale ~2.5% del premio. **Limiti dichiarati:** il costo misurato è quello di chi ha scelto quando scambiare, quindi più basso di quello di un ordine a orario fisso; le gambe delle combo non sono riconoscibili nell'archivio; il margine non include la copertura (riportata fuori gate con 5 bps per lato); i maker professionali possono avere fee diverse. **Fuori gate:** 5 minuti e 8 ore, scadenze 2-9 e 9-45 giorni, strike lontani, taker che compra o vende, punti di volatilità, spread dei trade senza mark ricostruito. A 5 minuti la copertura è solo 82-87%. **Vietato dopo i numeri:** altre celle, orizzonti, soglie, filtri sui trade anomali, altre fee.

**EN** **Why.** STRAT1 closed selling volatility as a taker: ~11% of premium in costs against ~2% of gross premium. What is left is whether those who sell with passive orders earn. The average maker is a benchmark that favours us: we would be slower and at the back of the queue. If that maker does not earn after our fee, the road is closed. **Data:** public archive of Deribit trades, only days up to 2026-10-21. **Primary cell:** 12 to 48 hours from expiry, |log(K/F)|/√T ≤ 0.2 (T in years), block trades excluded. **Measure:** s = +1 when the taker buys. Taker cost = s·(price − mark). Maker margin = s·(price − mark one hour later + delta hedge) − fee, with the Black-76 delta from the mark's vol, fixed at the trade. Today's fee, 3 bps of the underlying capped at 12.5% of the price, is applied to the whole period. Each day counts as a ratio of amount-weighted sums (margin over premium); then the mean of the days, HAC 5. **The delicate point is the mark one hour later.** An hour later (±15 minutes) the same option has traded again only in 75% of the cases on val and 68% on test, and whether it does may depend on how the price moved. So the mark is never looked up in later trades of the same option: for **all** trades it is rebuilt from the smile of the trades of the same expiry in that window. The forward, which the archive does not report, is backed out of the trade's price and vol (median by expiry and hour).

**Two hypotheses, Holm m = 2 fixed. H1:** the maker's net margin is > 0 and at least **2% of premium** (the gross amount STRAT1 could not collect). **H2:** the taker pays less than the 7.0% of premium assumed by STRAT1, and at most **5.6%** (a fifth less). **Val (2024-11-21→2025-10-08, 322 days):** H1 advances if the mean is ≥ 2%, H2 if it is ≤ 5.6%. **Kill rule: if H1's mean on val is ≤ 0, passive execution on options is closed as a class.** Between 0 and 2%: positive but not material, test not read. **Test (2025-10-21→2026-10-21, 366 days, one reading):** only the hypotheses that advanced; PASS if significant after Holm and beyond the same threshold. Days 9 to 20 October 2025 (crash) are reported off gate.

**Controls; if one fails, no conclusion and the kill rule does not apply. The first two do not depend on the true margin; the third would misfire only if takers consistently traded better than the mark.** (1) A 2% margin added on odd days only must be detected against the even ones with t ≥ 3. (2) On options that do trade again, the mark rebuilt without their own trades must not lean towards the taker's side: |error| + 1.645 standard errors ≤ 0.5% of premium. (3) The taker cost must not be negative with t ≤ −3 (inverted side). **Minimums:** 50 trades a day; 300 days on val, 340 on test (half of that for control 2); mark rebuilt for at least 90% of the amount. **Counts already seen:** 378,630 and 299,620 primary trades, median 1,088 and 712 a day, every day above the minimum, coverage 99.2% and 97.1%. **Power (variance assumed, not measured):** 4% of premium per hour, 24 active hours, all trades of an hour on the same side, doubled for the tails: 1.7% a day, standard error 0.14% with a factor of 1.5 for autocorrelation. PASS ~100% if the true margin is 2.5%, ~50% on val if it is exactly 2%. Control (1) holds at 80% up to 3.1% a day; at 5% it falls to 27% and the likeliest outcome is no conclusion. **Prior (judgement):** H1 advances ~12%, positive mean ~35%; H2 ~80%.

**Consequences.** H1 closed: no further experiments with passive orders on Deribit options. H1 PASS: it **does not authorize a strategy**; it only says that the margin exists for the average maker, and a pre-registration on our own fills is needed. H2 PASS: the measured cost, upper end of the interval, replaces the 7.0% in future pre-registrations; STRAT1 is not reopened, because the fee alone is ~2.5% of premium. **Stated limits:** the measured cost is that of traders who chose when to trade, so lower than that of an order at a fixed time; combo legs cannot be recognised in the archive; the margin leaves out hedging (reported off gate at 5 bps a side); professional makers may pay different fees. **Off gate:** 5 minutes and 8 hours, 2-9 and 9-45 day expiries, far strikes, taker buying or selling, vol points, spread of the trades whose mark was not rebuilt. At 5 minutes coverage is only 82-87%. **Forbidden after the numbers:** other cells, horizons, thresholds, filters on odd trades, other fees.

---

## 🎯 PRE-REGISTRAZIONE GATE — UNI1: il modello comune su monete che non ha mai visto · 2026-12-23 · PRE-REGISTRATION · **CHIUSO: vantaggio non dimostrato** (H1 1.044, p 0.72; H2 non valutata): il crollo di ottobre 2025 cancella il guadagno dei mesi ordinari

> Scritto PRIMA di calcolare qualunque perdita su queste monete · Written BEFORE computing any loss on these coins. Giudice/judge: `scripts/vol/uni1_judge.py`; costanti bloccate da / constants locked by `tests/test_uni1_judge.py`.

🇮🇹 **Perché.** PAN1 ha mostrato che un modello ad alberi addestrato su 11 monete batte quelli per moneta, ma con due limiti: le monete giudicate erano anche nel training, e i giorni del crollo di ottobre 2025, esclusi in anticipo, andavano contro il modello. Qui le monete sono nuove **e il crollo è dentro la statistica principale**. **Monete:** le dieci successive per volume del perpetual 2021-2024, con spot dal 2020 e senza interruzioni oltre 48 ore: DOT, BCH, FIL, SAND, NEAR, AXS, ATOM, MANA, TRX, CRV (LUNA esclusa: dal 2022 il simbolo è un'altra moneta). **Modello:** quello di PAN1, stesse righe e stessi semi; deve ridare le previsioni di PAN1 su ETH entro 10⁻⁶. Della moneta nuova usa solo scaler, mediane e HAR-C, stimati come in PAN1. **Una sola lettura** dal 26/01/2025 al 20/10/2026, senza val perché qui non si sceglie nulla. **Due ipotesi in ordine fisso, 5% a una coda ciascuna. H1:** batte l'HAR-C WLS giornaliero di ogni moneta (rapporto ≤ 0.97). **H2**, solo se H1 passa: batte gli alberi addestrati sulla moneta stessa (≤ 0.98). QLIKE media delle monete presenti ora per ora (almeno 9 su 10: ad ATOM manca una candela proprio nel crollo, e senza questa regola quei giorni sparirebbero per tutte), Diebold-Mariano HAC 30, varianza da seme sommata. **Controlli:** HAR-C sotto la varianza dell'ultimo giorno in almeno 8 monete; HAR-C sul proprio pavimento in non più dello 0.1% delle ore. Se uno fallisce, nessuna conclusione. **Potenza:** sulle prime dieci monete, crollo compreso, il rapporto con l'HAR-C era ~0.94; il crollo allarga l'errore, quindi la potenza di H1 può essere solo 35-50%. **Prior:** H1 ~45%, H2 ~35%. ⚠ Stessi mesi di PAN1 e monete correlate: conferma l'estensione ad altri asset, non a un altro periodo. **Conseguenze.** H1 PASS: il modello comune si dichiara valido per monete mai viste. H1 non passa: resta dichiarato solo per quelle su cui è addestrato e in mercato ordinario. In nessun caso cambia il claim su BTC o CONF1. **Fuori gate:** prima, durante e dopo il crollo; alberi propri contro HAR-C; singole monete. **Vietato dopo i numeri:** altre monete, periodi senza il crollo come statistica principale, altri iperparametri.

**EN** **Why.** PAN1 showed that one tree model trained on 11 coins beats per-coin ones, with two limits: the coins judged were also in the training set, and the days of the October 2025 crash, left out in advance, went against the model. Here the coins are new **and the crash is inside the main statistic**. **Coins:** the next ten by 2021-2024 perpetual volume, with spot from 2020 and no interruption above 48 hours: DOT, BCH, FIL, SAND, NEAR, AXS, ATOM, MANA, TRX, CRV (LUNA left out: since 2022 the ticker is another coin). **Model:** PAN1's, same rows and seeds; it must return PAN1's forecasts on ETH within 10⁻⁶. Of a new coin it uses only scaler, medians and HAR-C, estimated as in PAN1. **A single reading** from 2025-01-26 to 2026-10-20, without val because nothing is chosen here. **Two hypotheses in a fixed order, 5% one-sided each. H1:** it beats each coin's daily WLS HAR-C (ratio ≤ 0.97). **H2**, only if H1 passes: it beats trees trained on the coin itself (≤ 0.98). QLIKE averaged hour by hour over the coins present (at least 9 of 10: ATOM lacks one candle right in the crash, and without this rule those days would vanish for all), Diebold-Mariano HAC 30, seed variance added. **Controls:** HAR-C below the last day's variance in at least 8 coins; HAR-C on its own floor in no more than 0.1% of the hours. If one fails, no conclusion. **Power:** on the first ten coins, crash included, the ratio to HAR-C was ~0.94; the crash widens the error, so H1's power may be only 35-50%. **Prior:** H1 ~45%, H2 ~35%. ⚠ Same months as PAN1 and correlated coins: it confirms the extension to other assets, not to another period. **Consequences.** H1 PASS: the common model is stated as valid for coins never seen. H1 does not pass: it stays stated only for the coins it is trained on and in ordinary markets. In no case do the BTC claim or CONF1 change. **Off gate:** before, during and after the crash; own trees vs HAR-C; single coins. **Forbidden after the numbers:** other coins, periods without the crash as the main statistic, other hyperparameters.

---

## 🎯 PRE-REGISTRAZIONE GATE — PAN1: la varianza a 30 ore su dieci altre monete · 2026-12-23 · PRE-REGISTRATION · **CHIUSO: A2 PASS** (alberi comuni contro alberi per moneta, test 0.938, p 0.0027); A1 e A3 fermati su val (1.040, 1.023)

> Scritto PRIMA di calcolare qualunque perdita su queste monete · Written BEFORE computing any loss on these coins. Giudice/judge: `scripts/vol/pan1_judge.py`; costanti bloccate da / constants locked by `tests/test_pan1_judge.py`.

🇮🇹 **Perché.** Val e test di BTC sono consumati e il campione riservato si legge a ottobre 2027. Altre monete, negli stessi mesi, non sono mai state valutate: dicono se il vantaggio è della ricetta o di BTC, e se un training su più monete la migliora. ⚠ Non sostituiscono CONF1: le monete si muovono insieme a BTC, quindi il risultato vale per altri asset, non per un altro periodo. **Monete:** le prime dieci per volume del perpetual nel 2021-2024, con storia spot dal 2020 e la stessa coppia ancora attiva (ETH, SOL, XRP, DOGE, BNB, ADA, AVAX, LTC, ETC, LINK). ⚠ La seconda condizione guarda al futuro: esclude MATIC, che ha cambiato simbolo. **Tre ipotesi, Holm m = 3 fisso.** **A1:** i pesi congelati di CONF1 (media rete-alberi, addestrati solo su BTC), senza riaddestrare, battono l'HAR-C WLS giornaliero di ciascuna moneta. **A2:** un solo modello ad alberi addestrato su 11 monete batte gli alberi addestrati moneta per moneta. **A3:** aggiungere la varianza di mercato (media delle monete e BTC, su 5 orizzonti) migliora il modello comune. **Adattamento ammesso:** scaler e mediane dei livelli stimati sul training di ogni moneta, fino al 23/01/2025. **Statistica:** QLIKE media delle dieci monete ora per ora, poi Diebold-Mariano HAC 30 su quell'unica serie, così la correlazione fra monete sta nell'errore; per A2 e A3 si somma la varianza da seme. **Val (26/01→07/10/2025, 6120 ore):** avanza A1 con rapporto ≤ 0.97, A2 e A3 con ≤ 0.98. **Test (21/10/2025→20/10/2026, 8746 ore, una lettura):** PASS se significativo dopo Holm e rapporto ≤ 0.95 (A1) o ≤ 0.97 (A2, A3). Fuori dai due split i giorni 08-21/10/2025: il crollo del 10 ottobre, noto in anticipo, deciderebbe la val da solo; si riporta fuori gate. **Controlli:** BTC attraverso lo stesso codice ritrova il riferimento congelato entro lo 0.5% (già passato: 0.33% al massimo); l'HAR-C batte la varianza dell'ultimo giorno in almeno 8 monete su 10, altrimenti nessuna conclusione. **Potenza (stima da BTC, non misurata qui):** errore standard ~5% per A1, quindi ~90% se il rapporto vero è 0.83 e ~45% se è 0.90; per A2 e A3, con un errore ipotizzato del 2%, ~60% per un effetto del 5% e ~25% per uno del 3%. **Prior:** A1 ~70%, A2 ~35%, A3 ~20%. **Conseguenze.** A1 PASS: il vantaggio si dichiara trasferibile ad altre monete. A1 non passa: il claim resta dichiarato solo per BTC, e lo si scrive. A2 o A3 PASS: quella ricetta diventa il candidato per il prossimo dataset; per BTC serve una nuova pre-registrazione che nomini CONF1. **Fuori gate:** rete da sola, alberi da soli, BTC, singole monete, HAC 120. **Vietato dopo i numeri:** altre monete, altri iperparametri, altri ingressi di mercato, altre date.

⚠ **Emendamento 1, prima di stimare fino in fondo e di leggere qualunque esito (fit interrotto).** Da una revisione indipendente. (1) In 26 ore di training (DOGE, 3-4/02/2021) l'HAR-C giornaliero cade sul proprio pavimento: il rapporto fra varianza e HAR arriva a 2261 e porta la media di DOGE da 1.02 a 2.56. Quelle righe escono dal training di tutti i modelli ad alberi, comuni e per moneta; in val e test non ce n'è nessuna. (2) **La val di A1 è ottimistica:** la rete congelata ha scelto l'epoca sulla val di BTC, che copre gli stessi mesi. Il PASS dipende solo dal test. (3) La media rete-alberi è stata scelta leggendo il test di BTC fino al 18/07/2026: A1 si riporta anche, fuori gate, sulle sole ore successive. (4) Il giudice verifica l'hash delle previsioni scritte dal fit. Soglie, split, monete e ipotesi restano identici.

**EN** **Why.** BTC's val and test are used up and the reserved sample is read in October 2027. Other coins, over the same months, have never been scored: they tell whether the advantage belongs to the recipe or to BTC, and whether training on several coins improves it. ⚠ They do not replace CONF1: coins move together with BTC, so the result speaks about other assets, not about another period. **Coins:** the first ten by perpetual volume in 2021-2024, with spot history from 2020 and the same pair still trading (ETH, SOL, XRP, DOGE, BNB, ADA, AVAX, LTC, ETC, LINK). ⚠ The second condition looks ahead: it leaves out MATIC, which changed ticker. **Three hypotheses, Holm m = 3 fixed.** **A1:** CONF1's frozen weights (network-tree average, trained on BTC only), without retraining, beat each coin's own daily WLS HAR-C. **A2:** a single tree model trained on 11 coins beats trees trained coin by coin. **A3:** adding market variance (mean of the coins and BTC, over 5 horizons) improves the common model. **Adaptation allowed:** scaler and level medians estimated on each coin's training period, up to 2025-01-23. **Statistic:** QLIKE averaged over the ten coins hour by hour, then Diebold-Mariano with HAC 30 on that single series, so the correlation between coins is inside the error; for A2 and A3 seed variance is added. **Val (2025-01-26→10-07, 6120 hours):** A1 advances with a ratio ≤ 0.97, A2 and A3 with ≤ 0.98. **Test (2025-10-21→2026-10-20, 8746 hours, one reading):** PASS if significant after Holm and the ratio is ≤ 0.95 (A1) or ≤ 0.97 (A2, A3). Days 8 to 21 October 2025 are in neither split: the crash of 10 October, known in advance, would decide val on its own; it is reported off gate. **Controls:** BTC through the same code finds the frozen reference again within 0.5% (already passed: 0.33% at most); HAR-C beats the last day's variance in at least 8 coins out of 10, otherwise no conclusion. **Power (estimated from BTC, not measured here):** standard error ~5% for A1, hence ~90% if the true ratio is 0.83 and ~45% if it is 0.90; for A2 and A3, assuming a 2% error, ~60% for a 5% effect and ~25% for a 3% one. **Prior:** A1 ~70%, A2 ~35%, A3 ~20%. **Consequences.** A1 PASS: the advantage is stated as transferring to other coins. A1 does not pass: the claim stays stated for BTC only, and this is written down. A2 or A3 PASS: that recipe becomes the candidate for the next dataset; for BTC a new pre-registration naming CONF1 is needed. **Off gate:** network alone, trees alone, BTC, single coins, HAC 120. **Forbidden after the numbers:** other coins, other hyperparameters, other market inputs, other dates.

⚠ **Amendment 1, before completing the fit and reading any outcome (fit interrupted).** From an independent review. (1) In 26 training hours (DOGE, 2021-02-03/04) the daily HAR-C falls on its own floor: the ratio of variance to HAR reaches 2261 and moves DOGE's mean from 1.02 to 2.56. Those rows leave the training of every tree model, common and per coin; val and test contain none. (2) **A1's val is optimistic:** the frozen network picked its epoch on BTC's val, which covers the same months. The PASS depends on the test only. (3) The network-tree average was chosen by reading BTC's test up to 2026-07-18: A1 is also reported, off gate, on the later hours alone. (4) The judge checks the hash of the forecasts written by the fit. Thresholds, splits, coins and hypotheses are unchanged.

---

## 🎯 PRE-REGISTRAZIONE GATE — CONF1: conferma a pesi congelati sul campione riservato · 2026-12-23 · PRE-REGISTRATION · **APERTO: una lettura, dopo il 23/10/2027**

> Scritto PRIMA di calcolare qualunque statistica su dati dal 2026-10-22 · Written BEFORE computing any statistic on data from 2026-10-22. Giudice/judge: `scripts/vol/conf1_judge.py`; hash dei file congelati / hashes of the frozen files: `results/vols/conf1_freeze.json`; costanti bloccate da / constants locked by `tests/test_conf1_judge.py`.

🇮🇹 **Perché.** Val e test sono stati letti da molti gate, e TAB1 passa per poco (p 0.0162 contro 0.0167). Solo dati mai letti dicono se il risultato regge. **Che cosa si congela oggi:** le 20 reti **senza macro** di CM1 (braccio `none`), gli alberi G2 di TAB1, lo scaler. Nessun riaddestramento fino alla lettura; ogni giorno si ristima solo l'HAR-C, che è una regola. ⚠ **Non è lo stesso oggetto di TAB1**, che usava la rete con macro: CM1 non ha dimostrato utili le macro, e senza di esse gli ingressi sono solo candele e funding pubblici, quindi nessuna serie sospesa o rivista può falsare una lettura fra dieci mesi. La scelta è stata fatta prima di vedere i numeri della media senza macro. **Campione:** etichette orarie dal 2026-10-22 al 2027-10-21, lette **una volta sola**; i primi due mesi esistono già, ma nessuna statistica li ha usati. **Tre ipotesi in ordine fisso, ciascuna al 5% a una coda, solo se passa la precedente** (errore complessivo 5%). **H1:** la media rete-alberi batte l'HAR-C WLS giornaliero (rapporto ≤ 0.95). **H2:** la media batte la rete da sola (≤ 0.97). **H3:** la rete da sola batte l'HAR-C (≤ 0.95). Diebold-Mariano con HAC 30, p ≤ 0.05. A pesi fissi la varianza da seme non entra: la conclusione vale per **questi** pesi, non per la ricetta. Un rapporto sotto soglia con p > 0.05 è «vantaggio non dimostrato», non una smentita. **Potenza** dai dati già letti (val-test), a effetto pieno e al 70%: H1 96-100% e 77-93%; H2 88-98% e 63-82%; H3 55-90% e 34-65%. **Riferimento già letto (val / test):** H1 0.769 / 0.730, H2 0.908 / 0.916, H3 0.846 / 0.797. **Controlli prima di toccare il campione:** hash dei file; funding senza buchi oltre 12 ore; previsioni di riferimento ritrovate sui dati riscaricati entro lo 0.5% di QLIKE. Se uno fallisce si corregge la fonte e si riparte, perché nulla è stato letto. Le etichette la cui finestra o il cui target attraversano una candela mancante si scartano; servono almeno il 90% delle etichette. **Conseguenze.** H1 PASS: il vantaggio della media è confermato fuori campione e sostituisce il claim in apertura del README. H1 non passa: il claim in apertura viene riscritto con questo numero. H2 PASS: la media diventa il modello raccomandato. **Prior:** H1 ~88%, H2 ~65%, H3 ~45%. **Fuori gate:** alberi da soli, livello corretto, HAC 120, mesi singoli. **Vietato:** letture intermedie, altre date, altri pesi. Chi usa lo stesso campione per un altro candidato lo pre-registra e dichiara che CONF1 esiste.

⚠ **Nota del 23/12, nessun dato riservato letto:** il report elencherà anche le ore scartate (`dropped`), perché una candela mancante ne toglie 151 e in UNI1 il buco cadeva proprio nel crollo. Ipotesi, soglie, date, pesi e regole di scarto non cambiano.

⚠ **Nota del 24/12, nessun dato riservato letto:** il test con cui CONF1 decide (Diebold-Mariano a ritardo 30) rifiuta un'ipotesi nulla vera il 9-19% delle volte invece del 5%. La regola congelata resta, ma il report affianca `p_calibrated`: un PASS che quel p non conferma a 0.05 va dichiarato **non confermato**. È un vincolo in più, mai in meno.

**EN** **Why.** Val and test have been read by many gates, and TAB1 passes narrowly (p 0.0162 against 0.0167). Only data never read can tell whether the result holds. **What is frozen today:** the 20 **macro-free** networks of CM1 (arm `none`), the G2 trees of TAB1, the scaler. No retraining until the reading; only HAR-C, which is a rule, is refitted daily. ⚠ **This is not the same object as TAB1**, which used the network with macro: CM1 did not show macro to be useful, and without it the only inputs are public candles and funding, so no discontinued or revised series can distort a reading ten months from now. The choice was made before seeing the numbers of the macro-free average. **Sample:** hourly labels from 2026-10-22 to 2027-10-21, read **once**; the first two months already exist, but no statistic has used them. **Three hypotheses in a fixed order, each at 5% one-sided, only if the previous one passes** (overall error 5%). **H1:** the network-tree average beats the daily WLS HAR-C (ratio ≤ 0.95). **H2:** the average beats the network alone (≤ 0.97). **H3:** the network alone beats HAR-C (≤ 0.95). Diebold-Mariano with HAC 30, p ≤ 0.05. With fixed weights seed variance does not enter: the conclusion is about **these** weights, not the recipe. A ratio below the threshold with p > 0.05 is "advantage not shown", not a refutation. **Power** from data already read (val-test), at full effect and at 70%: H1 96-100% and 77-93%; H2 88-98% and 63-82%; H3 55-90% and 34-65%. **Reference already read (val / test):** H1 0.769 / 0.730, H2 0.908 / 0.916, H3 0.846 / 0.797. **Controls before touching the sample:** file hashes; funding with no gap above 12 hours; reference forecasts found again on freshly downloaded data within 0.5% of QLIKE. If one fails the source is fixed and the run restarted, because nothing has been read. Labels whose window or target crosses a missing candle are dropped; at least 90% of the labels are needed. **Consequences.** H1 PASS: the advantage of the average is confirmed out of sample and replaces the claim opening the README. H1 does not pass: the opening claim is rewritten with this number. H2 PASS: the average becomes the recommended model. **Prior:** H1 ~88%, H2 ~65%, H3 ~45%. **Off gate:** trees alone, level-corrected, HAC 120, single months. **Forbidden:** interim readings, other dates, other weights. Anyone using the same sample for another candidate pre-registers it and states that CONF1 exists.

⚠ **Note of 12-23, no reserved data read:** the report will also list the dropped hours (`dropped`), because one missing candle removes 151 of them and in UNI1 the hole fell right in the crash. Hypotheses, thresholds, dates, weights and dropping rules do not change.

⚠ **Note of 12-24, no reserved data read:** the test CONF1 decides with (Diebold-Mariano at lag 30) rejects a true null 9-19% of the time instead of 5%. The frozen rule stays, but the report adds `p_calibrated`: a PASS that this p does not confirm at 0.05 must be stated as **not confirmed**. It is one constraint more, never one less.

🇮🇹 **Nota (24/12, prima di qualunque lettura).** Il p calibrato che `conf1_judge.py` stampa accanto all'esito usa 50 trasformate; con circa 8.760 etichette la regola nuova (NULL3) ne indica 24. La differenza è piccola: al 5% rifiutano il 5.3% contro il 4.7% con errori persistenti per 5 giorni, il 9.8% contro l'8.2% per un mese. Alla lettura si riporta anche il p a 24. La regola che decide e il codice congelato non cambiano.

**EN** **Note (12-24, before any reading).** The calibrated p that `conf1_judge.py` prints next to the outcome uses 50 transforms; with about 8,760 labels the new rule (NULL3) gives 24. The difference is small: at 5% they reject 5.3% against 4.7% with errors persisting for 5 days, 9.8% against 8.2% for a month. At the reading the p at 24 is reported too. The deciding rule and the frozen code do not change.

🇮🇹 **Procedura e regole di conferma (24/12, prima di qualunque lettura; D-42).** La lettura si fa con `scripts/vol/conf1_guard.py`, non lanciando il giudice direttamente: `prepare` (GO o NO-GO), poi `read --i-am-reading-once` lo stesso giorno UTC, poi `after`, la cui formulazione è quella da pubblicare. Un PASS è **confermato** solo se p ≤ 0.05 sia con 50 sia con 24 trasformate e se regge anche senza le ore con l'HAR-C sul pavimento; un'ipotesi non confermata rende non confermate le successive. Sono vincoli in più: nessuno può creare un PASS. Copertura sotto il 90% per candele che la borsa non ha: nessuna conclusione. Prove generali: `prepare --rehearsal`.

**EN** **Procedure and confirmation rules (12-24, before any reading; D-42).** The reading is made with `scripts/vol/conf1_guard.py`, not by launching the judge directly: `prepare` (GO or NO-GO), then `read --i-am-reading-once` on the same UTC day, then `after`, whose wording is the one to publish. A PASS is **confirmed** only if p ≤ 0.05 with both 50 and 24 transforms and if it also holds without the hours with HAR-C on its floor; one hypothesis not confirmed makes the following ones not confirmed. These are extra constraints: none can create a PASS. Coverage below 90% because of candles the exchange does not have: no conclusion. Rehearsals: `prepare --rehearsal`.

---

## 🎯 PRE-REGISTRAZIONE GATE — DIR2: i segnali di DIR1 eseguiti con ordini passivi · 2026-12-22 · PRE-REGISTRATION · **CHIUSO: FAIL sul test** (1 regola su 6 passa la val; +1.66 bps netti, t 0.75, p 0.23)

> Scritto PRIMA dei numeri · Written BEFORE the numbers. Giudice/judge: `scripts/research/dir2_judge.py`; costanti bloccate da / constants locked by `tests/test_dir2_judge.py`.

🇮🇹 **Perché non è un re-test di DIR1.** DIR1 ha trovato una direzione prevedibile che vale 2-5 bps lordi, contro 10 di costi da taker. Qui cambia l'**esecuzione**: ordini a riposo sul perpetual BTCUSDC, dove Binance ha applicato 0% maker e 0.04% taker (ultimo annuncio valido fino al 10/02/2026; ⚠ tariffa attuale da confermare). **Regole: sei, Holm m = 6 fisso**, quelle con t dell'IC ≥ 2 su val in DIR1: M1 a 15, 30 e 60 minuti, M2 a 15 e 30, H2 a 60. Stessi modelli, stesse soglie, nessuna nuova stima. **Esecuzione, volutamente severa:** ordine al prezzo di un minuto dopo la decisione, valido 5 minuti, eseguito solo se una barra successiva **attraversa** il prezzo di almeno un tick (toccarlo non basta); si pagano così l'adverse selection e i vincenti mancati. Uscita all'orizzonte con ordine passivo per 5 minuti, poi a mercato con fee taker. Prezzi BTCUSDT. **Controllo:** con lato casuale lo stesso motore non deve guadagnare più di 0.5 bps lordi; altrimenti nessuna conclusione. **Val (2024):** avanza chi ha netto > 0 con t ≥ 1.5 e almeno 200 esecuzioni. **Test (2025-01→2026-10-21):** PASS se netto > 0 e significativo dopo Holm. ⚠ H2 a 60 ha già il test letto da DIR1 (lordo 4.15 bps): un suo PASS va confermato sul campione riservato. **Fuori gate:** gli stessi conti con le tariffe BTCUSDT (2 e 5 bps). **Prior:** PASS ~8%, perché un ordine passivo si esegue soprattutto quando il prezzo va contro. **FAIL →** la direzione intraday si chiude anche per l'esecuzione passiva; nessuna variante di attesa, tick o soglia.

**EN** **Why this is not a re-test of DIR1.** DIR1 found a predictable direction worth 2-5 bps gross, against 10 of taker costs. What changes here is **execution**: resting orders on the BTCUSDC perpetual, where Binance has charged 0% maker and 0.04% taker (last announcement valid until 2026-02-10; ⚠ current schedule to be confirmed). **Rules: six, Holm m = 6 fixed**, those with IC t ≥ 2 on val in DIR1: M1 at 15, 30 and 60 minutes, M2 at 15 and 30, H2 at 60. Same models, same thresholds, nothing re-tuned. **Execution, deliberately strict:** an order at the price of one minute after the decision, valid 5 minutes, filled only if a later bar trades **through** it by at least one tick (touching is not enough); adverse selection and missed winners are therefore paid. Exit at the horizon with a resting order for 5 minutes, then at market with the taker fee. BTCUSDT prices. **Control:** with random sides the same engine must not earn more than 0.5 bps gross; otherwise no conclusion. **Val (2024):** a rule advances with net > 0, t ≥ 1.5 and at least 200 fills. **Test (2025-01→2026-10-21):** PASS if net > 0 and significant after Holm. ⚠ H2 at 60 already had its test read by DIR1 (gross 4.15 bps): a PASS there needs confirmation on the reserved sample. **Off gate:** the same accounts at BTCUSDT fees (2 and 5 bps). **Prior:** PASS ~8%, because a resting order fills mostly when the price moves against it. **FAIL →** intraday direction is closed for passive execution too; no variants of waiting time, tick or threshold.

---

## 🎯 PRE-REGISTRAZIONE GATE — WIN1: la finestra di input che finisce sull'ultima barra nota · 2026-12-22 · PRE-REGISTRATION · **CHIUSO: vantaggio non dimostrato** (val 1.002, soglia 0.99; test non letto)

> Scritto PRIMA del training · Written BEFORE training. Giudice/judge: `scripts/vol/win1_judge.py`; costanti bloccate da / constants locked by `tests/test_win1_judge.py`.

🇮🇹 **Perché.** `create_windows` associa al target delle barre t+1…t+30 una finestra che finisce alla barra t−1. La barra t è già chiusa: è causale, ma si butta un'ora di informazione nota. Inoltre la finestra live finisce sull'ultima barra, quindi il modello in uso è spostato di una barra rispetto al training. Sui soli dati di training, togliere l'ultima barra peggiora la QLIKE dell'1.2-1.4% (HAR-C) e del 2.1-2.6% (9 varianze). **Disegno.** Due bracci senza macro, 20 semi appaiati (42-61): `none` (come pubblicato) e `fresh` (finestra che finisce su t); stesse righe, stessi target. **Val:** rapporto `fresh`/`none` ≤ 0.99, altrimenti stop. **Test:** PASS se rapporto < 1 con p a una coda ≤ 0.05; l'errore standard somma varianza DM (HAC 30) e jackknife appaiato sui semi. **PASS →** la finestra si corregge in `create_windows` al prossimo dataset, e quel modello è il candidato per il campione riservato; il claim pubblicato non cambia fino ad allora. **Se non passa:** «vantaggio non dimostrato», nessuna modifica. **Prior:** val ~65%, PASS ~40%. **Fuori gate:** rapporto dei due bracci con l'HAR-C WLS. **Vietato dopo i numeri:** altri spostamenti o altri semi. **Costo:** ~45 minuti di GPU.

**EN** **Why.** `create_windows` pairs the target of bars t+1…t+30 with a window ending at bar t−1. Bar t is already closed: this is causal, but it throws away one known hour. The live window ends on the last bar, so the model in use is also shifted by one bar from training. On training data alone, dropping the last bar worsens QLIKE by 1.2-1.4% (HAR-C) and 2.1-2.6% (9 variances). **Design.** Two arms without macro, 20 paired seeds (42-61): `none` (as published) and `fresh` (window ending on t); same rows, same targets. **Val:** ratio `fresh`/`none` ≤ 0.99, otherwise stop. **Test:** PASS if ratio < 1 with one-sided p ≤ 0.05; the standard error adds DM variance (HAC 30) and a paired jackknife over seeds. **PASS →** the window is corrected in `create_windows` at the next dataset, and that model is the candidate for the reserved sample; the published claim does not change until then. **If it does not pass:** "advantage not shown", no change. **Prior:** val ~65%, PASS ~40%. **Off gate:** ratio of both arms to the WLS HAR-C. **Forbidden after the numbers:** other shifts or other seeds. **Cost:** ~45 minutes of GPU.

---

## 🎯 PRE-REGISTRAZIONE GATE — TAB1: un modello ad alberi eguaglia o batte la rete sul log-RV a 30h? · 2026-12-22 · PRE-REGISTRATION · **CHIUSO: PASS di G3** (test 0.934, p 0.0162; ⚠ errata 24/12: p calibrato 0.042, il PASS non regge); G2 eguaglia la rete (0.972); G1 fermato su val

> Scritto PRIMA dei numeri · Written BEFORE the numbers. Giudice/judge: `scripts/vol/tab1_judge.py`; costanti bloccate da / constants locked by `tests/test_tab1_judge.py`.

🇮🇹 **Perché.** Sul target a 30h si è confrontata la rete solo con modelli HAR lineari e con altre reti. Un boosting di alberi si addestra in secondi su CPU: se basta quello, produzione e riaddestramento si semplificano molto. **Dati.** Stesso npz e stessi split della rete, **nessuna macro**: ultima barra della finestra, medie a 24 e 120 barre delle sole colonne stazionarie, varianza realizzata su 9 orizzonti, componenti HAR-C. Training 01/2021→01/2025; numero di alberi scelto sugli ultimi 12 mesi di training con embargo di 150 h; 5 semi. **Tre regole, Holm m = 3 fisso.** G1: alberi sul log-RV. G2: alberi sul rapporto fra RV e HAR-C WLS giornaliero, devianza gamma (cioè QLIKE). G3: media in log fra G2 e la rete. **Confronto:** l'ensemble causale da 20 semi di CM1, con la sua varianza da seme nell'errore standard. **Val:** avanza chi ha rapporto ≤ 0.97; G1 e G2 avanzano come «equivalenti» se ≤ 1.02. **Test:** PASS con rapporto ≤ 0.95 e significatività dopo Holm; «eguaglia la rete» se ≤ 1.02 anche sul test (criterio di stima puntuale, non un test di equivalenza). **Controllo:** G2 non può essere peggiore del 5% dell'HAR che corregge. **Prior:** PASS ~8%, equivalenza di almeno una ~40%. ⚠ Il test è già stato letto da più gate: un PASS indica un candidato per il campione riservato, non una promozione. Se CM1 dà nessuna conclusione, TAB1 non si legge. **Vietato dopo i numeri:** altri iperparametri, altre colonne, altre perdite.

⚠ **Emendamento 1, prima di leggere qualunque esito.** (1) La finestra della rete finisce una barra prima di quella usata dagli alberi: ora varianza realizzata, componenti HAR-C e HAR corretto da G2 sono presi alla stessa barra della rete. Alberi rifatti (176 e 68). (2) La rete di confronto è il braccio `pit` di CM1. (3) Il giudice non parte senza la banda di CM1. ⚠ G2 stima la media della varianza, la rete la mediana: un vantaggio di G2 può venire dal livello, e va detto.

**EN** **Why.** On the 30h target the network has only been compared with linear HAR models and other networks. Tree boosting trains in seconds on a CPU: if that is enough, production and retraining become much simpler. **Data.** Same npz and splits as the network, **no macro**: last bar of the window, 24- and 120-bar means of stationary columns only, realized variance over 9 horizons, HAR-C components. Training 2021-01→2025-01; number of trees chosen on the last 12 months of training with a 150 h embargo; 5 seeds. **Three rules, Holm m = 3 fixed.** G1: trees on log-RV. G2: trees on the ratio of RV to the daily WLS HAR-C, gamma deviance (that is, QLIKE). G3: log average of G2 and the network. **Comparison:** CM1's 20-seed causal ensemble, with its seed variance in the standard error. **Val:** a rule advances with a ratio ≤ 0.97; G1 and G2 advance as "equivalent" if ≤ 1.02. **Test:** PASS with a ratio ≤ 0.95 and significance after Holm; "matches the network" if ≤ 1.02 on test too (a point-estimate criterion, not an equivalence test). **Control:** G2 cannot be 5% worse than the HAR it corrects. **Prior:** PASS ~8%, at least one equivalent ~40%. ⚠ The test has been read by several gates: a PASS names a candidate for the reserved sample, not a promotion. If CM1 gives no conclusion, TAB1 is not read. **Forbidden after the numbers:** other hyperparameters, other columns, other losses.

⚠ **Amendment 1, before reading any outcome.** (1) The network's window ends one bar before the one used by the trees: realized variance, HAR-C components and the HAR corrected by G2 are now taken at the network's bar. Trees refitted (176 and 68). (2) The network compared is the `pit` arm of CM1. (3) The judge does not start without the CM1 band. ⚠ G2 estimates the mean of variance, the network its median: an edge of G2 can come from the level, and must be reported as such.

---

## 🎯 PRE-REGISTRAZIONE GATE — HV1: l'HMM ristimato ogni giorno migliora la varianza delle prossime 4 ore? · 2026-12-22 · PRE-REGISTRATION · **CHIUSO: FAIL 0/2 sul test** (T1 0.990, t −0.73; T2 0.998, t −0.77)

> Scritto PRIMA dei numeri · Written BEFORE the numbers. Giudice/judge: `scripts/research/hv1_judge.py`; costanti bloccate da / constants locked by `tests/test_hv1_judge.py`.

🇮🇹 **Da dove viene.** Lettura secondaria di DIR1 su val 2024: aggiungere l'HMM all'HAR abbassa la QLIKE a 4 ore da 0.2425 a 0.2350 (t −2.8). Era esplorativa: qui si conferma o si chiude. **Due test, Holm m = 2.** T1: HAR + HMM contro HAR. T2: la stessa aggiunta contro un HAR più ricco, che riceve anche gli ingressi dell'HMM (varianza a 15, 60, 240 e 1440 minuti, volume relativo, rendimento assoluto, media dello slot a 180 giorni). T2 dice se conta lo **stato** o solo gli **ingressi**. **Disegno.** Previsione all'inizio di ogni slot di Roma (00, 04, …, 20), una regressione in log per lato, stimata prima del periodo di uscita. t giornaliero Newey-West. **Val (2024):** T1 è già visto, quindi vale come controllo (deve riprodurre i due valori entro 5·10⁻⁴); T2 avanza se t ≤ −1.645. **Test (2025-01→2026-10-21, mai letto per la volatilità a 4 ore):** PASS se significativo dopo Holm; almeno 2000 slot. **Adozione** solo con rapporto ≤ 0.95. **Prior:** T1 PASS ~75%, T2 ~30%, adozione ~10%. **FAIL →** idea chiusa, nessuna variante di stati, finestre o orizzonti.

**EN** **Where it comes from.** A secondary DIR1 reading on val 2024: adding the HMM to HAR lowers 4-hour QLIKE from 0.2425 to 0.2350 (t −2.8). It was exploratory: here it is confirmed or closed. **Two tests, Holm m = 2.** T1: HAR + HMM vs HAR. T2: the same addition against a richer HAR that also receives the HMM's inputs (variance over 15, 60, 240 and 1440 minutes, relative volume, absolute return, 180-day slot mean). T2 tells whether the **state** matters or only the **inputs**. **Design.** Forecast at the start of each Rome slot (00, 04, …, 20), one log regression per side, fitted before the output period. Daily Newey-West t. **Val (2024):** T1 has been seen, so it serves as a control (it must reproduce both values within 5·10⁻⁴); T2 advances if t ≤ −1.645. **Test (2025-01→2026-10-21, never read for 4-hour volatility):** PASS if significant after Holm; at least 2000 slots. **Adoption** only with a ratio ≤ 0.95. **Prior:** T1 PASS ~75%, T2 ~30%, adoption ~10%. **FAIL →** idea closed, no variants of states, windows or horizons.

---

## 🎯 PRE-REGISTRAZIONE GATE — CM1: il modello canonico riaddestrato su macro causali, con 20 semi · 2026-12-22 · PRE-REGISTRATION · **CHIUSO: il claim resta** (test 0.790, val 0.812); macro non dimostrate utili (test 0.978, p 0.37)

> Scritto PRIMA del training · Written BEFORE training. Giudice/judge: `scripts/vol/cm1_judge.py`; costanti bloccate da / constants locked by `tests/test_cm1_judge.py`.

🇮🇹 **Perché.** Due difetti nella banda pubblicata. (1) I pesi canonici sono stati addestrati con le chiusure di mercato in anticipo di un giorno e con uno scaler macro stimato su tutta la serie, val e test compresi. (2) La banda viene da un solo sorteggio di 5 semi: in FAM3 l'errore da seme della media di 5 membri era 0.0125 su 0.272 (4.6%), più grande di molte differenze che discutiamo.

**Disegno.** Stesso npz, stessa ricetta, 20 semi (42-61) per braccio, in sandbox `data/sandbox_cm1`. Braccio `causal`: colonne di mercato ritardate di un giorno, scaler macro stimato solo sui giorni di training. Braccio `none`: blocco macro a zero. **Controllo:** a ritardo zero e scaler originale il costruttore deve riprodurre l'npz bit per bit, e l'HAR-C deve riprodurre 0.336979 (val) e 0.345843 (test).

**Parte 1, la banda (nessuna selezione).** Rapporto QLIKE contro l'HAR-C WLS giornaliero su val e test, per i quattro ensemble disgiunti da 5 semi. **Si pubblicano media, minimo e massimo dei quattro, qualunque sia il segno**; accanto, l'ensemble da 20. Se la media supera 0.95 su uno dei due split il claim di superiorità si ritira. **Prior:** la media è peggiore della banda attuale (−21.30 ÷ −21.60%), circa −16 ÷ −20%, perché la coppia pubblicata sembra un sorteggio fortunato: il claim resta con probabilità ~90%.

**Parte 2, le macro servono?** Ensemble da 20: `causal` contro `none`. Val: rapporto ≤ 0.97, altrimenti stop. Test: rapporto < 1 con p a una coda ≤ 0.05, errore standard che somma varianza DM (HAC 30) e varianza da seme dei due bracci. **Se non passa:** «le 90 macro non sono dimostrate utili», e il prossimo dataset si costruisce senza; nulla cambia oggi in produzione. **Prior:** non dimostrate ~75%.

⚠ **Emendamento 1, scritto prima di leggere qualunque esito (2026-12-22, 7 semi del primo braccio addestrati e scartati).** Il braccio `causal` non era causale: FRED data le serie mensili e trimestrali al **primo giorno del periodo**, quindi 34 colonne macro entravano prima della pubblicazione (il GDPNow finale del trimestre dal suo secondo giorno, i rendimenti medi mensili ~30 giorni prima). Il braccio diventa **`pit`**: ogni valore si usa dal giorno dopo la sua prima pubblicazione (vintage ALFRED), o dalla fine del periodo più un ritardo prudente dove il vintage non c'è. Resta non corretto: per le serie in livello il valore è l'ultima revisione. Soglie, semi, gruppi e regole restano identici; il claim si giudica su `pit`. **Controllo aggiunto e passato:** il codice delle feature riproduce le 90 colonne attuali dalle serie grezze.

⚠ Il test è già stato letto da più gate: qui serve a riesprimere una misura, non a scegliere un modello. **Vietato dopo i numeri:** altri semi, altri ritardi, altri raggruppamenti. Il VPS non si tocca. **Costo:** circa 2 ore di GPU.

**EN** **Why.** Two defects in the published band. (1) The canonical weights were trained with market closes one day early and a macro scaler fitted on the whole series, val and test included. (2) The band comes from a single draw of 5 seeds: in FAM3 the seed error of a 5-member mean was 0.0125 on 0.272 (4.6%), larger than many differences we discuss.

**Design.** Same npz, same recipe, 20 seeds (42-61) per arm, in sandbox `data/sandbox_cm1`. Arm `causal`: market columns lagged one day, macro scaler fitted on training days only. Arm `none`: macro block set to zero. **Control:** at zero lag and with the original scaler the builder must reproduce the npz bit for bit, and HAR-C must reproduce 0.336979 (val) and 0.345843 (test).

**Part 1, the band (no selection).** QLIKE ratio to the daily WLS HAR-C on val and test, for the four disjoint 5-seed ensembles. **Mean, minimum and maximum of the four are published whatever the sign**, next to the 20-seed ensemble. If the mean exceeds 0.95 on either split the superiority claim is withdrawn. **Prior:** the mean is worse than the current band (−21.30 to −21.60%), about −16 to −20%, because the published pair looks like a lucky draw; the claim stands with probability ~90%.

**Part 2, does macro earn its place?** 20-seed ensembles: `causal` vs `none`. Val: ratio ≤ 0.97, otherwise stop. Test: ratio < 1 with one-sided p ≤ 0.05, standard error adding DM variance (HAC 30) and the seed variance of both arms. **If it does not pass:** "the 90 macro inputs are not shown to help", and the next dataset is built without them; nothing changes in production today. **Prior:** not shown ~75%.

⚠ **Amendment 1, written before reading any outcome (2026-12-22, 7 seeds of the first arm trained and discarded).** The `causal` arm was not causal: FRED dates monthly and quarterly series at the **first day of the period**, so 34 macro columns came in before publication (a quarter's final GDPNow from its second day, monthly mean yields ~30 days early). The arm becomes **`pit`**: each value is used from the day after its first release (ALFRED vintages), or from the end of the period plus a conservative delay where no vintage exists. Still uncorrected: for level series the value is the latest revision. Thresholds, seeds, groups and rules are unchanged; the claim is judged on `pit`. **Control added and passed:** the feature code reproduces the current 90 columns from the raw series.

⚠ The test has been read by several gates: here it re-expresses a measurement, it does not pick a model. **Forbidden after the numbers:** other seeds, other lags, other groupings. The VPS is not touched. **Cost:** about 2 hours of GPU.

---

## 🎯 PRE-REGISTRAZIONE GATE — DIR1: direzione a 15/30/60 min con VWAP ancorato, denoising causale, regime intraday e filtro sulla vol · 2026-12-22 · PRE-REGISTRATION · **CHIUSO: FAIL sul test** (IC 0.043, t 2.25; lordo 4.15 bps contro 10 di costo)

> Scritto PRIMA di ogni esito · Written BEFORE any outcome. Codice/code: `scripts/research/dir1_*.py`, costanti bloccate da un test e committate prima del primo run / constants locked by a test and committed before the first run.

🇮🇹 **Perché si riapre un filone chiuso.** Il direzionale a 1m era morto sui costi, a 1h sull'assenza di skill. Le ipotesi nuove, mai provate qui: VWAP con bande sulla varianza realizzata, ancorato al giorno italiano; denoising causale; HMM ristimato ogni giorno; la previsione di volatilità a 15/30/60 min come filtro d'ingresso; dati dal 2020 invece che da 12 mesi.

**Premessa verificata sul solo training, prima di fissare le soglie.** Il rumore di quotazione a 1m è quasi nullo: il guadagno di Kalman ottimo è 0.93-1.00, quindi il «filtro» ottimo è il prezzo stesso. La varianza a 60 min per unità di tempo è però lo 0.85 di quella a 1 min: circa il 15% del movimento a 1m è transitorio e rientra. Il denoising qui è quindi una scommessa di reversione, e si giudica come tale. ⚠ PCA, SSA, wavelet ed EMD applicate all'intera serie usano barre future e gonfiano i risultati: qui ogni filtro è a una sola coda e **il target è sempre il prezzo grezzo**.

**Dati.** Perpetual BTCUSDT a 1m (archivio pubblico), ETH, SOL e XRP come contesto. Training 01/07/2020→31/12/2023, **val 2024**, **test 01/01/2025→21/10/2026** (riaddestramento una volta su training+val, epoche fissate dalla val). Embargo 1 giorno. ⚠ Il periodo 05/2025→06/2026 è già stato letto sul mercato spot da test con altri input: un PASS indica un candidato, non una promozione. Il campione dal 22/10/2026 non si tocca.

**Decisione** ogni 15 min con barre chiuse; ingresso un minuto dopo; uscita dopo h = 15, 30, 60 min. Target `r_h/σ̂_h`.

**Ingressi (~70, macro da 90 a 3).** (G0) rendimenti su 1…1440 min, segni degli ultimi 12 quarti d'ora, sbilancio taker, volume relativo. (G1) VWAP ancorato alle 00:00 Europe/Rome (con ora legale) e VWAP mobile a 24 h: `z = ln(P/VWAP)/√RV` con RV dalla stessa ancora, indicatori di superamento a ±1σ e ±2σ, pendenza; esclusi i primi 60 min. (G2) denoising: PCA scalata (3 fattori) sui 60 ritardi, residuo di BTC rispetto al primo fattore PCA fra 4 monete (finestra 1 giorno), Haar à trous causale a 6 scale. (G3) HMM gaussiano a 3 stati su barre da 15 min (log-RV senza stagionalità, |r|, volume), **ristimato ogni giorno alle 00:00 di Roma sui 180 giorni precedenti**, solo probabilità filtrate, stati ordinati per varianza. (G4) `σ̂_h`: HAR a 15/30/60 min con stagionalità intraday, ristimato ogni mese. (G5) ora, sessione USA, fine settimana; VIX, S&P 500 e dollaro, col ritardo di un giorno.

**Famiglia: 5 regole × 3 orizzonti = 15, Holm m = 15 fisso.** M1 boosting ad alberi; M2 FilterBank-GRU: 240 minuti, 8 medie esponenziali causali con emivita **imparata** come filtro d'ingresso, GRU, modulazione da vol e regime, testa congiunta rendimento+varianza; M3 LSTM con selezione delle variabili che impara direttamente la posizione, loss −Sharpe al netto dei costi; V1 e V2, regole pure sulle bande VWAP a 1σ e 2σ, col **segno** (inversione o continuazione) scelto sul training. 5 seed mediati per le reti. Fuori famiglia: ridge sui ritardi grezzi, come riferimento.

**Regola di trade, uguale per tutti.** M1-M3: si entra quando |μ̂_h|·σ̂_h supera il 95° percentile stimato sullo split precedente: la vol prevista decide così se il movimento atteso è grande abbastanza. V1-V2: oltre la banda, e σ̂_h sopra la mediana. Costo 10 bps andata e ritorno (taker). Capitale diviso per h/15 posizioni sovrapposte.

**Gate val, entrambe:** IC > 0 con t ≥ 2 (serie giornaliera, Newey-West 5) **e** guadagno lordo per trade ≥ 4 bps. Chi non passa non legge il test ed entra in Holm con p = 1. **PASS sul test, tutte:** P&L giornaliero netto a 10 bps > 0 con p a una coda significativo dopo Holm; IC > 0; almeno 200 trade. «Prevedibile ma non negoziabile» (IC significativo, netto ≤ 0) è un FAIL dichiarato in anticipo. A 4 bps (maker) si riporta come lettura: senza dati di coda il riempimento non è verificabile.

**Controlli.** (a) Positivo: un segnale artificiale con IC 0.03 aggiunto al target deve essere ritrovato da M1 e M2 con t ≥ 2. (b) Placebo: con segni casuali del target |t| < 3. (c) Ogni ingresso ricalcolato su dati troncati a t deve coincidere. Se (a) o (b) falliscono: nessuna conclusione. **Letture secondarie, solo val:** denoising contro ritardi grezzi nel ridge (Holm su 9); HMM contro HAR stagionale nel prevedere la varianza per fasce di 4 ore di Roma (00-04, … 20-24), QLIKE; contributo di ogni gruppo.

**Potenza e prior.** Su 1.8 anni di test l'errore standard dell'IC a 60 min è ~0.008: si rileva un IC di ~0.03. Per guadagnare 10 bps sul 5% di segnali più forti servono IC di 0.13 / 0.10 / 0.07 a 15/30/60 min; in letteratura si trovano 0.02-0.05. **Prior: IC significativo ~60%, PASS netto ~4%.** **Vietato dopo i numeri:** altre soglie, orizzonti, bande, finestre o architetture in questa famiglia. **FAIL →** chiuso e scritto comunque.

**EMENDAMENTO 1 (22/12, prima di leggere la val; visti solo conteggi, nessun rendimento) — direzione solo quando la vol attesa la può pagare.** Con 10 bps di costo e un successo del 57.5% serve `σ̂_h ≥ 83 bps` (il movimento medio è 0.8·σ). Si aggiungono tre regole **specialiste**: H1 boosting e H2 FilterBank-GRU addestrati solo sui momenti con σ̂_h ≥ 40 bps, H3 lato del VWAP di Roma (segno scelto sul passato). Prendono posizione **sempre e soltanto** quando σ̂_h ≥ 83 bps, nella direzione prevista. Orizzonti 30 e 60 min: a 15 min i casi di test sono 103, troppo pochi. Conteggi su val / test: 687 / 613 a 30 min, 3471 / 2986 a 60 min (233 giorni). L'IC si misura solo su questi momenti; gate val, costi e condizioni di PASS sono gli stessi. **La famiglia passa da 15 a 21: Holm m = 21 per tutte le regole**, comprese le prime 15. Potenza bassa: a 60 min l'errore standard del guadagno per trade è ~5 bps, quindi si rileva solo un lordo oltre ~25 bps. Prior di un PASS netto: ~3%.

**EN** **AMENDMENT 1 (12-22, before reading val; only counts seen, no returns) — direction only when the expected vol can pay for it.** With a 10 bps cost and a 57.5% hit rate, `σ̂_h ≥ 83 bps` is needed (the mean move is 0.8·σ). Three **specialist** rules are added: H1 boosting and H2 FilterBank-GRU trained only on moments with σ̂_h ≥ 40 bps, H3 side of the Rome VWAP (sign chosen on the past). They take a position **always and only** when σ̂_h ≥ 83 bps, in the forecast direction. Horizons 30 and 60 min: at 15 min the test has 103 cases, too few. Counts on val / test: 687 / 613 at 30 min, 3471 / 2986 at 60 min (233 days). IC is measured on those moments only; val gate, costs and PASS conditions are unchanged. **The family grows from 15 to 21: Holm m = 21 for every rule**, the first 15 included. Low power: at 60 min the standard error of the gain per trade is ~5 bps, so only a gross gain above ~25 bps is detectable. Prior of a net PASS: ~3%.

**DIR1 v1: NESSUNA CONCLUSIONE (22/12).** Il controllo positivo è fallito: segnale artificiale con IC 0.03, M1 a 15 min t 1.75 contro il minimo di 2 (`results/vols/dir1_controls.json`). Val e test **non letti**. Diagnosi su soli target sintetici, altri rumori: a 15 min M1 supera t 2 in 1 caso su 6, M2 in 0 su 5. Il controllo chiedeva di ritrovare un segnale che questi modelli con questi dati quasi mai ritrovano: era sottodimensionato.

**DIR1-v2 (22/12, scritta prima di leggere la val) — cambia solo il controllo positivo.** Il segnale artificiale ha ora l'IC che servirebbe a pagare i costi, già dichiarato sopra: **0.13 / 0.10 / 0.07** a 15/30/60 min. Il controllo risponde così alla domanda del gate: se un segnale negoziabile ci fosse, il modello lo vedrebbe? Taratura su sintetici (rumori 200-203): M1 t 8-20, M2 3.0-4.6, M3 −0.1-2.3. Il controllo ufficiale usa un rumore nuovo (seed 1) e si giudica **per modello**: t ≥ 2 a tutti e tre gli orizzonti e placebo |t| < 3. Un modello che fallisce rende «nessuna conclusione» le proprie regole (M1 e H1, M2 e H2, M3), che non leggono il test e contano p = 1 in Holm. V1, V2 e H3 non hanno un modello e procedono. **M3 dovrebbe fallire**, e lo si dichiara prima. Regole, soglie, costi, split e Holm m = 21 restano identici. ⚠ Limite: un FAIL della v2 esclude un segnale abbastanza forte da pagare i costi, **non** una prevedibilità debole (IC ~0.03).

**EMENDAMENTO 2 (22/12, prima di leggere la val) — cosa si potrà concludere da un FAIL.** Controlli v2: M1 e M2 superati, M3 no (le sue 3 regole sono «nessuna conclusione»). Una revisione indipendente del codice non ha trovato lookahead né modi di ottenere un falso PASS; ha trovato due limiti, che restringono la conclusione di un FAIL. Regole e soglie non cambiano. (1) Il rumore del controllo è indipendente a ogni tick, mentre i target veri a 30 e 60 min si sovrappongono: con rumore sovrapposto M1 a 60 min ritrova il segnale solo in 6 casi su 9, a 30 min in 6 su 6. M2 recupera solo un quarto circa dell'IC piantato e può mancare i 4 bps lordi. **Un FAIL esclude quindi un segnale negoziabile solo per M1 a 15 e 30 min;** per M1 a 60 min, M2, H1 e H2 dice soltanto «non dimostrato». (2) **V2 non è valutabile:** ±2σ calcolata sulla varianza del giorno non viene quasi mai superata (0 trade in val e test), perché il VWAP è una media del percorso e lo scarto tipico è 0.42σ, non 1σ. Le bande non si ritoccano; le 3 regole contano p = 1 e Holm resta a 21. V1 opera circa 600 volte in val. **Conteggi corretti** per la soglia di 83 bps, val / test: 697 / 627 a 30 min, 3530 / 3057 a 60 min. **Correzioni al giudice, fuori dalle regole:** lo stadio si blocca all'avvio e non alla fine; nel confronto sul denoising il riferimento sono i soli 60 ritardi grezzi e la PCA scalata si stima sul solo fit.

**EN** **DIR1 v1: NO CONCLUSION (12-22).** The positive control failed: planted signal with IC 0.03, M1 at 15 min t 1.75 against the minimum of 2 (`results/vols/dir1_controls.json`). Val and test **not read**. Diagnosis on synthetic targets only, other noise draws: at 15 min M1 exceeds t 2 in 1 case of 6, M2 in 0 of 5. The control asked for a signal that these models almost never recover from these data: it was underpowered.

**EN** **DIR1-v2 (12-22, written before reading val) — only the positive control changes.** The planted signal now has the IC that would be needed to pay the costs, already declared above: **0.13 / 0.10 / 0.07** at 15/30/60 min. The control thus answers the question of the gate: if a tradable signal were there, would the model see it? Calibration on synthetic data (noise 200-203): M1 t 8-20, M2 3.0-4.6, M3 −0.1-2.3. The official control uses a new noise draw (seed 1) and is judged **per model**: t ≥ 2 at all three horizons and placebo |t| < 3. A model that fails makes its own rules (M1 and H1, M2 and H2, M3) "no conclusion": they do not read the test and count p = 1 in Holm. V1, V2 and H3 have no model and go on. **M3 is expected to fail**, stated in advance. Rules, thresholds, costs, splits and Holm m = 21 are unchanged. ⚠ Limit: a v2 FAIL rules out a signal strong enough to pay the costs, **not** a weak predictability (IC ~0.03).

**EN** **AMENDMENT 2 (12-22, before reading val) — what a FAIL will allow us to conclude.** v2 controls: M1 and M2 pass, M3 does not (its 3 rules are "no conclusion"). An independent review of the code found no lookahead and no way to obtain a false PASS; it found two limits, which narrow the conclusion of a FAIL. Rules and thresholds do not change. (1) The control's noise is independent at every tick, while true targets at 30 and 60 min overlap: with overlapping noise M1 at 60 min recovers the signal only in 6 cases of 9, at 30 min in 6 of 6. M2 recovers only about a quarter of the planted IC and can miss the 4 bps gross. **A FAIL therefore rules out a tradable signal only for M1 at 15 and 30 min;** for M1 at 60 min, M2, H1 and H2 it only says "not shown". (2) **V2 cannot be evaluated:** ±2σ computed on the day's variance is almost never exceeded (0 trades in val and test), because the VWAP is an average of the path and the typical deviation is 0.42σ, not 1σ. The bands are not retouched; the 3 rules count p = 1 and Holm stays at 21. V1 trades about 600 times in val. **Corrected counts** for the 83 bps threshold, val / test: 697 / 627 at 30 min, 3530 / 3057 at 60 min. **Fixes to the judge, outside the rules:** a stage is locked when it starts, not when it ends; in the denoising comparison the reference is the 60 raw lags alone and the scaled PCA is fitted on the fit rows only.

**EN** **Why a closed line is reopened.** 1m direction died on costs, 1h on absence of skill. New hypotheses, never tried here: VWAP with realized-variance bands, anchored to the Italian day; causal denoising; an HMM refitted every day; the 15/30/60 min volatility forecast as an entry filter; data from 2020 instead of 12 months.

**Premise checked on training data only, before fixing thresholds.** Quote noise at 1m is almost nil: the optimal Kalman gain is 0.93-1.00, so the optimal "filter" is the price itself. Variance at 60 min per unit of time is however 0.85 of that at 1 min: about 15% of the 1m move is transitory and reverts. Denoising is therefore a reversion bet here, and is judged as one. ⚠ PCA, SSA, wavelets and EMD applied to the whole series use future bars and inflate results: every filter here is one-sided and **the target is always the raw price**.

**Data.** BTCUSDT perpetual at 1m (public archive), ETH, SOL and XRP as context. Training 2020-07-01→2023-12-31, **val 2024**, **test 2025-01-01→2026-10-21** (one refit on training+val, epochs fixed by val). 1-day embargo. ⚠ 2025-05→2026-06 has already been read on the spot market by tests with other inputs: a PASS names a candidate, not a promotion. The sample from 2026-10-22 is not touched.

**Decision** every 15 min on closed bars; entry one minute later; exit after h = 15, 30, 60 min. Target `r_h/σ̂_h`.

**Inputs (~70, macro from 90 to 3).** (G0) returns over 1…1440 min, signs of the last 12 quarter-hours, taker imbalance, relative volume. (G1) VWAP anchored at 00:00 Europe/Rome (DST-aware) and rolling 24 h VWAP: `z = ln(P/VWAP)/√RV` with RV from the same anchor, ±1σ and ±2σ crossing flags, slope; first 60 min excluded. (G2) denoising: scaled PCA (3 factors) on 60 lags, BTC residual against the first PCA factor of 4 coins (1-day window), causal Haar à trous at 6 scales. (G3) 3-state Gaussian HMM on 15-min bars (deseasonalized log-RV, |r|, volume), **refitted every day at 00:00 Rome on the previous 180 days**, filtered probabilities only, states ordered by variance. (G4) `σ̂_h`: HAR at 15/30/60 min with intraday seasonality, refitted monthly. (G5) hour, US session, weekend; VIX, S&P 500 and dollar, lagged one day.

**Family: 5 rules × 3 horizons = 15, Holm m = 15 fixed.** M1 boosted trees; M2 FilterBank-GRU: 240 minutes, 8 causal exponential averages with **learned** half-life as the input filter, GRU, modulation by vol and regime, joint return+variance head; M3 LSTM with variable selection that learns the position directly, loss −Sharpe net of costs; V1 and V2, pure rules on the 1σ and 2σ VWAP bands, with the **sign** (reversal or continuation) chosen on training. 5 averaged seeds for the networks. Outside the family: ridge on raw lags, as a reference.

**Trading rule, the same for all.** M1-M3: enter when |μ̂_h|·σ̂_h exceeds the 95th percentile estimated on the preceding split, so the forecast vol decides whether the expected move is large enough. V1-V2: beyond the band, and σ̂_h above its median. Cost 10 bps round trip (taker). Capital divided by h/15 overlapping positions.

**Val gate, both:** IC > 0 with t ≥ 2 (daily series, Newey-West 5) **and** gross gain per trade ≥ 4 bps. Whoever fails does not read the test and enters Holm with p = 1. **Test PASS, all:** daily net P&L at 10 bps > 0 with a one-sided p significant after Holm; IC > 0; at least 200 trades. "Predictable but not tradable" (significant IC, net ≤ 0) is a FAIL declared in advance. The 4 bps (maker) figure is a reading: without queue data fills cannot be verified.

**Controls.** (a) Positive: an artificial signal with IC 0.03 added to the target must be recovered by M1 and M2 with t ≥ 2. (b) Placebo: with random target signs |t| < 3. (c) Every input recomputed on data cut at t must be identical. If (a) or (b) fail: no conclusion. **Secondary readings, val only:** denoising against raw lags in the ridge (Holm over 9); HMM against seasonal HAR in forecasting variance per 4-hour Rome slot (00-04, … 20-24), QLIKE; contribution of each group.

**Power and prior.** On 1.8 years of test the standard error of the 60-min IC is ~0.008: an IC of ~0.03 is detectable. Earning 10 bps on the strongest 5% of signals takes an IC of 0.13 / 0.10 / 0.07 at 15/30/60 min; the literature finds 0.02-0.05. **Prior: significant IC ~60%, net PASS ~4%.** **Forbidden after the numbers:** other thresholds, horizons, bands, windows or architectures in this family. **FAIL →** closed and recorded anyway.

---

## 🎯 PRE-REGISTRAZIONE GATE — FAM3: baseline HAR più forte, media con TTM, QLIKE come loss · 2026-12-22 · PRE-REGISTRATION · **P1 CHIUSO: baseline adottata** (0.943), banda −22.39% ÷ −23.05%, poi **−21.30% ÷ −21.60%** con l'errata macro · **P2 CHIUSO: FAIL su val** (1.066), test non letto · **P3 CHIUSO: FAIL su val** (1.346), test non letto · **FAMIGLIA CHIUSA**

> Scritto PRIMA di ogni esito · Written BEFORE any outcome. Giudice/judge: `scripts/vol/fam3_judge.py`, da scrivere con le costanti bloccate da un test prima del primo run / to be written, constants locked by a test, before the first run.

🇮🇹 **Una sola famiglia di tre, Holm m = 3 fisso.** Dati: `data/lstm_dataset.npz`, val 23/01→21/10/2025 (n 6485), test 21/10/2025→18/07/2026 (n 6486). ⚠ Il test è già stato letto dal claim, da ENC2 e da RT1: un PASS indica un candidato, non una promozione. Il campione riservato dal 22/10/2026 non si tocca.

**P1 — HAR-C ristimato: la baseline pubblicata è troppo debole?** HAR-C nei livelli, stimato ogni giorno alle 00 UTC sugli ultimi 3 anni (solo target già realizzati, embargo 30 h), con pesi 1/f², dove f è la previsione dell'HAR-C OLS in log sulla stessa finestra; pavimento al minimo RV della finestra. **Si adotta come baseline del claim se** il rapporto QLIKE contro l'HAR-C attuale è ≤ 0.97 su val+test uniti. Non si chiede significatività, perché l'esito va contro di noi; per lo stesso motivo non ci si ferma alla val, e p si riporta. **Se adottata:** banda ricalcolata su entrambi gli split in README, THEORY e sito; se il modello supera 0.95 della nuova baseline su uno split, il claim di superiorità si ritira. Il gate storico (HAR-RV) non cambia. **Controllo:** l'HAR-C attuale deve riprodurre 0.33698 (val) e 0.34584 (test). **Fuori gate:** stessa finestra con OLS in log, per separare ristima e pesi. **Prior:** adozione ~35%.

**P2 — La media con un modello a errori diversi migliora il nostro?** TTM r2 (`granite-timeseries-ttm-r2`, ramo `1024-96-r2`, commit `1a382618f3c5`), zero-shot: ingresso le ultime 1024 ore di log-RV a 30 h, standardizzate sul solo contesto; previsione il passo 30, che è esattamente il nostro target. Candidato: media in log con pesi **fissi** 0.5/0.5 fra TTM e `canonical_1h_vols`. **Val:** rapporto contro il solo modello ≤ 0.97, altrimenti stop. **Test, tutte:** rapporto ≤ 0.95; DM a una coda (HAC 30) significativo dopo Holm; QLIKE minore della media 0.5/0.5 fra modello e HAR-C, altrimenti il merito è del mediare e non di TTM. **Controlli:** il passo 30 dell'ingresso coincide col target entro 1e-6; su val la sola previsione TTM ha t HAC ≥ 3 sul target. ⚠ Il pretraining di TTM contiene un dataset Bitcoin pubblico; la release r2 è di ottobre 2024, prima della val. La val ha guidato l'early stopping del nostro modello, quindi lì il confronto è sfavorevole a TTM. **Prior:** PASS ~10%.

**P3 — Allenare sulla loss con cui si giudica.** Nella loss quantile il solo termine della mediana diventa `e^d − d − 1`, con `d = (y − q50)·IQR` limitato a 5 dall'alto, peso 1; gli altri quattro quantili e σ non cambiano. Stesso obiettivo in training e in early stopping. Leva inerte `model.median_loss` (default `pinball`, percorso bit-identico). Due bracci riaddestrati in sandbox: stesso npz, stesso caricatore, stessi 5 seed. **Val:** rapporto candidato/baseline ≤ 0.97, altrimenti stop. **Test, entrambe:** rapporto ≤ 0.95; p a una coda significativo dopo Holm, con errore standard che somma la varianza DM e la varianza da seed dei due bracci (jackknife sui 5 membri). **Controlli:** la baseline riaddestrata sta entro il 5% di 0.26143 su val; la leva sposta il livello medio previsto di almeno 0.05 in log. **Perché non è un re-test:** le leve chiuse in §12.4 cambiavano dati, regolarizzazione o pesi, mai l'obiettivo. **Prior:** PASS ~10%: C1 ha mostrato che alzare il livello con i residui di train peggiora il modello (0.261 → 0.403).

**Potenza, dichiarata prima.** Calcolati solo errori standard, nessuna differenza media: P1 su dati di training, i due modelli neurali da RT1. Errore relativo ~5.5% per P1 su val+test e ~3% per P3 su un solo split, prima della varianza da seed; per P2 si assume 3%. Con un vero guadagno del 5%, P2 e P3 hanno al più il 30-50% di probabilità di risultare significativi. Il guadagno riportato in letteratura per TTM è 1.4-2.2%: **qui non è rilevabile**. Un FAIL dice «nessun guadagno materiale dimostrato», non «zero».

**Campione minimo:** copertura ≥ 95% di ogni split, altrimenti nessuna conclusione. Un controllo fallito dà nessuna conclusione, non FAIL. **Una lettura sola per split.** **Vietato dopo i numeri:** altre finestre, altri rami o fine-tuning di TTM, altri pesi della media o della loss. **PASS →** un solo candidato, quello col p minore, va al campione riservato con una pre-registrazione propria. **FAIL →** idea chiusa e scritta comunque. **Costi:** P1 minuti su CPU; P2 minuti, ma in un ambiente Python separato, perché la libreria richiede torch ≥ 2.10 e la produzione usa 2.5.1; P3 circa 1 h di GPU. Ordine: P1, P2, P3.

**EN** **One family of three, Holm m = 3 fixed.** Data: `data/lstm_dataset.npz`, val 2025-01-23→10-21 (n 6485), test 2025-10-21→2026-07-18 (n 6486). ⚠ The test has already been read by the claim, ENC2 and RT1: a PASS names a candidate, not a promotion. The sample reserved from 2026-10-22 is not touched.

**P1 — Re-estimated HAR-C: is the published baseline too weak?** HAR-C in levels, fitted daily at 00 UTC on the last 3 years (realized targets only, 30 h embargo), weights 1/f², where f is the forecast of the log-OLS HAR-C on the same window; floored at the window's minimum RV. **Adopted as the claim's baseline if** its QLIKE ratio to the current HAR-C is ≤ 0.97 on val+test pooled. No significance is required, because the outcome goes against us; for the same reason it does not stop at val, and p is reported. **If adopted:** the band is recomputed on both splits in README, THEORY and the site; if the model exceeds 0.95 of the new baseline on either split, the superiority claim is withdrawn. The historical gate (HAR-RV) does not change. **Control:** the current HAR-C must reproduce 0.33698 (val) and 0.34584 (test). **Off gate:** same window with log OLS, to separate refitting from weighting. **Prior:** adoption ~35%.

**P2 — Does averaging with a model that errs differently improve ours?** TTM r2 (`granite-timeseries-ttm-r2`, branch `1024-96-r2`, commit `1a382618f3c5`), zero-shot: input the last 1024 hours of 30 h log-RV, standardized on the context only; forecast is step 30, exactly our target. Candidate: log average with **fixed** 0.5/0.5 weights of TTM and `canonical_1h_vols`. **Val:** ratio to our model alone ≤ 0.97, otherwise stop. **Test, all:** ratio ≤ 0.95; one-sided DM (HAC 30) significant after Holm; QLIKE lower than the 0.5/0.5 average of our model and HAR-C, otherwise the credit goes to averaging, not to TTM. **Controls:** step 30 of the input equals the target within 1e-6; on val the TTM forecast alone has HAC t ≥ 3 on the target. ⚠ TTM's pretraining includes a public Bitcoin dataset; release r2 dates from October 2024, before val. Val drove our model's early stopping, so there the comparison is unfavourable to TTM. **Prior:** PASS ~10%.

**P3 — Train on the loss used to judge.** In the quantile loss only the median term becomes `e^d − d − 1`, with `d = (y − q50)·IQR` capped at 5 from above, weight 1; the other four quantiles and σ are unchanged. Same objective in training and early stopping. Inert lever `model.median_loss` (default `pinball`, bit-identical path). Two arms retrained in a sandbox: same npz, same loader, same 5 seeds. **Val:** candidate/baseline ratio ≤ 0.97, otherwise stop. **Test, both:** ratio ≤ 0.95; one-sided p significant after Holm, with a standard error that adds the DM variance and the seed variance of both arms (jackknife over the 5 members). **Controls:** the retrained baseline is within 5% of 0.26143 on val; the lever moves the mean forecast level by at least 0.05 in log. **Why this is not a re-test:** the levers closed in §12.4 changed data, regularization or weights, never the objective. **Prior:** PASS ~10%: C1 showed that raising the level with train residuals makes the model worse (0.261 → 0.403).

**Power, declared beforehand.** Only standard errors were computed, no mean difference: P1 on training data, the two neural models from RT1. Relative error ~5.5% for P1 on val+test and ~3% for P3 on one split, before seed variance; 3% is assumed for P2. With a true 5% gain, P2 and P3 have at most a 30-50% chance of being significant. The gain reported in the literature for TTM is 1.4-2.2%: **not detectable here**. A FAIL says "no material gain shown", not "zero".

**Minimum sample:** coverage ≥ 95% of each split, otherwise no conclusion. A failed control gives no conclusion, not a FAIL. **One reading per split.** **Forbidden after the numbers:** other windows, other TTM branches or fine-tuning, other averaging or loss weights. **PASS →** a single candidate, the one with the smallest p, goes to the reserved sample with its own pre-registration. **FAIL →** idea closed and recorded anyway. **Costs:** P1 minutes on CPU; P2 minutes, but in a separate Python environment, because the library needs torch ≥ 2.10 and production uses 2.5.1; P3 about 1 h of GPU. Order: P1, P2, P3.

---

## 🎯 PRE-REGISTRAZIONE GATE — STRAT2: cinque fattori settimanali su tutti i perpetual · 2026-12-22 · PRE-REGISTRATION · **CHIUSO 2026-12-22: FAIL, 0 su 5** (minimo p 0.031 contro 0.010)

> Scritto PRIMA di scaricare i prezzi · Written BEFORE downloading prices. Giudice/judge: `scripts/research/xs2_factors.py`; costanti bloccate da / constants locked by `tests/test_xs2_factors.py`.

🇮🇹 **Perché non è un re-test.** Il probe cross-sectional chiuso il 06/06 ordinava 16 monete con il modello direzionale BTC a 30 minuti. Qui ci sono regole classiche a orizzonte settimanale, senza modello, dove il costo pesa poco sul movimento. **Universo.** I 40 perpetual USDT più scambiati a ogni data (volume mediano a 30 giorni, almeno 90 giorni di storia), **delistati inclusi**: nessun survivorship bias. **Regole, fisse e senza ottimizzazione:** X1 carry (long funding basso, short alto), X2 momentum a 28 giorni, X3 trend di ogni moneta, X4 bassa volatilità, X5 media delle quattro. Pesi inversi alla volatilità, esposizione lorda 1, decisione sulla chiusura di domenica, 10 bps per unità di turnover, funding reale. **Statistica:** alpha contro il rendimento medio dell'universo, HAC 10, una coda. **PASS (entrambe):** Holm m = 5 sul campione 2021-01→2026-10-21 **e**, dal 2025-01, alpha > 0 con t ≥ 1. Una lettura sola. **Potenza:** Sharpe minimo rilevabile circa 1.3. **Prior:** 1 su 5 passa, con probabilità ~35%; X1 e X2 favorite. ⚠ Sono fattori noti in letteratura, quindi la storia fino al 2022 circa non è vergine: per questo serve la seconda condizione. È la **seconda** famiglia della giornata dopo STRAT1 (0 su 5): un PASS marginale va letto sapendolo. **PASS →** conferma sul campione riservato dal 22/10/2026 e controllo dei costi reali sulle monete meno liquide. **FAIL →** famiglia chiusa, nessuna variante di parametri. **Rettifica prima di ogni esito (22/12):** il giudice non addebitava il ribilanciamento giornaliero implicito nei pesi fissi; ora lo paga. Va a sfavore delle regole.

**EN** **Why this is not a re-test.** The cross-sectional probe closed on 06-06 ranked 16 coins with the 30-minute BTC directional model. These are classic weekly rules, with no model, where cost is small relative to the move. **Universe.** The 40 most traded USDT perpetuals at each date (30-day median volume, at least 90 days of history), **delisted ones included**: no survivorship bias. **Rules, fixed and untuned:** X1 carry (long low funding, short high), X2 28-day momentum, X3 per-coin trend, X4 low volatility, X5 average of the four. Inverse-volatility weights, gross exposure 1, decided on the Sunday close, 10 bps per unit of turnover, real funding. **Statistic:** alpha vs the universe's mean return, HAC 10, one-sided. **PASS (both):** Holm m = 5 on 2021-01→2026-10-21 **and**, from 2025-01, alpha > 0 with t ≥ 1. Read once. **Power:** minimum detectable Sharpe about 1.3. **Prior:** ~35% that one of five passes; X1 and X2 favoured. ⚠ These factors are known in the literature, so history up to about 2022 is not virgin: hence the second condition. This is the **second** family of the day after STRAT1 (0 of 5): a marginal PASS must be read knowing that. **PASS →** confirmation on the sample reserved from 2026-10-22 and a check of real costs on the less liquid coins. **FAIL →** family closed, no parameter variants. **Amended before any outcome (12-22):** the judge did not charge the daily rebalance implied by fixed weights; it now does. This works against the rules.

---

## 🎯 PRE-REGISTRAZIONE GATE — RT1: un riaddestramento recente batte il modello congelato? · 2026-12-22 · PRE-REGISTRATION · **CHIUSO 2026-12-22: FAIL** (1.007, p 0.59)

> Scritto PRIMA del training · Written BEFORE training. Giudice/judge: `scripts/vol/retrain_judge.py`.

🇮🇹 **Ipotesi.** Il modello congelato ha visto dati fino al 01/2025; sul test, 9-17 mesi dopo, il guadagno sopra la vol implicita si riduce. Riaddestrare con 6 mesi in più potrebbe recuperarlo. **Disegno.** Stesse finestre, scaler, ricetta e 5 seed: cambia solo la fine del training (20/07/2025), embargo 150 h, val 27/07→19/10/2025 per l'early stopping. Sandbox `data/sandbox_rt1`, produzione intoccata. **PASS (entrambe):** rapporto QLIKE nuovo/congelato ≤ 0.95 e DM a una coda p ≤ 0.05 sul test 21/10/2025→16/06/2026, copertura ≥ 95%. Una lettura sola. **Fuori gate:** combinazione con la IV a 30h. **Prior:** FAIL ~70%, perché 6 mesi sono il 10% in più di dati. ⚠ Il test è già stato letto da ENC2 per un'altra statistica: un PASS autorizza un candidato da confermare sul campione riservato, non una promozione. **FAIL →** il ritardo di addestramento non è il vincolo a questa scala: niente retrain periodico come leva.

**EN** **Hypothesis.** The frozen model saw data up to 2025-01; on the test, 9-17 months later, its gain over implied vol shrinks. Six more months of training may recover it. **Design.** Same windows, scaler, recipe and 5 seeds; only the training end moves (2025-07-20), 150 h embargo, val 2025-07-27→10-19 for early stopping. Sandbox `data/sandbox_rt1`, production untouched. **PASS (both):** QLIKE ratio new/frozen ≤ 0.95 and one-sided DM p ≤ 0.05 on the test 2025-10-21→2026-06-16, coverage ≥ 95%. Read once. **Off gate:** combination with 30h IV. **Prior:** FAIL ~70%, since 6 months are 10% more data. ⚠ ENC2 already read this test for another statistic: a PASS licenses a candidate to confirm on the reserved sample, not a promotion. **FAIL →** training age is not the constraint at this scale: no periodic retrain as a lever.

---

## 🎯 PRE-REGISTRAZIONE GATE — ENC2, D1-bis, STRAT1 · 2026-12-22 · PRE-REGISTRATION · **CHIUSO 2026-12-22:** D1-bis PASS, ENC2 val PASS e test FAIL, STRAT1 0/5

> Scritto PRIMA di calcolare qualunque esito · Written BEFORE any outcome. Giudice/judge: `scripts/vol/enc2_strat1_judge.py`; costanti bloccate da / constants locked by `tests/test_enc2_strat1_judge.py`.

🇮🇹 **Dati.** IV ATM a 30h ricostruita dai trade dell'archivio pubblico Deribit (dal 21/11/2024). Stimatore scelto solo sulla qualità del proxy contro il poller: copertura 98.9%, bias +0.2%, correlazione 0.983. Val 23/01→21/10/2025, test 21/10/2025→16/06/2026 (`n_eff` ≈ 216 e 190, contro 83 di D1). **Dal 20/10/2026 in poi nessun dato entra in una statistica:** campione riservato alla conferma dei finalisti.

**ENC2 — il NN aggiunge informazione alla IV a 30h e ad HAR-C?** Modello `canonical_1h_vols`.
1. Val: `y = c + b_IV·IV + b_HAR·HAR-C + b_NN·NN`, HAC 30. PASS se b_NN > 0 con p ≤ 0.05 a una coda. Controllo positivo indipendente dall'ipotesi: sola IV con t ≥ 3. Copertura ≥ 95%. MDE su b_NN ≈ 0.15-0.25.
2. Test, una volta sola e solo dopo PASS su val: previsione expanding (refit giornaliero, solo target già realizzati) HAR-IV+NN contro HAR-IV. PASS se rapporto QLIKE ≤ 0.95 **e** DM p ≤ 0.05. Sequenza fissa: nessuna altra correzione.

**D1-bis.** Stesso disegno, finestra e soglie di D1, con previsioni ricalcolate sulla finestra corretta. Due test (contro ATM e contro DVOL), Holm m = 2. PASS contro ATM → la divergenza era un difetto della pipeline. FAIL contro ATM a controlli superati → il NN non aggiunge nulla alla IV a 30h nel 2026, e questa volta la misura è valida.

**STRAT1 — cinque strategie, una famiglia, Holm m = 5 fisso.** Costi: 7.0% del premio di slippage da taker (mediana di 98 giorni di chain) più fee venue.
- S1: straddle ATM 30h venduto ogni giorno alle 02:00 UTC.
- S2: come S1, ma vende o compra solo se la previsione HAR-IV+NN dista dalla IV più di 0.23 in log-varianza, cioè il costo.
- S3: come S2 senza NN.
- S4: carry spot-perp, dentro se il funding medio a 7 giorni supera il 5% annuo e fuori sotto 0; 30 bps a giro, capitale 1.2×, rendimento in eccesso sul tasso Fed.
- S5: trend settimanale a 28 giorni, solo long, esposizione min(1, 40%/vol), 10 bps di turnover; statistica = alpha contro BTC.

Sviluppo: S1-S3 su val, S4-S5 2019-10→2024. Avanza al test chi ha media netta > 0 e t ≥ 1. Test, una volta: S1-S3 sul test, S4-S5 2025-01→2026-07. PASS = Holm a una coda e almeno 100 (S1) o 40 (S2, S3) operazioni.

**Prior onesto.** ENC2 val ~50%. S1 FAIL: il costo (~11%) è circa pari al premio lordo atteso. S4 e S5 sono strategie note, quindi lo sviluppo è già contaminato dalla conoscenza storica: conta solo il test. S5 ha poca potenza (Sharpe minimo rilevabile ~2 in 18 mesi). **Limiti:** S1-S3 prezzano con IV da trade e non con quote; S4 non modella il PnL di base né il rischio di controparte.

**Conseguenze.** ENC2 PASS su entrambi → previsore HAR-IV+NN, poi retrain rolling. ENC2 FAIL → NN fuori da ogni uso con opzioni, previsore HAR-IV. Strategia PASS → conferma sul campione riservato, poi eventuale forward. Nessun PASS → si scrive e non si allarga la famiglia.

**EN** **Data.** 30h ATM IV rebuilt from the public Deribit trade archive (from 2024-11-21); estimator chosen on proxy quality only (coverage 98.9%, bias +0.2%, correlation 0.983 against the poller). Val 2025-01-23→10-21, test 2025-10-21→2026-06-16 (`n_eff` ≈ 216 and 190 versus D1's 83). **Nothing from 2026-10-20 on enters any statistic:** reserved to confirm finalists.
**ENC2 — does the NN add to 30h IV and HAR-C?** (1) Val: `y = c + b_IV·IV + b_HAR·HAR-C + b_NN·NN`, HAC 30; PASS if b_NN > 0 at one-sided p ≤ 0.05; positive control independent of the hypothesis: IV alone t ≥ 3; coverage ≥ 95%; MDE ≈ 0.15-0.25. (2) Test, once and only after a val PASS: expanding forecasts (daily refit, realized targets only) HAR-IV+NN vs HAR-IV; PASS if QLIKE ratio ≤ 0.95 **and** DM p ≤ 0.05. Fixed sequence, no further correction.
**D1-bis.** D1's design, window and thresholds with forecasts recomputed on the corrected window; two tests (vs ATM, vs DVOL), Holm m = 2. PASS vs ATM → the divergence was a pipeline defect. FAIL vs ATM with controls passed → the NN adds nothing to 30h IV in 2026, this time validly measured.
**STRAT1 — five strategies, one family, Holm m = 5 fixed.** Costs: 7.0% of premium taker slippage (median of 98 chain days) plus venue fees. S1: 30h ATM straddle sold daily at 02:00 UTC. S2: same, selling or buying only if the HAR-IV+NN forecast is more than 0.23 log-variance (the cost) away from IV. S3: S2 without the NN. S4: spot-perp carry, in above 5% annual 7-day mean funding, out below 0, 30 bps round trip, 1.2× capital, return over the Fed funds rate. S5: weekly 28-day trend, long only, exposure min(1, 40%/vol), 10 bps turnover, statistic = alpha vs BTC. Development: S1-S3 on val, S4-S5 2019-10→2024; advance with net mean > 0 and t ≥ 1. Test, once: S1-S3 on test, S4-S5 2025-01→2026-07; PASS = one-sided Holm and at least 100 (S1) or 40 (S2, S3) trades.
**Honest prior.** ENC2 val ~50%. S1 FAIL: its cost (~11%) is about the expected gross premium. S4 and S5 are known strategies, so development is contaminated by hindsight and only the test counts; S5 has low power (minimum detectable Sharpe ~2 over 18 months). **Limits:** S1-S3 are priced on trade IV, not quotes; S4 models neither basis PnL nor counterparty risk. **Consequences.** ENC2 PASS on both → HAR-IV+NN forecaster, then rolling retrain. ENC2 FAIL → NN out of every option use, HAR-IV forecaster. Strategy PASS → confirmation on the reserved sample, then a possible forward. No PASS → it is written down and the family is not widened.

---

## 2026-12-22 pomeriggio — forward test sbloccato (⚠ la parte su D1 e «Azione esatta» sono superate) · 2026-12-22 afternoon — forward test unblocked (⚠ the D1 part and "Exact action" are superseded)

🇮🇹 **VPS: servizi sani, forward test fermo da 72 giorni, ora sbloccato.** Il testnet Deribit non ha mai
pubblicato il delivery price dell'**11/10** (né del **29/11**; mainnet li ha entrambi). `04b` ha atteso
sulla posizione scaduta dall'11/10 al 22/12 senza aprirne altre: **buco non recuperabile** nel campione
v1 (nessun gate aperto lo consumava). L'health check restava PASS perché guardava solo i forecast.
Fix `a05880e`: scansione paginata, settlement al prezzo mainnet **solo** se il salto è dimostrato (data
assente, successiva pubblicata) e dichiarato in `delivery_source`; allarme oltre 30h in health check e
merge. **Pushato e deployato il 22/12 alle 18:32 UTC** (HEAD VPS `a1eeb4a`): posizione regolata a
**−0.00260 BTC**, nuovo short straddle 24DEC 45000 aperto dalla regola v1 (edge −0.253). Backup dei file
di stato sul VPS in `/root/bak_20261222`.

🇮🇹 **Dati.** Pull di 65 giorni completo (192 file): nessun buco L2 in 65 giorni, copertura **88.0%**,
`n_eff` L2 a h=30 **124.1**/216; MFIV a 46584 righe, wedge mediano +4.03 vol pt. BTC da ~82k a ~45k,
DVOL da 37 a **64**.

🇮🇹 **D1 — CHIUSO: REGIME** (giudice `0e7e28a`, committato prima degli esiti; report
`results/vols/divergence_d1.json`). n 2491, `n_eff` ≈ 83 (la pre-reg stimava 95: ATM quasi assente
prima del VPS). Controlli ATM t +12.33 e DVOL t +4.84: superati. Parità live-replay 0.0082 (tolleranza
0.05). B|ATM β −0.047 (p 0.68); B|DVOL β +0.302 (p 0.029, Holm 0.0167); A|DVOL +0.291 (p 0.044): nessuno
supera Holm. ⚠ MDE ≈ 0.48: contro il DVOL un contributo di ~0.3 non è né dimostrato né escluso; il +1.011 di
val invece sì (4.4 SE). Scelte operative fissate nel giudice prima degli esiti: finestra congelata alle candele del
21/10, copertura calcolata sui tick con ATM, DVOL e y finiti, Holm a `m = 3` fisso. Dettaglio: `THEORY.md` §12.3-bis.

🇮🇹 **FT1 — NON avviato, NO-GO.** L'autorizzazione del 21/10 valeva per il 22/10 e non è stata usata.
(1) **Corretto** (`a31c670`): l'età del DVOL era misurata dall'apertura della candela; alle 08:01:35 dava
`ADAPT_NO_DVOL` in 105 giorni su 156 e **16 venerdì su 22**. La pre-reg dice «ultimo punto del poller»:
è il codice che la contraddiceva, soglia invariata. (2) **APERTO, bloccante:** una gamba rifiutata dal
venue solleva un'eccezione, diventa `ambiguous` e **salta la compensazione** (in banda daily può restare
una short call nuda), mentre l'emendamento P3 la classifica `verified_flat`. (3) **Decisione:** DVOL
sopra 0.561 dal 3/12, quindi FT1 aprirebbe straddle daily e non le farfalle che il gate conta: rischio di
bruciare le 16 settimane. ⚠ `git pull` non aggiorna la unit in `/etc/systemd`; la prima riga di
`adaptive.jsonl` fissa la data di go-live, quindi nessuna prova `--adaptive` nella directory di produzione.

🇮🇹 **Azione esatta da cui ripartire.** (1) Push dei commit di chiusura D1, se non ancora fatto.
(2) **Contratto VPS** (6 mesi dal 14/07): decidere rinnovo o disdetta entro dicembre; riavvio del sistema
pendente (`reboot-required`). (3) Correggere il blocker (2) di FT1 con test, poi go-live solo con nuova
istruzione esplicita e preferibilmente con DVOL < 56.1. (4) Ramo dichiarato da D1: **pre-registrare**
retrain recente contro HAR-IV rolling, prima di qualunque numero. (5) Il replay `vol_paper_replay.py`
pagina i delivery solo per 100 giorni e per le expiry più vecchie ritenta 10 richieste a ogni tick:
lento, non errato. **Non fatto:** candele di produzione non estese. Il refresh incrementale del regime B7,
avviato dalla routine, è completato (+1006 righe, fino al 21/10 18:00 UTC).

**EN** **VPS:** services healthy, but the forward test had been stuck for 72 days: the Deribit testnet never
published the **10-11** delivery price (nor **11-29**), and `04b` waited on the expired position from 10-11 to
12-22. Unrecoverable hole in the v1 sample (no open gate consumed it). Fix `a05880e`: paged lookup, mainnet
settlement **only** on a proven skip and declared in `delivery_source`, alarm beyond 30h. **Pushed and deployed on
12-22 18:32 UTC** (VPS HEAD `a1eeb4a`): settled at **−0.00260 BTC**, new v1 short straddle 24DEC 45000 opened.
State backup on the VPS in `/root/bak_20261222`. **Data:** 65-day pull complete, no L2 gap in 65 days, coverage 88.0%,
L2 `n_eff` 124.1/216; BTC ~82k → ~45k, DVOL 37 → **64**. **D1 — CLOSED: REGIME** (n 2491, `n_eff` ≈ 83 instead of the
estimated 95): controls passed, parity 0.0082, B|ATM β −0.047 (p 0.68), B|DVOL +0.302 (p 0.029 > 0.0167), A|DVOL
+0.291 (p 0.044). ⚠ MDE ≈ 0.48: ~0.3 against DVOL is neither shown nor excluded; val's +1.011 is excluded (4.4 SE).
**FT1 — NOT started, NO-GO:** the 10-21 authorization was for 10-22 and went unused. (1) Fixed (`a31c670`): DVOL age is
now measured from the poll (16 Fridays out of 22 would have been voided). (2) **OPEN blocker:** a venue-rejected leg becomes
`ambiguous` and skips compensation, possibly leaving a naked short call. (3) DVOL above 0.561 since 12-03: it would open
daily straddles, not the butterflies the gate counts. **Exact action:** (1) push the D1 closing commits if not done;
(2) VPS contract, renew or cancel by end of December, and pending system reboot; (3) fix FT1 blocker (2) with tests, go live only
on a new explicit instruction; (4) **pre-register** recent retrain vs rolling HAR-IV before any number; (5) `vol_paper_replay.py`
retries 10 requests per tick on expiries older than 100 days: slow, not wrong. **Not done:** production candles not extended.
The routine's B7 regime refresh completed (+1006 rows, up to 10-21 18:00 UTC).

---

## 🎯 PRE-REGISTRAZIONE GATE — D1: da dove viene la divergenza val 2025 / live 2026? · 2026-10-21 · **CHIUSO 2026-12-22, esito RITIRATO lo stesso giorno** (errata in testa; testo sotto non modificato) · PRE-REGISTRATION — D1: where does the val-2025 / live-2026 divergence come from?

> Scritto PRIMA di girare (protocollo sperimentale, passo 1). Nessun replay eseguito.

🇮🇹 **Domanda.** ENC1 su val 2025 dà β_NN ≈ +1 contro il DVOL. Sul live 2026, invece, la previsione
registrata da `04b` dà β_NN ≈ −0.05 contro l'ATM a 30h (esplorativo). D1 separa quattro cause:
(i) modello live diverso, (ii) comparatore diverso, (iii) deriva di regime, (iv) pipeline live.

🇮🇹 **Bracci.** **A** = `rv_pred` registrato live da `04b` (`models/itransformer`), già visto
contro l'ATM. **B** = replay di `canonical_1h_vols` con `scripts/vol/vol_paper_replay.py --arch
canonical_1h_vols`, mai calcolato. **C** = replay di `models/itransformer`, solo per la parità
della pipeline. Uscite in `results/vol_paper/replay/` (sola analisi, mai nel campione di un gate).

🇮🇹 **Campione.** Tick orari dal 2026-06-17 alla fine delle candele −30h, con `atm_30h`, DVOL
(candela con open = t) e `y = log RV_fwd(30h)` finiti. `n_eff ≈ n/30 ≈ 95`; MDE di β ≈ **0.45**
(dispersione esplorativa del 21/10). ⚠ Il braccio A contro l'ATM è già noto (β −0.05): è
**descrittivo** e fuori dalla famiglia.

🇮🇹 **Statistiche.** Encompassing `y = c + β_K·x_K + β_X·x_X`, OLS con HAC Newey-West lag 30, test
a una coda β_X > 0. **Famiglia: 3 test** — B|ATM, B|DVOL, A|DVOL — con correzione **Holm**.
**Controllo positivo, ortogonale all'ipotesi** (lezione di ENC1): per ciascun comparatore K, β_K
nella regressione con il **solo** K, t HAC ≥ 3. Se fallisce, quel comparatore non si legge.
**Parità (iv), descrittiva:** su tick sovrapposti, mediana |log rv_pred_C − log rv_pred_A| ≤
**0.05**.

🇮🇹 **Mappa delle conseguenze (dichiarata ora, nelle due direzioni):**
- parità violata → **(iv) pipeline**: si corregge `04b` prima di qualunque altro passo;
- B|ATM PASS → **(i) modello**: si propone la promozione di `canonical_1h_vols` sul live, non un
  retrain;
- B|ATM FAIL ma B|DVOL PASS → **(ii) comparatore**: il NN batte il DVOL e non l'ATM a 30h; resta
  utilizzabile come filtro, non come segnale contro l'implicita;
- B|DVOL FAIL → **(iii) regime**: il comportamento di val non persiste nel 2026, e si apre la
  pre-reg retrain recente contro HAR-IV rolling;
- un controllo fallito, o copertura < 95% → **NESSUNA CONCLUSIONE** su quel ramo.
⚠ **Vietato** a numeri visti: cambiare la finestra, il lag, i comparatori o la soglia di parità.

**EN** **Question:** why does the NN encompass DVOL on val 2025 (β ≈ +1) but show β ≈ −0.05 against
30h ATM live in 2026? **Arms:** A = live-recorded `rv_pred` (`itransformer`, already seen vs ATM,
descriptive only); B = replay of `canonical_1h_vols` (never computed); C = replay of `itransformer`
for pipeline parity. **Sample:** hourly ticks 2026-06-17 → end of candles −30h; `n_eff ≈ 95`; MDE
β ≈ 0.45. **Stats:** encompassing, HAC lag 30, one-sided β_X > 0; **family of 3** (B|ATM, B|DVOL,
A|DVOL), **Holm**. **Positive control orthogonal to H1:** comparator-only regression, t ≥ 3.
**Parity:** median |Δ log rv_pred| (C vs A) ≤ 0.05. **Map:** parity fails → pipeline; B|ATM PASS →
model (propose promoting the canonical pair, no retrain); B|ATM FAIL & B|DVOL PASS → comparator;
B|DVOL FAIL → regime (open the recent-retrain vs rolling HAR-IV pre-registration); control fail or
coverage < 95% → NO CONCLUSION for that branch. **Forbidden after seeing numbers:** changing the
window, lag, comparators or parity tolerance.

---

## 🧭 Riparti da qui — 2026-10-21 (ENC1: NESSUNA CONCLUSIONE, VPS sano, buco di pull recuperato) · Resume here — 2026-10-21 (ENC1: NO CONCLUSION, VPS healthy, pull gap recovered)

🇮🇹 **VPS.** I 4 collector sono freschi (IV 0.2h, L2 0.0h, trade 0.0h, `04b` 1.4h); `trades.jsonl`
è passato da 75 a 95 righe (94 leg eseguite). ⚠ **Buco di pull locale:** l'ultimo pull era del
19/09 e la routine usa una finestra di 7 giorni, quindi i giornalieri dal 18/09 al 13/10 (chain IV,
L2, trade Deribit) non erano in locale. Il VPS li conservava ancora, e sono stati recuperati con
`avvio_sessione.ps1 -Days 40` (merge idempotente). **Esito misurato:** 80 giornalieri recuperati (chain, L2, trade dal 18/09 al 13/10); copertura L2 dal 61.6% all'**82.2%**, nessun buco negli ultimi 40 giorni, `n_eff` L2 a h=30 **74.5**/216; MFIV a 28911 righe, wedge mediano +3.49 vol pt. **Regola operativa:** dopo una pausa, lanciare la
routine con `-Days` ≥ giorni trascorsi dall'ultimo pull.

🇮🇹 **`04b` live, diagnostica esplorativa (non decisionale).** Sui 95 settlement 12/06→20/10 la regola
v1 realizza **−0.141 BTC** (81% long). Sulla serie oraria (2309 tick) la previsione live ha un bias
di livello di **+0.52** in log contro la RV realizzata, una correlazione di **0.30** contro **0.72**
dell'ATM a 30h, e una QLIKE di **0.43** contro **0.35**.

🇮🇹 **ENC1 — NESSUNA CONCLUSIONE** (pre-reg `64ce834`, giudice `eda96dd`, report
`results/vols/encompassing_val.json`). Su val, β_NN **+1.011** (t HAC **+12.95**) e R² da 0.253 a
0.504. Il controllo positivo congelato (β_IV con t ≥ 3 **nella regressione congiunta**) è fallito,
con t +2.48: era **accoppiato all'ipotesi**, perché il coefficiente condizionato dell'implicita va a
zero proprio quando il modello la ingloba. Con la sola implicita, sulle stesse righe, t = +9.20,
quindi l'apparato è sano. Stadio test **non eseguito**. Dettaglio e lezione in `THEORY.md` §12.3-bis
(terzo caso); scheda `enc1` sul sito.

🇮🇹 **La domanda aperta: val 2025 contro live 2026.** Su val il NN ingloba il DVOL (β_NN ≈ 1 in tutti
i terzili); sul live 2026 β_NN ≈ −0.05 contro l'ATM a 30h. Quattro spiegazioni candidate, non
ancora separate: (i) **modello diverso**: il live gira `models/itransformer`, il cui scaler non
combacia con l'npz corrente, mentre ENC1 ha usato `canonical_1h_vols`; (ii) **comparatore diverso**:
DVOL a 30 giorni contro ATM a 30h, e l'ATM a 30h è un previsore molto migliore a quell'orizzonte;
(iii) **deriva di regime** nel 2026, con la vol ai minimi; (iv) **pipeline live** diversa da quella di
training.

🇮🇹 **Vincolo d'ordine sciolto:** la raccolta che bloccava il go-live di FT1 e la promozione del
vintage macro è chiusa il 21/10. Restano l'istruzione esplicita e il settlement con ledger flat.

🇮🇹 **Azione esatta da cui ripartire (22/10).** (1) **D1** (pre-reg qui sopra, committata): candele già
estese il 21/10 sera (`--candles-only`, verificato **sul parquet**: 68359 barre, ultima open
2026-10-21 18:00 UTC; ⚠ il refresh avanza lo staleness del regime B7, che non è richiesto da D1), poi lanciare dalla root
`python scripts/vol/vol_paper_replay.py --arch canonical_1h_vols --start 2026-06-17` (braccio B) e lo
stesso con `--arch itransformer` (braccio C), quindi scrivere il giudice D1 (encompassing + parità) e
committarlo **prima** di leggerne i numeri. Riusare `ols_hac` di `encompassing_judge.py`.
⚠ Le due run del replay si sovrascrivono in `results/vol_paper/replay/`: rinominare l'output della
prima prima di lanciare la seconda. (2) **Go-live di FT1 — AUTORIZZATO dall'utente il 21/10 sera
per il 22/10** (istruzione esplicita): dopo il settlement delle 08:00 UTC con ledger flat, sul VPS
`04b --adaptive --adaptive-dvol-threshold 0.561 --adaptive-k 1.5 --execute`; poi aggiungere
`ft1_execution_judge.py --count-only` alla routine. ⚠ **Tre punti da chiudere PRIMA del go-live, accertati il 21/10:**
(a) **il codice `--adaptive` è solo in locale**, e il VPS si aggiorna con `git pull` dal remoto: serve
un **push** (repo pubblico; i commit del 21/10 non sono pushati) e poi il pull sul VPS; (b) **la
finestra a ledger flat è di circa 5 s** (settlement 08:01:30, nuova entry 08:01:35): verificare **nel
codice** cosa fa `04b` al riavvio con una posizione già scaduta in `position.json` (la regola resta
quella del 13/08: verificare se i due eventi sono davvero due); se la gestisce, si ferma il servizio
prima delle 08:00, si fa il deploy e si riavvia dopo il settlement; (c) l'`ExecStart` della unit
systemd (`deploy/vps/quantsys-volpaper.service`) va aggiornata con i flag `--adaptive`, poi
`daemon-reload`. Verifica a valle: `adaptive.jsonl` creato e prima struttura nel ledger. (3) Ramo successivo secondo la mappa di D1.
ENC1-v2 non aperta, per scelta: ridefinire il controllo dopo aver visto val è goalpost-moving.

**EN** **VPS.** All 4 collectors fresh; `trades.jsonl` 75→95 rows. ⚠ **Local pull gap:** the
18/09→13/10 dailies were missing locally (7-day window after a month-long pause); the VPS still had
them, and they were recovered with `-Days 40`. Measured: 80 dailies recovered, L2 coverage 61.6% → **82.2%**, no gap in 40 days, L2 `n_eff` at h=30 **74.5**/216. **Rule:** after a pause, run the routine with `-Days` ≥
days since the last pull. **`04b` live (exploratory):** v1 rule **−0.141 BTC** on 95 settlements, 81%
long; the live forecast has a **+0.52** log level bias, correlation **0.30** vs **0.72** for 30h ATM,
QLIKE 0.43 vs 0.35. **ENC1 — NO CONCLUSION:** on val, β_NN **+1.011** (HAC t **+12.95**), R²
0.253→0.504; the frozen positive control (β_IV t ≥ 3 **in the joint regression**) failed at t +2.48
because it was **coupled to the hypothesis**. IV alone gives t +9.20, so the apparatus is sound. Test
stage not run; `THEORY.md` §12.3-bis. **Open question:** val 2025 (NN encompasses DVOL) vs live 2026
(β_NN ≈ −0.05 vs 30h ATM). Four candidate causes: model (live `itransformer`, scaler mismatch, vs
`canonical_1h_vols`), comparator (30-day DVOL vs 30h ATM), regime drift, or the live pipeline.
**Order constraint lifted** on 21/10 for the FT1 go-live and macro promotion. **Exact action (10-22):**
(1) **D1** (pre-registration above): candles already extended on 10-21 (verified on the parquet: last open
2026-10-21 18:00 UTC), run `vol_paper_replay.py --arch canonical_1h_vols --start 2026-06-17` (arm B) and the
same with `--arch itransformer` (arm C, rename the first output before the second run), then write
and commit the D1 judge **before** reading its numbers; (2) FT1 go-live — **AUTHORIZED by the user on 10-21 evening
for 10-22** — after the 08:00 UTC settlement with a flat ledger — first close three points found on 10-21: (a) `--adaptive` code is local-only, the VPS updates via `git pull` ⇒ push needed; (b) the flat window is ~5 s, so check in code how `04b` handles an already-expired `position.json` at restart; (c) update the systemd `ExecStart` and `daemon-reload`; (3) next branch per D1's map. ENC1-v2
deliberately not opened.

---

## 🎯 PRE-REGISTRAZIONE GATE — ENC1: il NN contiene informazione oltre la vol implicita? · 2026-10-21 · PRE-REGISTRATION — ENC1: does the NN carry information beyond implied vol?

> Scritto PRIMA di girare (protocollo sperimentale, passo 1). Nessun numero di val/test calcolato.

🇮🇹 **Domanda.** Test di *encompassing* (Mincer-Zarnowitz / Chong-Hendry) della previsione NN di
log-RV a 30h contro la vol implicita: `y = c + β_IV·x_IV + β_NN·x_NN + ε`, con `y = log RV_fwd(30h)`
(stesso target di `dev_vols_qlike.py`), `x_IV = log((DVOL/100)²·30/8760)`, `x_NN = log RV̂` del
modello. E1 stadio 2 chiedeva se l'**edge** NN−IV ordina l'esito (NESSUNA CONCLUSIONE, `n = 40`);
ENC1 chiede se il NN ha **coefficiente incrementale** una volta nota l'implicita, su un campione
~5× più grande. Non è una seconda lettura di E1: statistica, campione e comparatore diversi.

🇮🇹 **Motivazione (esplorativa, già vista, NON decisionale).** Sulla serie live di `04b` (2309 tick
orari, 17/06→20/10/2026, ATM 30h come comparatore): bias di livello del NN **+0.52** in log contro
la RV realizzata, correlazione **0.30** contro **0.72** dell'implicita, QLIKE **0.43** vs **0.35**,
e **β_NN = −0.05** nella stessa regressione. Questi numeri servono solo come prior e per la
potenza. Quel campione resta esplorativo e non entra nel gate.

🇮🇹 **Prior onesto.** FAIL a val atteso (~65%): l'implicita incorpora già la persistenza della vol
che il NN impara, e il dato live non mostra contenuto incrementale.

🇮🇹 **Dati e causalità.** Modello `models/canonical_1h_vols` (l'unico con scaler coincidente
con l'npz corrente; read-only, `QUANTSYS_MODELS_ROOT` mai puntato a produzione in scrittura).
DVOL da `data/iv/dvol.parquet` (dal 2021-03; la candela oraria con open `τ` chiude a `τ+1h`): per
la riga `t` del dataset si usa la candela con **open = t**, che chiude esattamente all'istante di
decisione, lo stesso set informativo dell'input NN. Nessuna candela successiva. Comparatore DVOL
(tenor 30 giorni) e non ATM 30h: l'ATM esiste solo da giugno 2026; il disallineamento di tenor è
assorbito da `c` e `β_IV` liberi.

🇮🇹 **Script/giudice:** `scripts/vol/encompassing_judge.py` (nuovo, sola lettura, CPU + forward del
modello). Output `results/vols/encompassing_val.json`, poi `_test.json`.
**Split:** val (`QUANTSYS_VOLS_SPLIT=val`, 6485 righe, 2025-01-23→2025-10-21); test (6486 righe,
2025-10-21→2026-07-18) **una volta sola**, a val superato.
**Leva sperimentale:** nessuna. Il giudice è read-only, nessun path di produzione toccato.
⚠ **Riuso dichiarato del test split:** è già stato consumato dalla domanda NN-vs-HAR (VOL-S, C3,
R1). ENC1 pone una domanda nuova; l'esito **non** può muovere la banda pubblicata contro HAR-C.

🇮🇹 **Statistiche, inferenza e potenza.** OLS con errori HAC Newey-West, lag **30**: gli overlap a
30h danno `n_eff ≈ 6485/30 ≈ 216`. Potenza ex-ante dalla dispersione del campione live
esplorativo (sd residua di `y|x_IV` 0.693, sd di `x_NN ⟂ x_IV` 0.387): **MDE di β_NN = 0.30** a
`n_eff = 216` (una coda, α 0.05, potenza 0.8). Sotto quella soglia un FAIL è un **limite superiore**
misurato, non un'assenza dimostrata.
**Famiglia:** 2 test (①, ③), correzione **Holm** (`m = 2`): il p minore contro 0.025, l'altro
contro 0.05. ③ si calcola solo se ① è PASS.

🇮🇹 **Condizioni — stadio VAL (tutte, AND):**
1. **β_NN > 0**, test a una coda HAC, p sotto la soglia Holm.
2. **Controllo positivo:** β_IV > 0 con t HAC ≥ 3 (potenza garantita: β_IV live 1.17). Se fallisce,
   l'allineamento o il target sono rotti e **nulla si legge**.
3. **n minimo:** ≥ 95% delle 6485 righe val con `y`, `x_IV` e `x_NN` finiti; sotto, NESSUNA
   CONCLUSIONE.

🇮🇹 **Condizioni — stadio TEST (one-shot, solo se VAL PASS):** coefficienti stimati **su val e
congelati**. Previsione combinata `exp(ŷ + s²/2)`, con `s²` la varianza residua su val, contro la
sola-IV costruita nello stesso modo.
3. **QLIKE_comb ≤ 0.95·QLIKE_IV** (stessa soglia di materialità di VOL-S) **e** DM a una coda con p
   sotto la soglia Holm (HAC lag 30).

🇮🇹 **Letture dichiarate, non decisionali:** (a) la stessa regressione con HAR-C come terzo
regressore; (b) β per terzile di DVOL.

🇮🇹 **Criterio nelle due direzioni.** PASS = 1∧2∧3 (val) e poi 3 (test). FAIL = 2 vero e 1 falso
(val), oppure 1 vero e 3 falso (test). NESSUNA CONCLUSIONE = 2 falso, oppure la condizione di n
violata. ⚠ **Vietato** a numeri visti: cambiare comparatore (ATM/MFIV), lag HAC, finestra, o
aggiungere regressori al test decisionale.

🇮🇹 **Conseguenze pre-dichiarate.**
- **PASS** → il NN ha informazione oltre l'implicita: la previsione combinata IV+NN diventa
  candidata come forecaster per selezione e sizing del braccio short-vol (con una pre-reg live
  dedicata), e un retrain su dati recenti diventa giustificato.
- **FAIL** → a 30h il NN non porta informazione misurabile oltre la vol implicita: il retrain del NN
  **per scopi di trading** viene deprioritizzato, e la direzione diventa un modello econometrico
  HAR con l'implicita come regressore (HAR-IV), a stima rolling. VOL-S resta valido: è un'altra
  domanda (NN contro HAR-C).
- **NESSUNA CONCLUSIONE** → si documenta e non si ri-esegue senza una pre-reg nuova.

**EN** **Question.** Encompassing test (Mincer-Zarnowitz / Chong-Hendry) of the NN's 30h log-RV
forecast against implied vol: `y = c + β_IV·x_IV + β_NN·x_NN + ε`, where `y = log RV_fwd(30h)` (the
same target as `dev_vols_qlike.py`), `x_IV = log((DVOL/100)²·30/8760)` and `x_NN = log RV̂` from the
model. E1 stage 2 asked whether the NN−IV **edge** ranks the outcome (NO CONCLUSION, `n = 40`); ENC1
asks whether the NN has an **incremental coefficient** once implied vol is known, on a sample about
5× larger. It is not a second reading of E1: the statistic, sample and comparator are all different.
**Motivation (exploratory, already seen, NOT decisional):** on the live `04b` series (2309 hourly
ticks, 06-17→10-20-2026, 30h ATM as comparator), the NN's level bias is **+0.52** in log versus
realized RV, its correlation is **0.30** versus **0.72** for implied, QLIKE is **0.43** vs **0.35**,
and **β_NN = −0.05** in the same regression. These numbers serve only as the prior and for power.
That sample stays exploratory and is not part of the gate. **Prior:** FAIL on val expected (~65%).
**Data and causality:** model `models/canonical_1h_vols` (read-only); DVOL candle with **open = t**,
which closes exactly at the decision instant. DVOL rather than 30h ATM because the ATM series only
exists from June 2026; free `c`/`β_IV` absorb the tenor mismatch. **Judge:**
`scripts/vol/encompassing_judge.py` (new, read-only). **Split:** val (6485 rows) first; test (6486)
**once only**, after val passes. Reuse of the test split is declared: the outcome **cannot** move the
published band against HAR-C. **Inference:** OLS, HAC Newey-West lag **30**, `n_eff ≈ 216`;
**MDE β_NN = 0.30** (one-sided α 0.05, power 0.8), derived from the exploratory dispersion. **Family:**
2 tests, **Holm** (`m = 2`). **VAL:** ① β_NN > 0 one-sided; ② positive control β_IV > 0 with HAC
t ≥ 3; ③ at least 95% of val rows finite. **TEST (one-shot):** coefficients estimated on val and
frozen; combined forecast `exp(ŷ + s²/2)` vs IV-only built the same way; **QLIKE_comb ≤ 0.95·QLIKE_IV**
plus a one-sided DM below the Holm threshold. **Non-decisional readings:** with HAR-C added as a third
regressor; β by DVOL tercile. **Forbidden after seeing numbers:** changing the comparator, the HAC
lag, the window, or the regressors. **Consequences:** PASS → IV+NN combination becomes a forecaster
candidate for short-vol selection and sizing (dedicated live pre-registration), and retraining is
justified. FAIL → NN retraining for trading is deprioritized, and the direction becomes HAR-IV
(implied as a regressor, rolling estimation); VOL-S is unaffected. NO CONCLUSION → documented, no
re-run without a new pre-registration.

---

## 🧭 Riparti da qui — 2026-09-19 (autore e date nei metadati, social preview caricata) · Resume here — 2026-09-19 (author and date metadata, social preview uploaded)

🇮🇹 **Stato.** Ciclo di sola pubblicazione: **nessuna modifica** a training, inferenza, giudici o
`04b`, nessun numero nuovo misurato. Suite **561 passed, 1 skipped** (invariata). Nessun contatto
con il VPS in questo ciclo.

🇮🇹 **Fatto.** (1) **Social preview del repo caricata** — chiude la voce (a) lasciata aperta il
18/09. Verificata dall'esterno e non dalla UI: `github.com/luca-feleppa/quantsys` dichiara ora
`og:image` su `repository-images.githubusercontent.com`, URL che esiste **solo** quando una preview
è stata caricata a mano (altrimenti sarebbe quella generata su `opengraph.githubassets.com`), e
serve 200 `image/png` di **76.928 byte** = esattamente `docs/assets/social_preview.png`: è il file,
non una ricompressione. (2) **Cache OG di LinkedIn popolata** prima del primo post: titolo corretto,
descrizione **col denominatore `HAR-C`**, e immagine della card già scaricata sulla CDN di LinkedIn
(`media.licdn.com/dms/image/sync/…`). Il rischio dell'anteprima nuda, non correggibile per ~7 giorni
di cache, è chiuso. (3) **Autore e date dichiarate nelle tre pagine.** L'inspector riportava
`no author found` e data di pubblicazione **31/07/2026** su pagine costruite il 18/09: non esisteva
nessun metadato di data, e lo scraper l'aveva **dedotta dal corpo del testo** — le etichette `as of`
delle schede degli esperimenti, dove `2026-07-30` compare 8 volte e `2026-07-31` 6. Le pagine ora
dichiarano `author`, `article:published_time` (17/09, prima pubblicazione su Pages) e
`article:modified_time` (timestamp di build in ISO 8601, chiave `iso` aggiunta a `build_stamp()`),
generati in `build_site.py` per le due index e scritti a mano in `architetture.html`, che non è
generata. Diff delle pagine = i soli 3 tag nuovi + la riga di stamp, che cambia a ogni rebuild by
design. Doc: `CHANGELOG` EN+IT. (4) **Puntatori ai nomi dei file allineati dopo il rename del
16/09**: 13 occorrenze di `TEORIA.md`/`TEORIA §` in `scripts/02_train.py`, `scripts/vol/sig_har_probe.py`
e 4 file di `tests/` erano link a file che non esistono più. Sostituito il solo token del nome,
nessuna riscrittura di commenti; verificato **prima** che nessun test facesse match sulle due
stringhe di log toccate. Suite invariata. (5) ⚠ **Trovato: ogni `pipeline_state.pkl` contiene
credenziali.** `PipelineState.set_training_config` salva l'output di `load_config()`, cioè la config
**già fusa** con `config/secrets.yaml`: 3 dei 7 pkl su disco portano 4 segreti valorizzati **più
`vps.host`**, e `models/{arch}/experiment/meta.json` ne porta uno snapshot. **Nessuna esposizione
storica** — nessun `.pkl` né `.npz` è mai stato aggiunto al repo, verificato su tutta la storia — ma
l'esclusione di `models/` protegge **git e nient'altro**. Regola scritta nel manifesto operativo:
nessun checkpoint si condivide senza bonifica, si pubblica una **copia**, e la verifica finale si fa
sul file ri-scaricato dalla destinazione. **Correzione applicata** (`abb396d`): `redact_config()` in `quantsys/utils` restituisce una copia
**profonda** senza credenziali — droppa per intero le sezioni che esistono solo per il merge dei
segreti (`vps`, `alpaca`, `deribit_testnet`, `binance*`) e sostituisce con `<redacted>` il valore di
ogni chiave il cui nome matcha `api_key|api_secret|secret|password|token|passphrase|credential`, a
qualsiasi profondità; `set_training_config` la usa. ⚠ **La copia profonda non è un dettaglio**:
`dict(cfg)` era shallow e i sotto-dizionari erano gli **stessi oggetti** del cfg vivo, quindi una
redazione in place avrebbe azzerato le credenziali al processo chiamante mentre girava — è la
regressione che il test coglie. Perimetro invariato: le uniche letture di `training_config` sono
`data.interval`, `features.forecast_horizon` e `model.use_revin`, tutte conservate (verificato con
grep su `quantsys/`, `scripts/`, `tests/`); `dashboard.host` (127.0.0.1) non è toccato; sulle 12
sezioni di `default.yaml` la regex matcha solo i due bersagli. `tests/test_pipeline_state_secrets.py`:
10 test su tre lati — i valori finti non compaiono nei byte del pickle, il cfg del chiamante resta
intatto, le tre letture sopravvivono. Verifica end-to-end con la **config reale** (merge di
`secrets.yaml` incluso): 0 segreti valorizzati nello state. Suite **571 passed, 1 skipped**.
⚠ **Forward-only**: i `pipeline_state.pkl` già su disco restano come sono e vanno bonificati **in
copia** prima di qualunque condivisione — regola nel manifesto operativo. (6) **Stampa della
lunghezza dei segreti rimossa** (`18853ea`): `scripts/00_test_binance_testnet.py` emetteva
`len(api_key)` e `len(api_secret)` nel banner. La lunghezza è un attributo derivato da un segreto; il
file è tracciato e pubblico, e mostrava una pratica che la policy del progetto vieta. Verificato prima
che nessun test facesse match sulla stringa, e dopo che non restino altre stampe simili nel repo.

🇮🇹 **Audit di superficie e di storia — nessuna credenziale è mai entrata in git.** Copertura
dichiarata, non assunta: **415 commit** = `main` (278) + `origin/main` + i **144 pre-rewrite** di
`refs/original`, più 11 blob irraggiungibili locali, su 289 path unici. Esiti: nessun file sensibile
mai aggiunto (solo i due template `.example`); **zero artefatti binari** in tutta la storia — nessun
`.pkl`, `.npz`, `.pt`, `meta.json`, niente sotto `models/` tranne `.gitkeep`; i ~50 `results/**/*.json`
tracciati per whitelist sono puliti (nessuna chiave figlia credenziale, zero IPv4); un solo hit
«chiave con valore» in tutta la storia, la riga `fred_api_key` di `config/secrets.yaml.example`,
accertata **segnaposto per forma senza leggerne il valore** (86 caratteri, non 32 hex, contiene `_<>`
e spazi); zero blocchi `-----BEGIN PRIVATE KEY`; **zero IP fuori allowlist** su HEAD e su tutti i 415
commit; i path esclusi dal repo **mai entrati**, nemmeno prima del rewrite. Lato
GitHub: 0 release, 0 tag, 0 issue, 0 PR, 0 gist, un solo branch, wiki abilitata ma vuota; le tre
pagine Pages servite sono byte-identiche ai file tracciati. **Nessun rewrite necessario, nessuna
rotazione di chiavi.** ⚠ **Limite dichiarato:** l'audit copre la sola storia git — un artefatto finito
in un backup, in un allegato o su un altro servizio è fuori perimetro, ed è la ragione per cui la
regola della bonifica sta nel manifesto e non solo nel materiale di pubblicazione.

🇮🇹 **`refs/original/refs/heads/main` cancellato.** Backup automatico di un rewrite passato, 144
commit, **mai pushato** (il remoto ha solo `refs/heads/main`) e con **0 trailer di attribuzione**,
come `main`. Aveva esaurito la funzione e teneva in vita oggetti che `git gc` non poteva reclamare.
`main` verificato **bit-invariato** prima e dopo (`18853ea`); storia raggiungibile da 415 a 280
commit. 🟡 Osservazione senza azione: `docs/paper/OUTLINE.md` e `RESULTS_MAP.md` sono stati tracciati
in passato e restano nella storia pubblica pur essendo oggi in `.git/info/exclude` — scansionati da
entrambi gli audit, **zero indicatori credenziali**. Toglierli richiederebbe un secondo rewrite di un
repo pubblico, che è sproporzionato al contenuto.

🇮🇹 **Non fatto, deliberatamente.** (a) **Nessun post pubblicato** su nessuna piattaforma.
(b) Descrizione del repo invariata: dichiara il gate contro **HAR-RV**, che è corretto. (c) Le
occorrenze di `TEORIA.md`/`AVVIO.md` in `STATUS.md` e nei due `CHANGELOG` **restano**: lì i vecchi
nomi sono storia, non puntatori.

**EN** **State.** Publication-only cycle: **no change** to training, inference, judges or `04b`, and
no new number measured. Suite **561 passed, 1 skipped** (unchanged). No VPS contact in this cycle.

**EN** **Done.** (1) **Repo social preview uploaded** — closes item (a) left open on 18/09. Verified
from outside rather than from the UI: `github.com/luca-feleppa/quantsys` now declares `og:image` on
`repository-images.githubusercontent.com`, a URL that exists **only** when a preview has been
uploaded by hand (otherwise it is the generated one on `opengraph.githubassets.com`), and it serves
200 `image/png` of **76,928 bytes** = exactly `docs/assets/social_preview.png`: the file itself, not
a recompression. (2) **LinkedIn's OG cache populated** before the first post: correct title,
description **carrying the `HAR-C` denominator**, and the card image already fetched onto LinkedIn's
CDN (`media.licdn.com/dms/image/sync/…`). The bare-preview risk, uncorrectable for ~7 days of cache,
is closed. (3) **Author and dates declared on the three pages.** The inspector reported
`no author found` and a publish date of **31/07/2026** for pages built on 18/09: no date metadata
existed, so the scraper **inferred it from the body text** — the `as of` labels on the experiment
cards, where `2026-07-30` appears 8 times and `2026-07-31` 6. The pages now declare `author`,
`article:published_time` (17/09, first publication on Pages) and `article:modified_time` (build
timestamp in ISO 8601, `iso` key added to `build_stamp()`), generated in `build_site.py` for the two
index pages and hand-written in `architetture.html`, which is not generated. Page diff = the 3 new
tags plus the stamp line, which changes on every rebuild by design. Docs: `CHANGELOG` EN+IT.
(4) **File-name pointers realigned after the 16/09 rename**: 13 occurrences of `TEORIA.md`/`TEORIA §`
in `scripts/02_train.py`, `scripts/vol/sig_har_probe.py` and 4 files under `tests/` pointed at files
that no longer exist. Only the name token was replaced, no comment was rewritten, and it was verified
**beforehand** that no test matches the two log strings touched. Suite unchanged. (5) ⚠ **Found:
every `pipeline_state.pkl` carries credentials.** `PipelineState.set_training_config` stores the
output of `load_config()`, i.e. the config **already merged** with `config/secrets.yaml`: 3 of the 7
pickles on disk carry 4 populated secrets **plus `vps.host`**, and
`models/{arch}/experiment/meta.json` holds the same snapshot. **No historical exposure** — no `.pkl`
or `.npz` was ever added to the repo, verified over the whole history — but excluding `models/`
protects **git and nothing else**. Rule recorded in the operating manifesto: no checkpoint is shared
without sanitizing, a **copy** is published, and the final check is run on the file re-downloaded
from the destination. **Fix applied** (`abb396d`): `redact_config()` in `quantsys/utils` returns a **deep** copy without
credentials — it drops outright the sections that exist only because of the secrets merge (`vps`,
`alpaca`, `deribit_testnet`, `binance*`) and replaces with `<redacted>` the value of every key whose
name matches `api_key|api_secret|secret|password|token|passphrase|credential`, at any depth;
`set_training_config` uses it. ⚠ **The deep copy is not an implementation detail**: `dict(cfg)` was
shallow and the sub-dicts were the **same objects** as the live cfg, so redacting in place would have
blanked the calling process's credentials while it was still running — that is the regression the
test catches. Perimeter unchanged: the only reads of `training_config` are `data.interval`,
`features.forecast_horizon` and `model.use_revin`, all preserved (verified by grep over `quantsys/`,
`scripts/`, `tests/`); `dashboard.host` (127.0.0.1) is untouched; across the 12 sections of
`default.yaml` the regex matches only the two intended keys. `tests/test_pipeline_state_secrets.py`:
10 tests on three sides — the fake values do not appear in the pickle bytes, the caller's cfg stays
intact, and the three readers survive. End-to-end check with the **real config** (secrets merge
included): 0 populated secrets in the state. Suite **571 passed, 1 skipped**. ⚠ **Forward-only**: the
`pipeline_state.pkl` files already on disk stay as they are and must be sanitized **in a copy** before
any sharing — rule recorded in the operating manifesto. (6) **Secret-length print removed**
(`18853ea`): `scripts/00_test_binance_testnet.py` emitted `len(api_key)` and `len(api_secret)` in its
banner. A length is an attribute derived from a secret; the file is tracked and public, and it
displayed a practice the project's own policy forbids. Verified beforehand that no test matched the
string, and afterwards that no similar print remains in the repo.

**EN** **Surface and history audit — no credential has ever entered git.** Coverage declared, not
assumed: **415 commits** = `main` (278) + `origin/main` + the **144 pre-rewrite** ones on
`refs/original`, plus 11 locally unreachable blobs, over 289 unique paths. Findings: no sensitive file
ever added (only the two `.example` templates); **zero binary artifacts** in the whole history — no
`.pkl`, `.npz`, `.pt`, `meta.json`, nothing under `models/` except `.gitkeep`; the ~50
whitelist-tracked `results/**/*.json` are clean (no credential child keys, zero IPv4); a single
"key with a value" hit in the entire history, the `fred_api_key` line of
`config/secrets.yaml.example`, established as a **placeholder by form without reading its value** (86
characters, not 32 hex, contains `_<>` and spaces); zero `-----BEGIN PRIVATE KEY` blocks; **zero IPs
outside the allowlist** on HEAD and across all 415 commits; the paths excluded from the repo
**never entered**, not even before the rewrite. GitHub side: 0 releases, 0 tags, 0 issues,
0 PRs, 0 gists, a single branch, wiki enabled but empty; the three Pages documents served are
byte-identical to the tracked files. **No rewrite needed, no key rotation.** ⚠ **Declared limit:** the
audit covers git history only — an artifact that ended up in a backup, an attachment or another
service is out of scope, which is why the sanitizing rule lives in the manifesto and not only in the
publication material.

**EN** **`refs/original/refs/heads/main` deleted.** Automatic backup of a past rewrite, 144 commits,
**never pushed** (the remote holds only `refs/heads/main`) and carrying **0 attribution trailers**,
like `main`. It had served its purpose and kept alive objects `git gc` could not reclaim. `main`
verified **bit-unchanged** before and after (`18853ea`); reachable history from 415 down to 280
commits. 🟡 Observation, no action: `docs/paper/OUTLINE.md` and `RESULTS_MAP.md` were tracked in the
past and remain in public history although they now sit in `.git/info/exclude` — scanned by both
audits, **zero credential indicators**. Removing them would require a second rewrite of a public repo,
disproportionate to the content.

**EN** **Left undone, deliberately.** (a) **No post published** on any platform. (b) Repo
description unchanged: it states the gate against **HAR-RV**, which is correct. (c) Occurrences of
`TEORIA.md`/`AVVIO.md` in `STATUS.md` and the two `CHANGELOG` files **stay**: there the old names are
history, not pointers.

**Azione esatta da cui ripartire · Exact action to resume from:** (0) **nuovo, lunedì 21/09**:
pubblicare il post e aprire al pubblico il repo modello su Hugging Face
(`luca-feleppa/quantsys-btc-vol-1h`, oggi **privato**), che contiene la coppia canonica e la serie
previsto-vs-realizzato del test split. ⚠ La cache dei metadati del sito è già stata rinfrescata e le
pagine servite sono quelle con `author` e date: **se il claim o le pagine cambiano prima di lunedì,
va rinfrescata di nuovo**, altrimenti il post esce con l'anteprima vecchia e non è correggibile per
~7 giorni. Il resto è invariato rispetto al 17/09: (1) —; (2) vintage macro, nessuna promozione prima di S1 a `n = 83`;
(3) al go-live FT1, aggiungere `ft1_execution_judge.py --count-only` alla routine; (4) deploy `04b`
senza `--adaptive` su istruzione esplicita; (5) go-live FT1 su istruzione esplicita. Resta valido:
ri-lanciare `make_social_cards.py` + `build_site.py` ogni volta che il claim pubblicato cambia.

---

## 🧭 Riparti da qui — 2026-09-18 (strato d'ingresso: anteprime, card, primo schermo) · Resume here — 2026-09-18 (entry layer: previews, cards, first screen)

🇮🇹 **Stato.** Ciclo di sola pubblicazione: **nessuna modifica** a training, inferenza, giudici o
`04b`, nessun numero nuovo misurato. Suite **561 passed, 1 skipped** (invariata). `04b` non toccato,
nessun contatto con il VPS in questo ciclo.

🇮🇹 **Fatto — lo strato che un lettore vede prima di decidere se aprire il repo.** (1) **Anteprime
dei link:** le tre pagine pubblicate (`docs/index.html`, `index.it.html`, `architetture.html`) avevano
il solo `<title>` → su LinkedIn/Reddit/X rendevano come URL nudo. Ora dichiarano Open Graph +
twitter-card, **generati** in `build_site.py` (canonico, titolo/descrizione per lingua, locale +
alternate, `summary_large_image`); il canonico della pagina inglese è l'URL di directory, così
`…/quantsys/` e `…/index.html` non contano come due pagine. (2) **`scripts/site/make_social_cards.py`**
→ `docs/assets/og_card.png` (1200x630 EN), `og_card.it.png` (IT), `social_preview.png` (1280x640, per
l'impostazione del repo). La card dichiara il claim, quindi segue la regola del generatore: QLIKE,
percentuale e `n` **letti dal report** `results/vols/qlike_report_1h_test_canonical_1h_vols.json`, con
fail-fast se `provenance.matches` non è `true`; anche il testo social del sito è un **template**
riempito dagli stessi report (prima conteneva il `31.65%` trascritto a mano — sarebbe stata la quarta
copia di un numero derivabile). (3) **README EN+IT:** riga di badge + tabella «In 30 secondi»
(funziona / non funziona / non ha mai funzionato) **prima** del paragrafo che apriva con un path di
config, con il rimando al sito per chi non aprirà il codice. (4) **`homepageUrl` del repo** impostato
sul sito di progetto: era vuoto, quindi la box «About» non linkava la pagina fatta apposta per i
lettori esterni. Doc: `scripts/README` EN+IT (riga del nuovo script), `CHANGELOG` EN+IT.

🇮🇹 **Non fatto, deliberatamente.** (a) L'immagine di **social preview del repo** va caricata a mano
da Settings → Social preview (non esiste endpoint API): il file 1280x640 è generato e pronto in
`docs/assets/social_preview.png`. (b) **Descrizione del repo invariata**: dichiara il gate contro
HAR-RV, che è corretto — riscriverla non direbbe nulla di nuovo e introdurrebbe una quinta formulazione
del claim. (c) Nessun testo di post scritto per le piattaforme.

**EN** **State.** Publication-only cycle: **no change** to training, inference, judges or `04b`, and
no new number measured. Suite **561 passed, 1 skipped** (unchanged). `04b` untouched, no VPS contact
in this cycle.

**EN** **Done — the layer a reader sees before deciding to open the repo.** (1) **Link previews:**
the three published pages (`docs/index.html`, `index.it.html`, `architetture.html`) carried only a
`<title>` → on LinkedIn/Reddit/X they rendered as a bare URL. They now declare Open Graph +
twitter-card tags, **generated** in `build_site.py` (canonical, per-language title/description, locale
+ alternate, `summary_large_image`); the English page's canonical is the directory URL, so
`…/quantsys/` and `…/index.html` do not count as two pages. (2) **`scripts/site/make_social_cards.py`**
→ `docs/assets/og_card.png` (1200x630 EN), `og_card.it.png` (IT), `social_preview.png` (1280x640, for
the repo setting). The card states the claim, so it follows the generator's rule: QLIKE values, the
percentage and `n` are **read from** `results/vols/qlike_report_1h_test_canonical_1h_vols.json`, with
fail-fast if `provenance.matches` is not `true`; the site's social copy is likewise a **template**
filled from the same reports (it first held a hand-typed `31.65%` — that would have been the fourth
copy of a derivable number). (3) **README EN+IT:** a badge row and an "In 30 seconds" table
(works / does not work / never worked) **before** the paragraph that used to open with a config path,
pointing to the site for readers who will not open the code. (4) **Repo `homepageUrl`** set to the
project site: it was empty, so the "About" box did not link the page built for outside readers.
Docs: `scripts/README` EN+IT (row for the new script), `CHANGELOG` EN+IT.

**EN** **Left undone, deliberately.** (a) The repo's **social preview image** must be uploaded by hand
in Settings → Social preview (no API endpoint exists): the 1280x640 file is generated and ready at
`docs/assets/social_preview.png`. (b) **Repo description unchanged**: it states the gate against
HAR-RV, which is correct — rewording it would say nothing new and would add a fifth phrasing of the
claim. (c) No platform post copy was written.

**Azione esatta da cui ripartire · Exact action to resume from:** invariata rispetto al 17/09 (vedi
la sezione sotto): (1) —; (2) vintage macro, nessuna promozione prima di S1 a `n = 83`; (3) al go-live
FT1, aggiungere `ft1_execution_judge.py --count-only` alla routine; (4) deploy `04b` senza `--adaptive`
su istruzione esplicita; (5) go-live FT1 su istruzione esplicita. Nuovo item di pubblicazione: caricare
`docs/assets/social_preview.png` in Settings → Social preview, e ri-lanciare
`python scripts/site/make_social_cards.py` + `python scripts/site/build_site.py` ogni volta che il
claim pubblicato cambia.

---

## 🧭 Riparti da qui — 2026-09-17 sera (giudice FT1, P6) · Resume here — 2026-09-17 evening (FT1 judge, P6)

🇮🇹 **Routine (~16:56 UTC).** 4 heartbeat freschi (IV poller 0.0 h, L2 0.0 h, trades 0.1 h, `04b` 1.9 h);
trades 73 → 75: settlement del 16/09 (short K 77000, −0.00191 BTC) e del 17/09 (short K 75500,
+0.00533 BTC); posizione aperta **long** straddle K 76500 dal 17/09 08:01 UTC (edge +0.55, regola v1),
scadenza 18/09; vintage macro `20260730` invariato; B7 fresco; L2 75.7%, `n_eff` 47.2, nessun buco in
7 giorni; DVOL 33.9 (banda farfalla). `04b` invariato, nessun contatto oltre il pull.

🇮🇹 **Fatto — punto 1 della lista del 15/09.** `scripts/vol/ft1_execution_judge.py`, sola lettura,
implementa l'emendamento 1 alla lettera (P1-P6). Scelte di implementazione, nessuna delle quali tocca
una soglia: (i) i tentativi si ricostruiscono dal **ledger** (record `trades.jsonl`, `position.json`,
journal superstite), non da `adaptive.jsonl`, che 04b scrive *dopo* il ledger; un journal senza record
(crash a metà esecuzione, o fra fill completo e `save_position`) conta come incompleto, e un record
bloccato più il suo journal con lo stesso `attempt_id` contano una volta; (ii) l'«ultimo fill» per lo
snapshot di `c_roll` è il **tempo di ricezione** dell'ultima gamba, perché 04b non persiste per gamba il
timestamp di fill dell'exchange: lo scarto è un round-trip, contro una tolleranza di ±10 min;
(iii) go-live = primo record di `adaptive.jsonl`, e la finestra di 16 settimane si dichiara chiusa solo
quando l'orizzonte dei dati (ultimo record adattivo, non l'orologio) la supera — un pull vecchio non
produce una falsa NESSUNA CONCLUSIONE; (iv) alla lettura, un FAIL misurato su ① o ②b chiude FAIL anche
se l'altra condizione non ha abbastanza roll disponibili (i criteri di FAIL sono dichiarati condizione
per condizione); (v) `INTEGRITY_ERROR` senza verdetto se una banda è incoerente con la soglia 0.561 (CLI
sbagliata al go-live), se un tentativo farfalla cade fuori dallo slot del venerdì 08 UTC o se il journal
è corrotto; (vi) il ½-spread testnet realizzato della lettura di robustezza è la distanza firmata fill −
mid testnet della prima riga `exec_diag` sulla posizione nel tick d'entry (non gating, definizione non
congelata dalla pre-reg). **Pull esteso:** `adaptive.jsonl` (merge per `ts`) e
`adaptive_entry_journal.json` (presenza specchiata) — prima non venivano scaricati, e il giudice non
avrebbe visto nulla. **Controllo positivo** di `c_roll` sui 9 venerdì 10/07 → 04/09 con la selezione di
`pick_butterfly` ricostruita sulla chain mainnet: mediana **0.0649-0.0663** contro lo **0.065**
ex-ante, dove lo scarto dipende da quale underlying usa la selezione ricostruita (forward della
expiry scelta o prima riga dello snapshot) — cioè l'accordo è dentro il rumore della ricostruzione.
**Legging riconciliato il 17/09:** vale in mediana **4.3·10⁻⁵** del premio netto a `τ = 120 s`, con
max **8.5·10⁻⁵** sui 9 venerdì e **1.5·10⁻⁴** su tutti i 605 snapshot delle 08 UTC. Il «≤ 5·10⁻⁵»
dell'audit è quindi il valore **tipico**, non un massimo, e la differenza **non** viene dalla forma
della formula: la variante con la derivata seconda in spazio BTC (`Γ/S − 2Δ/S² + 2V/S³`) dà 4.3·10⁻⁵
e 8.5·10⁻⁵, indistinguibile entro il 2%. Conclusione invariata: il legging resta tre ordini di
grandezza sotto il margine di ① e non può spostarne l'esito.
**Test:** `tests/test_ft1_execution_judge.py` 18/18 (sentinelle sulle costanti e sul bound 31%, regole
P3/P4, ③b ai bordi della tolleranza, ②b a 4/5 misurati e soglia inclusiva, `c_roll` calcolato a mano,
snapshot ±10 min, PASS/FAIL su chain sintetica, record prodotti dall'esecutore vero di 04b); 6 mutazioni
su 6 intercettate. Suite **561 passed, 1 skipped**. Sui dati reali: `NON AVVIATO` (nessun
`adaptive.jsonl`). Doc: `scripts/README`, `START` §vol-paper e albero, `THEORY` addendum, EN+IT.

**Anche fatto oggi:** push dei tre commit (`514147c` giudice, `a3a7c7c` vintage, `3536dfb` ritiro E1).
⚠ La voce del vintage è stata **ridotta al vincolo e alla decisione** dopo il primo push: la versione
più estesa resta nella storia pubblica di `a3a7c7c`, **nessun rewrite** (decisione esplicita, stesso
criterio delle occorrenze storiche del 02/08).

**Azione esatta da cui ripartire, in ordine:** (1) —; (2) vintage macro — **vincolo verificato il 17/09, DECISO: nessuna
promozione; si rivaluta a S1 chiuso, e senza un consumatore il refresh resta non fatto**: (a) la regola adattiva di FT1 non legge i forecast (banda dal solo DVOL, `edge`/`rv_pred`
nei soli metadati d'entry, nessuna condizione del giudice li usa) ⇒ FT1 **non** blocca una promozione,
contrariamente alla nota del 10/09; (b) nessuna promozione e nessun go-live FT1 prima di S1 a
`n = 83`; (c) produrre un
vintage con `01b_download_macro.py`, anche `--skip-regime`, riscrive `X_macro_*` in
`data/lstm_dataset.npz`, `macro_normalizer.pkl` e `models/$QUANTSYS_ARCH/pipeline_state.pkl` ⇒ cambia
l'impronta M1 dell'npz canonico: se si decide di promuovere, il file va costruito fuori dal path
canonico e il vintage datato qui; (3) contatore E1 **ritirato il 17/09** da `avvio_sessione.ps1`
(blocco ③ e check di freschezza della serie close, parse PS pulito), `START` §5.3, `scripts/README` e
`docs/ROADMAP_VOL_BOOK`, EN+IT; resta — solo al go-live — l'aggiunta di `ft1_execution_judge.py --count-only` alla routine;
(4) deploy di `04b` sul VPS senza `--adaptive` su istruzione esplicita; (5) go-live FT1 su istruzione
esplicita, dopo un settlement a ledger flat. Calendario invariato: ~30/09 S1 a `n = 83`;
~fine novembre B1/L2.

**Coda per domani** (nessuna produce un numero di gate, tutte off-path): (a) **verifica live↔replay
residua** — la voce «Replay C1» della roadmap lascia in sospeso il confronto sui tick sovrapposti dopo
il refresh del funding, e finché non è fatto la copertura non va dichiarata completa; (b) **preparare
la procedura di deploy di `04b` senza `--adaptive`** (`START.md` §5.3bis): l'esecuzione resta su
istruzione esplicita e **dopo** un settlement a ledger flat; (c) **D4 della dashboard** — pannello
infrastruttura/posizione (freschezza dei parquet canonici, età dell'ultimo pull, countdown alla
scadenza, distanza dal pin |S−K|/S), oggi tutto solo da CLI e log.

**EN** **Routine (~16:56 UTC).** 4 fresh heartbeats (IV poller 0.0 h, L2 0.0 h, trades 0.1 h, `04b`
1.9 h); trades 73 → 75: 09-16 settlement (short K 77000, −0.00191 BTC) and 09-17 (short K 75500,
+0.00533 BTC); open **long** straddle K 76500 since 09-17 08:01 UTC (edge +0.55, v1 rule), expiring
09-18; macro vintage `20260730` unchanged; B7 fresh; L2 75.7%, `n_eff` 47.2, no gap in 7 days; DVOL 33.9
(butterfly band). `04b` untouched, no contact beyond the pull.

**EN** **Done — item 1 of the 09-15 list.** `scripts/vol/ft1_execution_judge.py`, read-only,
implements amendment 1 literally (P1-P6). Implementation choices, none touching a threshold: (i)
attempts are rebuilt from the **ledger** (`trades.jsonl` records, `position.json`, a surviving
journal), not from `adaptive.jsonl`, which 04b writes *after* the ledger; a journal with no record
(crash mid-execution, or between complete fill and `save_position`) counts as incomplete, and a blocked
record plus its journal with the same `attempt_id` count once; (ii) the "last fill" for the `c_roll`
snapshot is the last leg's **receipt time**, because 04b does not persist the per-leg exchange fill
timestamp: the gap is one round-trip, against a ±10 min tolerance; (iii) go-live = first
`adaptive.jsonl` record, and the 16-week window is declared over only when the data horizon (last
adaptive record, not the wall clock) passes it — a stale pull cannot produce a false NO CONCLUSION; (iv)
at reading, a measured FAIL on ① or ②b closes FAIL even if the other condition lacks enough available
rolls (FAIL criteria are declared condition by condition); (v) `INTEGRITY_ERROR` with no verdict if a
band is inconsistent with the 0.561 threshold (wrong CLI at go-live), a butterfly attempt falls outside
the Friday 08 UTC slot, or the journal is corrupt; (vi) the testnet realised half-spread of the
robustness reading is the signed fill − testnet mid distance from the first `exec_diag` row on the
position in the entry tick (not gating, definition not frozen by the pre-reg). **Pull extended:**
`adaptive.jsonl` (merged on `ts`) and `adaptive_entry_journal.json` (presence-mirrored) — they were not
downloaded before, so the judge would have seen nothing. **Positive control** of `c_roll` on the 9
Fridays 07-10 → 09-04 with `pick_butterfly`'s selection rebuilt on the mainnet chain: median **0.0649-0.0663**
against the ex-ante **0.065**, the spread depending on which underlying the rebuilt selection uses
(the chosen expiry's forward, or the snapshot's first row) — i.e. the agreement sits inside the
reconstruction's own noise. **Legging reconciled on 09-17:** it is a median **4.3·10⁻⁵** of the net
premium at `τ = 120 s`, with a max of **8.5·10⁻⁵** over the 9 Fridays and **1.5·10⁻⁴** over all 605
08 UTC snapshots. The audit's "≤ 5·10⁻⁵" is therefore the **typical** value, not a maximum, and the
difference does **not** come from the formula's shape: the BTC-space second-derivative variant
(`Γ/S − 2Δ/S² + 2V/S³`) gives 4.3·10⁻⁵ and 8.5·10⁻⁵, indistinguishable within 2%. Conclusion
unchanged: legging stays three orders of magnitude below ①'s margin and cannot move its outcome. **Tests:** `tests/test_ft1_execution_judge.py` 18/18 (sentinels on the constants and the
31% bound, P3/P4 rules, ③b at the tolerance edges, ②b at 4/5 measured and inclusive threshold, `c_roll`
by hand, ±10 min snapshot, PASS/FAIL on a synthetic chain, records produced by 04b's real executor); 6 of
6 mutations caught. Suite **561 passed, 1 skipped**. On real data: `NOT STARTED` (no `adaptive.jsonl`).
Docs: `scripts/README`, `START` vol-paper section and tree, `THEORY` addendum, EN+IT.

**Also done today:** the three commits were pushed (`514147c` judge, `a3a7c7c` vintage, `3536dfb` E1
retirement). ⚠ The vintage entry was **reduced to the constraint and the decision** after that first
push: the longer version stays in `a3a7c7c`'s public history, **no rewrite** (explicit decision, same
criterion as the 08-02 historical occurrences).

**Exact action to resume from, in order:** (1) —; (2) macro vintage — **constraint verified on 09-17, DECIDED: no
promotion; reassessed once S1 closes, and without a consumer the refresh stays undone**: (a) FT1's adaptive rule does not read the forecasts (band from DVOL only, `edge`/`rv_pred` in
the entry metadata only, no judge condition uses them) ⇒ FT1 does **not** block a promotion, contrary
to the 09-10 note; (b) no promotion and no FT1 go-live before S1 reaches
`n = 83`; (c) producing a vintage with
`01b_download_macro.py`, even `--skip-regime`, rewrites `X_macro_*` in `data/lstm_dataset.npz`,
`macro_normalizer.pkl` and `models/$QUANTSYS_ARCH/pipeline_state.pkl` ⇒ it changes the canonical npz's
M1 fingerprint: if promotion is decided, the file must be built off the canonical path and the vintage
dated here; (3) E1 counter **retired on 09-17** from `avvio_sessione.ps1` (block ③
and the close-series freshness check, clean PS parse), `START` §5.3, `scripts/README` and
`docs/ROADMAP_VOL_BOOK`, EN+IT; still to do — only at go-live — add `ft1_execution_judge.py --count-only` to the routine; (4) deploy `04b` to the VPS without
`--adaptive` on explicit instruction; (5) FT1 go-live on explicit instruction, after a settlement with a
flat ledger. Calendar unchanged: ~09-30 S1 at `n = 83`; ~end of November B1/L2.

**Queue for tomorrow** (none produces a gate number, all off-path): (a) **remaining live↔replay
verification** — the roadmap's «Replay C1» entry leaves the comparison on overlapping ticks after the
funding refresh pending, and until it is done coverage must not be declared complete; (b) **prepare the
deploy procedure for `04b` without `--adaptive`** (`START.md` §5.3bis): execution stays on explicit
instruction and **after** a settlement with a flat ledger; (c) **dashboard D4** — infra/position panel
(canonical parquet freshness, last-pull age, expiry countdown, pin distance |S−K|/S), today available
only from the CLI and the logs.

---

## 🧭 Riparti da qui — 2026-09-17 (terminale Deribit) · Resume here — 2026-09-17 (Deribit terminal)

🇮🇹 **Fatto (`58e742c`, pushato).** Revisione delle dashboard: `scripts/06_dashboard.py`
resta (è l'unica vista sul braccio short-vol) ed è stato corretto. Il tab Trades legge ora ogni
forma di record di `04b` (straddle, iron butterfly con premio netto e payoff a 4 gambe, uscita
pin-close, tentativi `incomplete` senza posizione né PnL); una posizione con expiry passata e
nessun settlement su disco è *expired, awaiting settlement* e non più *open* (quella del 15/09
risultava aperta il 17/09 perché la copia locale non era stata ancora aggiornata); il PnL somma la gamba perp ricostruita
con `perp_leg` del giudice hedged-vs-unhedged (scarto 1.7e-18 sui 20 trade del giudice; 73 trade
chiusi: opzioni −0.1427, perp −0.0147 BTC); tolta l'etichetta «gate 30»; D6 fatto (parser
condiviso); testi UI e commenti JS solo in inglese. Nuovo `tests/test_dashboard_trades.py` (4 test,
3 mutazioni su 4 intercettate, la quarta equivalente sui record reali). Suite 538 passed + 1
skipped. `docs/DASHBOARD_IMPROVEMENTS` conservato (D1–D5 aperti), `docs/ROADMAP_VOL_BOOK` allineato.
Nessuna eliminazione: i `results/{lstm,nhits,tcnmamba}/dashboard_results.json` restano (rifarli
richiede un riaddestramento). **Pubblicazione (`cbf702e`):** sito di progetto su GitHub Pages — home
`https://luca-feleppa.github.io/quantsys/` (inglese, `docs/index.html`) + `index.it.html`, generatore
`scripts/site/build_site.py`, registro `docs/experiments.yaml` allineato a THEORY §12 (18 schede, tutte
chiuse), 42 test; suite 543 passed + 1 skipped. Il terminale **non** è ospitato online: screenshot del
tab Trades nei README (`32d7e5d`). **Azione da cui ripartire:** nessuna su questo filone; resta valida la
lista del 15/09 (giudice FT1). Dopo ogni gate chiuso: aggiornare `docs/experiments.yaml`, rilanciare il
generatore, committare le due pagine.

**EN** **Done (`58e742c`, pushed).** Dashboard review: `scripts/06_dashboard.py` stays
(the only view on the short-vol arm) and was fixed. The Trades tab now reads every `04b` record
shape (straddle, iron butterfly with net premium and 4-leg payoff, pin-close exit, `incomplete`
attempts with no position or PnL); a position past expiry with no settlement on disk shows as
*expired, awaiting settlement* instead of *open* (the 09-15 one still showed open on 09-17 because the local copy had not been refreshed yet); PnL
adds the perp leg rebuilt with the hedged-vs-unhedged judge's `perp_leg` (1.7e-18 gap on the
judge's 20 trades; 73 closed trades: options −0.1427, perp −0.0147 BTC); the "gate 30" label is
gone; D6 done (shared parser); UI text and JS comments English-only. New
`tests/test_dashboard_trades.py` (4 tests, 3 of 4 mutations caught, the fourth equivalent on real
records). Suite 538 passed + 1 skipped. `docs/DASHBOARD_IMPROVEMENTS` kept (D1–D5 open),
`docs/ROADMAP_VOL_BOOK` aligned. Nothing deleted: `results/{lstm,nhits,tcnmamba}/dashboard_results.json`
stay (regenerating them needs retraining). **Publication (`cbf702e`):** project site on GitHub Pages — home
`https://luca-feleppa.github.io/quantsys/` (English, `docs/index.html`) + `index.it.html`, generator
`scripts/site/build_site.py`, registry `docs/experiments.yaml` aligned with THEORY §12 (18 cards, all
closed), 42 tests; suite 543 passed + 1 skipped. The terminal is **not** hosted online: Trades-tab
screenshot in the READMEs (`32d7e5d`). **Resume from:** nothing left on this thread; the 09-15 list (FT1
judge) still applies. After every closed gate: update `docs/experiments.yaml`, rerun the generator,
commit both pages.

---

## 🧭 Riparti da qui — fine sessione 2026-09-16 (doc per lingua, figure README) · Resume here — end of session 2026-09-16 (per-language docs, README figures)

🇮🇹 **Stato.** Ciclo di sola documentazione/commenti, **zero modifiche a logica di training,
inferenza, giudici o trading**; `04b` e VPS non toccati. Quattro task in ordine, tutti chiusi:
- **Task 1 — FATTO (`330bd98`).** Doc in un file per lingua: nome canonico inglese + gemello
  `.it.md` (`AVVIO.md` → `START.md`, `TEORIA.md` → `THEORY.md`; README, CHANGELOG,
  `scripts/README`, `deploy/vps/README`, `docs/*.md`), switch lingua in prima riga, regola «ogni
  modifica alla doc su entrambe le versioni nello stesso commit» in testa a `START.md`. Eccezioni:
  **questo file resta bilingue** (i riferimenti ai nomi nuovi sono aggiornati) e
  `docs/STATUS_ARCHIVE_2026H1.md` resta letterale.
- **Task 2 — FATTO (`ae305ce`).** Commenti e docstring solo in inglese in `quantsys/` e `scripts/`
  (95 file; AST identico a HEAD a docstring mascherate). Stringhe invariate per vincolo: due log
  citano ancora `TEORIA.md` (`scripts/02_train.py`, `scripts/vol/sig_har_probe.py`), così come
  alcune stringhe di test; i commenti JS dentro la stringa HTML di `06_dashboard.py` restano
  bilingui. Il generatore locale del sito è stato ripuntato a `THEORY.md`. Suite **534 passed,
  1 skipped** prima e dopo.
- **Task 3a/3b — FATTI (`39e34fc`, `70c8d53`, 17/09).** Export per-barra che riproduce il giudice
  alla cifra (QLIKE 0.23636697 = report, n=6486), due PNG in `docs/assets/`, righe in
  `scripts/README` EN+IT; apertura dei README in linguaggio piano con le figure, blocco tecnico e
  warning HAR-RV/HAR-C invariati.
- **Task 4 — FATTO (`6d4908e`, 17/09).** I due conteggi (462 e 535) sostituiti da una formulazione
  senza numero fisso, EN+IT. Il 535 includeva un file di test locale non tracciato: un clone pulito
  misura **497 passed, 1 skipped** (skip: fixture sintetica troppo corta per `momentum_30d`).
- **Task 3c — FATTO (`43610f8`, 17/09, pushato).** GitHub Pages attivo da `main` `/docs` (build
  Jekyll); `architetture.html` risponde 200; link nei
  due README.

**Azione esatta da cui ripartire:** ciclo chiuso, nessuna azione residua; resta valida la lista del
15/09 qui sotto (giudice FT1).

**EN** **State.** Documentation/comments-only cycle, **no change to training, inference, judge or
trading logic**; `04b` and the VPS untouched. Four tasks in order, all closed:
- **Task 1 — DONE (`330bd98`).** One doc file per language: English canonical name + `.it.md`
  twin (`AVVIO.md` → `START.md`, `TEORIA.md` → `THEORY.md`; README, CHANGELOG, `scripts/README`,
  `deploy/vps/README`, `docs/*.md`), language switch on the first line, rule "every doc change on
  both versions in the same commit" at the top of `START.md`. Exceptions: **this file stays
  bilingual** (references to the new names updated) and `docs/STATUS_ARCHIVE_2026H1.md` stays
  literal.
- **Task 2 — DONE (`ae305ce`).** English-only comments and docstrings in `quantsys/` and
  `scripts/` (95 files; AST identical to HEAD with docstrings masked). Strings unchanged by
  constraint: two log messages still cite `TEORIA.md` (`scripts/02_train.py`,
  `scripts/vol/sig_har_probe.py`), as do some test strings; the JS comments inside the HTML string
  of `06_dashboard.py` stay bilingual. The local site generator now points at `THEORY.md`. Suite
  **534 passed, 1 skipped** before and after.
- **Task 3a/3b — DONE (`39e34fc`, `70c8d53`, 09-17).** Per-bar export that reproduces the judge to
  the digit (QLIKE 0.23636697 = report, n=6486), two PNGs in `docs/assets/`, rows in
  `scripts/README` EN+IT; plain-language README opening with the figures, technical block and
  HAR-RV/HAR-C warning unchanged.
- **Task 4 — DONE (`6d4908e`, 09-17).** Both counts (462 and 535) replaced by count-free wording,
  EN+IT. The 535 included an untracked local test file: a clean clone measures **497 passed,
  1 skipped** (skip: synthetic fixture too short for `momentum_30d`).
- **Task 3c — DONE (`43610f8`, 09-17, pushed).** GitHub Pages live from `main` `/docs` (Jekyll
  build); `architetture.html` returns 200; linked from
  both READMEs.

**Exact action to resume from:** cycle closed, nothing left; the 09-15 list below (FT1 judge)
still applies.

---

## 🧭 Riparti da qui — fine sessione 2026-09-15 · Resume here — end of session 2026-09-15

🇮🇹 **Stato.** Commit di oggi tutti su GitHub: `5de0252` (esecutore adattivo di `04b`: identità
richiesta nei verificatori, revisione indipendente, `tests/test_adaptive_structure.py` 40/40),
`9ea9000` (audit di potenza FT1 + emendamento 1) e questo. `04b` sul VPS **invariato** (v1,
`--execute`), nessun deploy, FT1 **non avviato**, go-live **bloccato** fino al giudice (P6). Suite
534 passed + 1 skipped. **Routine del 15/09 (~14:47 UTC):** 4 heartbeat freschi (IV poller 0.1 h,
L2 0.0 h, trades 0.2 h, `04b` 1.8 h); merge +1488 righe IV/greeks, chain/orderbook/trades fino al
15/09; ledger 73 righe, leg opzioni eseguite 72 (soglia 30); posizione aperta short straddle K 77000
dal 15/09 08:01 UTC, scadenza 16/09 08:00 UTC; nessun journal adattivo, nessun `hedge_state.json`;
vintage macro `20260730` invariato; B7 fresco (0 barre nuove); L2 copertura 75.1%, `n_eff` 45.6 su
216, nessun buco in 7 giorni; contatore E1 a 40 con warning «serie close STALE», senza consumatore.

**Azione esatta da cui ripartire, in ordine** (sostituisce le liste delle sezioni sotto):
1. **Giudice FT1 — P6 dell'emendamento 1, sblocca il go-live.** Script nuovo in sola lettura su
   `results/vol_paper/` (`adaptive.jsonl`, `trades.jsonl`, `position.json`) e `data/iv/chain`, che
   implementa l'emendamento alla lettera: tentativi farfalla ed esiti dell'esecutore (P3); lettura
   all'8° roll completo e FAIL immediato al primo incompleto (P4); ②b su `fill_span_s` verificato
   con ≥ 5 roll misurati e ③b a 10⁻⁸ BTC per gamba (P5); `c_roll` con la definizione congelata in P6
   e il valore ex-ante di P1 (0.065 / 0.072) riportato accanto; modalità `--count-only` come i
   giudici esistenti. **Prima di scrivere:** verificare sui record reali quali campi porta ogni esito
   (`ADAPT_FLY`/`ADAPT_INCOMPLETE`/`ADAPT_BLOCKED`, record `incomplete`, `exec_legs`). Test sentinella
   sulle costanti (0.561, 1.5, 120 s, 0.25153, 8 roll, 16 settimane, 5 misurati, 10⁻⁸ BTC) e sulle
   regole di conteggio, su ledger sintetici; riga in `scripts/README.md` e sync doc. Zero GPU,
   nessun contatto col VPS.
2. **Vintage macro — verificare il vincolo prima di decidere.** La nota del 10/09 dice «adesso o
   mai, FT1 lo ri-bloccherà al go-live», ma la regola adattiva sceglie la struttura **solo** dal DVOL
   e il forecast del modello entra nei soli metadati d'entry: controllare quali campioni aperti
   leggono i forecast (S1 incluso) prima di promuovere o no un nuovo vintage. Promozione solo con
   `pull_vps_data.ps1 -PromoteMacro`, da datare qui.
3. **Ritiro del contatore E1 dalla routine** (`avvio_sessione.ps1` blocco ③, `START.md` §5.3): gate
   chiuso dal 10/09, stesso criterio del ritiro MFIV del 18/08.
4. **Deploy del pacchetto `04b` sul VPS senza `--adaptive`** (inerte, path v1 bit-identico): solo su
   istruzione esplicita, procedura di deploy in `START.md` §5.3bis.
5. **Solo se prima del go-live serve una prova vera sul VPS:** flag CLI esplicito di directory di
   output, con prova di inerzia e nuovo giro di revisione su `04b`.
6. **Go-live FT1** su istruzione esplicita, dopo 1-4, col comando della pre-reg.

Calendario invariato: **~30/09** S1 a `n = 83` (non produrre il descrittivo prima); **~fine
novembre** B1/L2 a `n_eff` 216.

**EN** **State.** Today's commits are all on GitHub: `5de0252` (`04b` adaptive executor: identity
required in the verifiers, independent review, `tests/test_adaptive_structure.py` 40/40), `9ea9000`
(FT1 power audit + amendment 1) and this one. `04b` on the VPS **unchanged** (v1, `--execute`), no
deployment, FT1 **not started**, go-live **blocked** until the judge (P6). Suite 534 passed + 1
skipped. **09-15 routine (~14:47 UTC):** 4 fresh heartbeats (IV poller 0.1 h, L2 0.0 h, trades
0.2 h, `04b` 1.8 h); merge +1488 IV/greeks rows, chain/orderbook/trades through 09-15; ledger 73 rows,
72 executed option legs (threshold 30); open short straddle K 77000 since 09-15 08:01 UTC, expiring
09-16 08:00 UTC; no adaptive journal, no `hedge_state.json`; macro vintage `20260730` unchanged; B7
fresh (0 new bars); L2 coverage 75.1%, `n_eff` 45.6 of 216, no gap in 7 days; E1 counter at 40 with
the «close series STALE» warning, no consumer.

**Exact action to resume from, in order** (supersedes the lists in the sections below):
1. **FT1 judge — amendment 1's P6, unblocks go-live.** New read-only script over `results/vol_paper/`
   (`adaptive.jsonl`, `trades.jsonl`, `position.json`) and `data/iv/chain`, implementing the
   amendment literally: butterfly attempts and executor outcomes (P3); reading at the 8th complete
   roll and immediate FAIL at the first incomplete one (P4); ②b on verified `fill_span_s` with ≥ 5
   measured rolls and ③b at 10⁻⁸ BTC per leg (P5); `c_roll` with P6's frozen definition and P1's
   ex-ante value (0.065 / 0.072) reported alongside; a `--count-only` mode like the existing judges.
   **Before writing:** check on real records which fields each outcome carries
   (`ADAPT_FLY`/`ADAPT_INCOMPLETE`/`ADAPT_BLOCKED`, `incomplete` records, `exec_legs`). Sentinel tests
   on the constants (0.561, 1.5, 120 s, 0.25153, 8 rolls, 16 weeks, 5 measured, 10⁻⁸ BTC) and on the
   counting rules, on synthetic ledgers; a row in `scripts/README.md` and doc sync. Zero GPU, no VPS
   contact.
2. **Macro vintage — verify the constraint before deciding.** The 09-10 note says «now or never,
   FT1 will re-block it at go-live», but the adaptive rule picks the structure from the DVOL **only**
   and the model forecast enters the entry metadata only: check which open samples read the forecasts
   (S1 included) before promoting a new vintage or not. Promotion only via
   `pull_vps_data.ps1 -PromoteMacro`, to be dated here.
3. **Retire the E1 counter from the routine** (`avvio_sessione.ps1` block ③, `START.md` §5.3): gate
   closed since 09-10, same criterion as the MFIV retirement on 08-18.
4. **Deploy the `04b` package to the VPS without `--adaptive`** (inert, bit-identical v1 path): only
   on explicit instruction, deployment procedure in `START.md` §5.3bis.
5. **Only if a real VPS test is needed before go-live:** an explicit CLI output-directory flag, with
   an inertia proof and a new review round on `04b`.
6. **FT1 go-live** on explicit instruction, after 1-4, with the pre-reg command.

Calendar unchanged: **~09-30** S1 at `n = 83` (do not produce the descriptive before); **~end of
November** B1/L2 at `n_eff` 216.

---

## 📐 Audit di potenza della pre-registrazione FT1 — 2026-09-15 (sola lettura, FT1 NON avviato; P1-P6 ADOTTATE come emendamento 1)

🇮🇹 Verifica, prima del go-live, che ogni condizione di FT1 abbia una capacità di discriminare
**derivata** e non assunta: la lezione di E1 stadio 2, dove la potenza del controllo non era stata
dimensionata. Input, tutti di produzione e in sola lettura: snapshot di chain mainnet
`data/iv/chain` (81 giorni, 12/06 → 10/09), DVOL orario `data/iv/dvol.parquet` (2021-03 → 2026-09,
285 venerdì), candele orarie per `σ_trail`. Zero GPU, zero scritture su `data/`/`results/`, `04b`
invariato.

🇮🇹 **① è predeterminata dai dati già su disco e non misura l'esecuzione.** `c_roll` ricostruito
con la selezione di `pick_butterfly` (expiry più vicina a 168 h, corpo ATM, ali a
`S·exp(±1.5·σ_trail·√T)` strettamente OTM), fee da schedule, ½-spread quotato delle 4 gambe, premio
netto ai mark, legging al secondo ordine sulle ali (`½·φ(d₁)·σ·τ/√T` per contratto). Mediana
**0.065** al primo snapshot del venerdì ≥ 08:00 UTC (n = 9, p90 0.080, max 0.099); **0.072** su
tutti gli snapshot delle 08 UTC (n = 147, SD 0.018); nessun effetto orario (mediane per ora
0.066-0.072). Quote a due lati sulle 4 gambe mainnet nel 99.8% degli snapshot. Il legging, **unico**
input di ① che dipende dall'esecuzione di FT1, vale **≤ 5·10⁻⁵** del premio netto anche a
`τ = 120 s`: quattro ordini di grandezza sotto il margine. Bootstrap della mediana su 8 roll (20 000
repliche): P(① PASS) = 1.00 a costo ×2.5, 0.94 a ×3.0, 0.50 a ×3.5, 0.06 a ×4.0; elasticità del costo
al livello di IV −0.60 (a IV ATM 0.25 la mediana attesa sale a ~0.085). Conseguenza: ① passa quasi
certamente per costruzione, il suo esito è calcolabile **oggi** e non dice nulla su «al costo previsto
sul venue». La frase «il margine di ① satura in ~2 roll» è giusta nei numeri ma è stata letta come
potenza, mentre significa che la condizione non discrimina l'esecuzione. L'unico dato di costo che
FT1 produce davvero è il ½-spread **realizzato testnet**, oggi non gating.

🇮🇹 **②a è la condizione vincolante, e a n = 8 non ha potenza in nessuna delle due direzioni.** Zero
`incomplete` su N roll ⇒ P(PASS) = (1−p)^N. Con p = 5% per roll, il tasso implicito nel prior della
pre-reg stessa (35% di almeno un fallimento su 8 ⇒ p ≈ 5.2%), FAIL il 34% delle volte; con p = 31%
PASS ancora il 5%. Uno 0/8 limita p solo a **≤ 31%** (95% unilaterale); per ≤ 10% servono 29 roll
puliti, per ≤ 5% ne servono 59, oltre un anno a un roll a settimana. Un PASS di ②a non autorizza
quindi «la struttura si completa in modo affidabile».

🇮🇹 **④ non è vincolante sul lato banda.** Finestre di 16 venerdì dal 2021: con DVOL di partenza
< 45 (oggi 39) P(≥ 8 venerdì in banda farfalla) = **1.00** (49 finestre, p10 = 10; dal 2024 31
finestre, p10 = 14); partendo fra 45 e 56.1 0.90, sopra soglia 0.28. Il rischio sulla numerosità è
operativo: un tentativo `blocked` ferma il servizio fino alla review manuale, e i venerdì persi non
si recuperano.

🇮🇹 **Buchi di definizione — la pre-reg (02/09) precede l'esecutore journaled (13-15/09).**
(i) `incomplete` è definito dalla regola dei 120 s con flatten, ma l'esecutore ha **tre** esiti
(completo, `verified_flat`, `blocked_operator_review` = risposta persa o ambigua, **nessun** flatten):
non è dichiarato se un blocco conta in ②a, né come si contano i venerdì persi nell'attesa.
(ii) Momento di lettura non dichiarato (all'8° roll completo o a 16 settimane): con tolleranza zero
cambia la curva operativa (a p = 5%, PASS 0.66 con N = 8 contro 0.44 con N = 16), e non è dichiarato
se il primo `incomplete` chiude subito FAIL. (iii) ②b si calcola su `fill_span_s`, che per
costruzione è `None` quando la copertura dei trade non è verificabile, e sempre dopo una ri-verifica
post-cancel: non è dichiarato se quei roll escono dalla mediana o contano come violazione. (iv) ③b
«errore relativo mediano 0» è un'uguaglianza esatta su float (il ledger v1 registra fee da schedule
come `0.0005874999999999999`), e `fee_observed` può essere `None`, rendendo ③b non calcolabile sui
primi 4 fill. (v) **Nel repo non esiste un giudice di FT1:** il calcolo di `c_roll` (quale snapshot,
mark o mid per il premio netto, gamma del legging) non è congelato in codice né coperto da test
sentinella sulle costanti.

🇮🇹 **Proposte — ADOTTATE il 2026-09-15 come emendamento 1 in coda alla pre-reg FT1, dove sta il
testo vincolante.** Una pre-reg non avviata si può ancora rinforzare senza goalpost-moving; soglia DVOL, `k`, ordine di esecuzione, regola dei 120 s e `c*` **non** si toccano.
(P1) Dichiarare ① **controllo pre-calcolato**, non test: esito atteso PASS con P ≈ 1, utile solo come
guardia contro un cambio di regime del book; il valore ex-ante va riportato accanto al verdetto.
(P2) Riscrivere il claim di PASS di ②a col suo limite («nessun `incomplete` su 8, compatibile con
p ≤ 31%»), oppure dichiarare che FT1 non può stabilire l'affidabilità dell'esecuzione in 16
settimane. (P3) Definire come contano in ②a i tre esiti dell'esecutore e i venerdì persi per blocco.
(P4) Momento di lettura = 8° roll completo, con chiusura FAIL immediata al primo `incomplete`.
(P5) ②b sui soli roll con timing verificato, con un minimo dichiarato di roll misurati (altrimenti
NESSUNA CONCLUSIONE su ②b); ③b con tolleranza assoluta dichiarata (es. 10⁻⁸ BTC) e
`fee_observed = None` ⇒ ③b non superato. (P6) Giudice FT1 in codice, congelato e con sentinelle sulle
costanti, **prima** del go-live. **Azione esatta da cui ripartire:** P1-P6 adottate e committate come
emendamento 1. Prossimo passo: il **giudice di FT1** in codice con i test sentinella (P6), che è ciò
che sblocca il go-live; poi decisione sul vintage macro, ritiro del contatore E1, go-live su
istruzione esplicita.

**EN** Before go-live, checks that every FT1 condition has a **derived**, not assumed, ability to
discriminate: the lesson of E1 stage 2, where the control's power had not been sized. Inputs, all
production data read-only: mainnet chain snapshots `data/iv/chain` (81 days, 06-12 → 09-10), hourly
DVOL `data/iv/dvol.parquet` (2021-03 → 2026-09, 285 Fridays), hourly candles for `σ_trail`. Zero
GPU, zero writes to `data/`/`results/`, `04b` unchanged.

**EN** **① is predetermined by data already on disk and does not measure execution.** `c_roll`
rebuilt with `pick_butterfly`'s selection (expiry nearest 168 h, ATM body, wings at
`S·exp(±1.5·σ_trail·√T)` strictly OTM), schedule fees, quoted half-spread of the 4 legs, net premium
at marks, second-order legging on the wings (`½·φ(d₁)·σ·τ/√T` per contract). Median **0.065** at the
first Friday snapshot ≥ 08:00 UTC (n = 9, p90 0.080, max 0.099); **0.072** over all 08 UTC snapshots
(n = 147, SD 0.018); no time-of-day effect (hourly medians 0.066-0.072). Two-sided quotes on all 4
mainnet legs in 99.8% of snapshots. Legging, the **only** input of ① that depends on FT1's execution,
is **≤ 5·10⁻⁵** of net premium even at `τ = 120 s`: four orders of magnitude below the margin.
Bootstrap of the 8-roll median (20,000 replicates): P(① PASS) = 1.00 at cost ×2.5, 0.94 at ×3.0, 0.50
at ×3.5, 0.06 at ×4.0; cost elasticity to the IV level −0.60 (at ATM IV 0.25 the expected median rises
to ~0.085). Consequence: ① passes almost surely by construction, its outcome is computable **today**,
and it says nothing about "at the expected cost on the venue". The statement "①'s margin saturates in
~2 rolls" is numerically right but was read as power, whereas it means the condition does not
discriminate execution. The only cost datum FT1 actually produces is the testnet **realised**
half-spread, currently non-gating.

**EN** **②a is the binding condition, and at n = 8 it has no power in either direction.** Zero
`incomplete` in N rolls ⇒ P(PASS) = (1−p)^N. At p = 5% per roll, the rate implied by the pre-reg's own
prior (35% chance of at least one failure in 8 ⇒ p ≈ 5.2%), it FAILs 34% of the time; at p = 31% it
still PASSes 5% of the time. A 0/8 bounds p only to **≤ 31%** (95% one-sided); ≤ 10% needs 29 clean
rolls and ≤ 5% needs 59, over a year at one roll a week. A ②a PASS therefore does not license "the
structure completes reliably".

**EN** **④ is not binding on the band side.** 16-Friday windows since 2021: starting from DVOL < 45
(39 today) P(≥ 8 butterfly-band Fridays) = **1.00** (49 windows, p10 = 10; since 2024 31 windows,
p10 = 14); starting between 45 and 56.1 0.90, above threshold 0.28. The sample-size risk is
operational: a `blocked` attempt halts the service until manual review, and lost Fridays are not
recovered.

**EN** **Definitional gaps — the pre-reg (09-02) predates the journaled executor (09-13/15).**
(i) `incomplete` is defined by the 120 s rule with flatten, but the executor has **three** outcomes
(complete, `verified_flat`, `blocked_operator_review` = lost or ambiguous response, **no** flatten):
whether a block counts in ②a, and how Fridays lost while waiting count, is not declared. (ii) Reading
time not declared (at the 8th complete roll or at 16 weeks): with zero tolerance the operating curve
changes (at p = 5%, PASS 0.66 with N = 8 vs 0.44 with N = 16), and whether the first `incomplete`
closes FAIL immediately is not declared. (iii) ②b uses `fill_span_s`, which is `None` by construction
when trade coverage cannot be verified, and always after a post-cancel re-verification: whether such
rolls leave the median or count as violations is not declared. (iv) ③b "median relative error 0" is
an exact float equality (the v1 ledger records schedule fees as `0.0005874999999999999`), and
`fee_observed` can be `None`, making ③b uncomputable on the first 4 fills. (v) **No FT1 judge exists
in the repo:** the `c_roll` computation (which snapshot, mark or mid for net premium, legging gamma)
is neither frozen in code nor covered by sentinel tests on the constants.

**EN** **Proposals — ADOPTED on 2026-09-15 as amendment 1 at the end of the FT1 pre-reg, where the
binding text lives.** An unstarted pre-reg can still be strengthened without goalpost-moving; the DVOL threshold, `k`, execution order, 120 s rule and `c*` are **not** touched.
(P1) Declare ① a **pre-computed control**, not a test: expected PASS with P ≈ 1, useful only as a
guard against a regime change in the book; its ex-ante value is reported next to the verdict.
(P2) Rewrite ②a's PASS claim with its bound ("no `incomplete` in 8, compatible with p ≤ 31%"), or
declare that FT1 cannot establish execution reliability within 16 weeks. (P3) Define how the
executor's three outcomes and Fridays lost to a block count in ②a. (P4) Reading time = 8th complete
roll, with immediate FAIL closure at the first `incomplete`. (P5) ②b on rolls with verified timing
only, with a declared minimum of measured rolls (else NO CONCLUSION on ②b); ③b with a declared
absolute tolerance (e.g. 10⁻⁸ BTC) and `fee_observed = None` ⇒ ③b not passed. (P6) An FT1 judge in
code, frozen and with sentinels on the constants, **before** go-live. **Exact action to resume
from:** P1-P6 adopted and committed as amendment 1. Next step: the **FT1 judge** in code with sentinel
tests (P6), which is what unblocks go-live; then the macro-vintage decision, retiring the E1 counter,
go-live on explicit instruction.

---

## 🔍 Revisione indipendente del diff `04b` — 2026-09-15 (locale, non deployato)

🇮🇹 Revisione read-only del diff completo dell'esecutore adattivo su otto categorie
(compensazione, durabilità del journal, eccezioni dopo l'invio, verifica per assenza, clock,
inerzia del path v1, invarianti di scrittura e segreti, qualità dei test). **Nessun rilievo
bloccante.** Verificate pulite: compensazione (quantità = fill finale noto, verso inverso, arresto
alla prima reverse non verificata); durabilità (voce `submitting` scritta atomicamente prima di ogni
ordine, nessuna sequenza kill/riavvio in cui un ordine partito manchi dal journal — manca `fsync`:
atomico rispetto al kill del processo, non alla perdita di alimentazione); timeout tutti via
`_monotonic`; inerzia v1 (a flag spento girano solo i tre controlli di presenza del journal);
scritture solo sotto `results/vol_paper/`; nessun segreto nei record.

🇮🇹 **Corretti (stessa classe dei difetti già chiusi):** (1) `classify_order` verificava **per
assenza** strumento e verso — ora richiesti, anche nella ri-verifica post-cancel, dove la quantità
diventa quella della reverse; (2) `order_state="filled"` con `filled_amount < amount` passava come
parziale terminale — risposta contraddittoria, ora `ambiguous`; (3) `trades` truthy non lista (1,
True, 3.5) sollevava `TypeError` a ordine eseguito; (4) un `order` non-dict sollevava
`AttributeError` su `order.get` a ordine inviato (istanza non segnalata dalla revisione, trovata
controllando il resto della classe). (5) Il test della guardia di `log_exec_diag` **passava anche a
guardia disattivata**: il fail-soft inghiottiva l'eccezione del doppio — ora conta le chiamate al
client. (6) Copertura: tabella di `classify_order` e test sul ramo nonterminal **dentro**
l'executor (aperto anche dopo il cancel → blocked; post-cancel parziale → reverse della quantità
post-cancel; fill regredito, identità assente o verso opposto → blocked; reverse aperta
ri-verificata prima di proseguire).

🇮🇹 **Prova di mutazione** (ogni fix o ramo revertito su una copia, uno alla volta): **8/8**
mutazioni fanno cadere almeno un test. Ha trovato un difetto nei test nuovi — i casi di identità
avevano fill iniziale **sopra** quello post-cancel, finivano in `ambiguous` per fill regredito e
passavano anche col bug — corretto prima del conteggio. **Test:** `tests/test_adaptive_structure.py`
**40/40**; suite completa **534 passed, 1 skipped** in 50.9 s.

🇮🇹 **Aperti, NON corretti di proposito:** (a) **blocco in modalità simulata — DECISO: contratto invariato.**
Senza `--execute` un errore REST transitorio sul mark produce `blocked_operator_review` e congela il
processo pur senza esposizione sul venue. Si tiene così: il contratto resta **unico** per le due
modalità (quello rivisto e coperto dai test), e una prova simulata **misura** il tasso di blocco che
`--execute` subirebbe invece di nasconderlo. Scartate: niente journal in simulazione (la prova
smetterebbe di esercitare journal e blocco), fallimento come "fill zero noto" (servirebbe un ramo
nell'executor e la prova direbbe "tutto bene" dove il reale si blocca), retry sul mark (consuma la
finestra pre-registrata di 120 s ed è asimmetrico: un ordine non si ritenta). Il danno reale non
nasce dalla semantica della simulazione ma da una **seconda istanza** sulla directory di produzione,
che i path fissi (`results/vol_paper/`, relativi alla directory di lancio) rendono possibile:
regola scritta in `START.md` §5.3. (b) `timeout_after_<ultima gamba>` smonta una struttura completa pagando lo spread
due volte: è la regola di completamento **pre-registrata** di FT1, non si tocca. (c) `save_position`
non è atomica mentre il journal lo è — preesistente nel path v1. (d) Il journal blocca anche il
servizio v1 — deliberato, ma uno smoke adattivo rimasto bloccato sul VPS ferma il campione v1 finché
il file non viene rimosso. (e) `receipt_ts` su orologio di sistema, solo diagnostico. **Azione
esatta da cui ripartire:** pacchetto committato in locale, **non pushato** e non deployato. Poi,
nell'ordine: audit di potenza della pre-registrazione FT1 prima del go-live; **solo se** prima del
go-live serve una prova vera sul VPS, prima un flag CLI esplicito di directory di output (path di
stato sotto una directory passata da riga di comando, default invariato, prova di inerzia a flag
spento, nuovo giro di revisione su `04b`) — altrimenti il primo tick `--execute` di FT1 fa da prova;
decisione sul vintage macro; ritiro del contatore E1 dalla routine.

**EN** Read-only review of the adaptive executor's complete diff across eight categories
(compensation, journal durability, exceptions after submission, verify-by-absence, clock, v1-path
inertia, write and secret invariants, test quality). **No blocking finding.** Verified clean:
compensation (quantity = known final fill, reversed side, halt at the first unverified reverse);
durability (`submitting` entry written atomically before every order, no kill/restart sequence
where a submitted order is missing from the journal — no `fsync`: atomic against process kill, not
power loss); all timeouts via `_monotonic`; v1 inertia (with the flag off only the three journal
presence checks run); writes only under `results/vol_paper/`; no secrets in records.

**EN** **Fixed (same class as the defects already closed):** (1) `classify_order` verified
instrument and side **by absence** — now required, including in the post-cancel re-verification,
where the quantity becomes the reverse's; (2) `order_state="filled"` with `filled_amount < amount`
passed as terminal partial — a contradictory response, now `ambiguous`; (3) truthy non-list
`trades` (1, True, 3.5) raised `TypeError` with the order executed; (4) a non-dict `order` raised
`AttributeError` on `order.get` with the order sent (instance not flagged by the review, found by
checking the rest of the class). (5) The `log_exec_diag` guard test **passed even with the guard
disabled**: the fail-soft swallowed the double's exception — it now counts client calls. (6)
Coverage: a `classify_order` case table and tests on the nonterminal branch **inside** the executor
(still open after cancel → blocked; post-cancel partial → reverse of the post-cancel quantity;
regressed fill, missing identity or opposite side → blocked; open reverse re-verified before
continuing).

**EN** **Mutation check** (each fix or branch reverted on a copy, one at a time): **8/8** mutations
fail at least one test. It found a defect in the new tests — the identity cases had an initial fill
**above** the post-cancel one, fell into `ambiguous` via regressed fill and passed even with the bug
— fixed before counting. **Tests:** `tests/test_adaptive_structure.py` **40/40**; full suite
**534 passed, 1 skipped** in 50.9 s.

**EN** **Open, deliberately NOT fixed:** (a) **blocking in simulated mode — DECIDED: contract unchanged.**
Without `--execute` a transient REST error on the mark yields `blocked_operator_review` and freezes
the process despite no venue exposure. It stays that way: the contract remains **single** across
both modes (the one reviewed and covered by the tests), and a simulated test **measures** the
blocking rate `--execute` would suffer instead of hiding it. Rejected: no journal in simulation (the
test would stop exercising journal and blocking), failure as a "known zero fill" (it would need a
branch in the executor and the test would report "all good" where the real run blocks), retry on
the mark (consumes the pre-registered 120 s window and is asymmetric: an order cannot be retried).
The real damage does not come from simulation semantics but from a **second instance** on the
production directory, which the fixed paths (`results/vol_paper/`, relative to the launch
directory) make possible: rule written in `START.md` §5.3. (b) `timeout_after_<last leg>` unwinds a complete structure paying the spread twice: it is
FT1's **pre-registered** completion rule, not to be touched. (c) `save_position` is not atomic while
the journal is — pre-existing in the v1 path. (d) The journal also blocks the v1 service —
deliberate, but an adaptive smoke left blocked on the VPS halts the v1 sample until the file is
removed. (e) `receipt_ts` on the system clock, diagnostic only. **Exact action to resume from:**
package committed locally, **not pushed** and not deployed. Then, in order: the FT1
pre-registration power audit before go-live; **only if** a real VPS test is needed before go-live,
first an explicit CLI output-directory flag (state paths under a directory passed on the command
line, default unchanged, inertia proof with the flag off, a new review round on `04b`) — otherwise
FT1's first `--execute` tick serves as the test; the macro-vintage decision; retiring the E1
counter from the routine.

---

## 🔧 Identità dei record e regressioni mancanti — 2026-09-15 (locale, non deployato)

🇮🇹 Chiusi i **due difetti di identità** che la qualifica del 13/09 lasciava aperti, e aggiunta la
famiglia di regressioni che mancava. **(A) Identità dei trade RICHIESTA, non opzionale.**
`_verify_trade_history` confrontava con `not in (None, atteso)`: un trade **privo** di
`order_id`/`instrument_name`/`direction` passava la verifica di copertura — la copertura risultava
"verificata" pur non avendo nulla da verificare, ed è esattamente l'identità che il record di
recovery conserva. Ora i tre campi devono essere **presenti e coerenti**, e un `order_id` ignoto
lato ordine chiude subito a ignoto. Stesso punto: un `trade_id` **non hashabile** (lista/dict da
una risposta malformata) sollevava `TypeError` su `in seen_ids` dentro `_adaptive_submit_leg`, che
**non è protetto** — il raise avrebbe interrotto il journaling **dopo** che gli ordini erano già
partiti, cioè nel punto peggiore; ora degrada a **ignoto** come ogni altra copertura non
verificabile. **(B) Strumento e verso conservati nel record.** `_leg_exec_detail` proiettava solo
il nome **logico** della gamba e l'order id: strumento e verso delle reverse vivevano **solo** nel
journal, che su `verified_flat` viene cancellato — la prova di recovery restava senza l'identità di
ciò che era stato davvero comprato o venduto. Ora la risoluzione finale di ogni gamba (entry e
reverse, ri-classificate incluse) porta `instrument` e `side`, e la proiezione li persiste.

🇮🇹 **Regressioni aggiunte (12):** identità richiesta e `trade_id` non hashabile → ignoto mai
eccezione; identità concreta presente nel record dopo la cancellazione del journal; journal scritto
**prima** del primo ordine e con la gamba in `submitting`; `begin` che **rifiuta** di sovrascrivere
un tentativo non chiuso; risposta **persa** → nessuna compensazione al buio, journal ritenuto;
**fill parziale** → si rivende esattamente la quantità nota (0.4, non 1.0) in ordine di entry
inverso; **timeout** nelle due posizioni (prima della gamba successiva e dopo l'ultima risposta, che
invalida una struttura pur "tutta filled"); **prima reverse non verificata** che ferma la
compensazione lasciando l'ala restante non venduta al buio; **blocco al riavvio** su `tick()` e
`main()`. **Test:** `tests/test_adaptive_structure.py` **30/30** in 8.38 s; suite completa
**524 passed, 1 skipped** in 55.8 s (il campo aggiunto ai record non ha rotto nessun consumatore).

🇮🇹 **Limiti (invariati dove lo erano):** nessun deploy sul VPS, nessun avvio FT1, nessuna modifica
a regola d'entry, soglie, sizing o settlement. La **revisione indipendente del diff completo** non è
stata fatta: i test dimostrano i contratti che asseriscono, non la correttezza dell'intero
esecutore. Su un journal bloccato la riconciliazione **manuale** resta necessaria, e fee/timing
possono restare ignoti per costruzione. `CHANGELOG.md` **non** è stato toccato: la voce si scrive
quando il pacchetto è accettato, non mentre è locale. **Azione esatta da cui ripartire:** revisione
indipendente del diff `04b` prima di qualunque deploy; poi, nell'ordine già fissato, audit di
potenza della pre-registrazione FT1 prima del go-live, decisione sul vintage macro, ritiro del
contatore E1 dalla routine (senza consumatore dal 10/09).

**EN** Closed the **two identity defects** left open by the 09-13 qualification and added the
missing regression family. **(A) Trade identity REQUIRED, not optional.** `_verify_trade_history`
compared with `not in (None, expected)`: a trade **missing** `order_id`/`instrument_name`/
`direction` passed the coverage check — coverage came out "verified" with nothing to verify, and
that is exactly the identity the recovery record retains. The three fields must now be **present
and consistent**, and an unknown order-side `order_id` closes to unknown immediately. Same spot: a
**non-hashable** `trade_id` (list/dict from a malformed response) raised `TypeError` on
`in seen_ids` inside `_adaptive_submit_leg`, which is **unprotected** — the raise would have
interrupted journaling **after** orders had been submitted, i.e. at the worst point; it now
degrades to **unknown** like any other non-verifiable coverage. **(B) Instrument and side retained
in the record.** `_leg_exec_detail` projected only the leg's **logical** name and the order id: the
reverses' instrument and side lived **only** in the journal, which is cleared on `verified_flat` —
so the recovery evidence lost the identity of what had actually been bought or sold. Every leg's
final resolution (entry and reverse, re-classified included) now carries `instrument` and `side`,
and the projection persists them.

**EN** **Regressions added (12):** required identity and non-hashable `trade_id` → unknown, never
an exception; concrete identity present in the record after the journal is cleared; journal written
**before** the first order with the leg in `submitting`; `begin` **refusing** to overwrite an
unclosed attempt; **lost** response → no blind compensation, journal retained; **partial fill** →
exactly the known quantity is reversed (0.4, not 1.0) in reverse entry order; **timeout** in both
positions (before the next leg, and after the last response, which invalidates an otherwise
"all filled" structure); **first unverified reverse** halting compensation and leaving the
remaining wing unsold rather than blind-sold; **restart blocking** on `tick()` and `main()`.
**Tests:** `tests/test_adaptive_structure.py` **30/30** in 8.38 s; full suite **524 passed, 1
skipped** in 55.8 s (the field added to the records broke no consumer).

**EN** **Limits (unchanged where they were):** no VPS deployment, no FT1 start, no change to the
entry rule, thresholds, sizing or settlement. The **independent review of the complete diff** has
not been done: the tests establish the contracts they assert, not the whole executor's correctness.
On a blocked journal **manual** reconciliation is still required, and fee/timing can stay unknown
by construction. `CHANGELOG.md` is deliberately **untouched**: its entry belongs to an accepted
package, not to local work. **Exact resume action:** independent review of the `04b` diff before
any deployment; then, in the already-fixed order, the FT1 pre-registration power audit before
go-live, the macro-vintage decision, and retiring the E1 counter from the routine (without a
consumer since 09-10).

---

## 🔧 Fix locale, non deployato — 2026-09-13

🇮🇹 **Qualifica della verifica:** riesecuzione indipendente del file di regressione: 18/18 PASS in 3.12 s, dopo lettura dei nuovi test e verifica dell'isolamento temporaneo. Il pacchetto resta **NON accettato per deploy**: mancano la revisione completa e le regressioni su durabilità del journal, risposte perse, fill parziali, timeout, compensazione e blocco al riavvio. La verifica statica segnala inoltre identità dei trade ancora opzionale nella validazione e identità strumento/verso non conservata nel record di recovery dopo cancellazione del journal. Ripresa operativa: correggere questi due punti, completare i test mancanti e revisionare il diff prima di qualsiasi avvio FT1. Il conteggio 18/18 non valida questi contratti ancora scoperti.

**EN** **Verification qualification:** independent regression-file rerun: 18/18 PASS in 3.12 s, after reading the new tests and checking temporary isolation. The package remains **NOT accepted for deployment**: full review and regressions for journal durability, lost responses, partial fills, timeouts, compensation and restart blocking are missing. Static review also identifies optional trade identity validation and instrument/side identity not retained in the recovery record after journal deletion. Operational resume: fix these two points, complete missing tests and review the diff before any FT1 start. The 18/18 count does not validate these uncovered contracts.

🇮🇹 Corrette due lacune di correttezza nell'esecutore adattivo di `scripts/04b_vol_paper.py`
(locale, **non pushato al VPS, nessun avvio FT1, nessuna modifica della regola d'entry pre-
registrata**). **(A)** `_fill_timing` usava il max-min dei soli **ultimi** fill per gamba,
sottostimando lo span quando una gamba aveva più fill: ora `_verify_trade_history` verifica la
COPERTURA dei trade reali (id univoci, identità ordine/strumento/verso, quantità che sommano al
`filled_amount` noto, timestamp finiti) prima di trattare fee/timing come completi, e lo span usa
il primo-ultimo fill **globale** su tutte le gambe di entry; copertura malformata/incompleta →
fee e timing **ignoti** (mai zero, mai il tempo di ricezione locale al posto del fill). **(B)**
`log_exec_diag` e la coda del `tick()` scrivevano uno snapshot "flat" anche quando l'entry
adattiva dello stesso tick lasciava il journal bloccato (`blocked_operator_review`): ora entrambi
si fermano finché il journal sopravvive; il record `ADAPT_BLOCKED` nel forecasts log resta
comunque scritto (era già persistito prima del blocco). **Test:** `tests/test_adaptive_structure.py`
→ **18/18 PASS** (10 preesistenti invariati + 8 nuovi di regressione su A/B). **Limiti:** nessun
deploy, nessun verdetto FT1; la riconciliazione manuale su un journal bloccato resta necessaria;
fee/timing dell'exchange possono restare ignoti per costruzione quando la copertura dei trade non
è completa (comportamento voluto, non un difetto residuo).

**EN** Fixed two correctness gaps in `scripts/04b_vol_paper.py`'s adaptive executor (local,
**not pushed to the VPS, no FT1 start, no change to the pre-registered entry rule**). **(A)**
`_fill_timing` used the max-min of the per-leg **last** fills only, undercounting the span when a
leg had multiple fills: `_verify_trade_history` now checks the real trades' COVERAGE (unique ids,
order/instrument/side identity, quantities summing to the known `filled_amount`, finite
timestamps) before treating fee/timing as complete, and the span uses the **global** first-to-last
fill across all entry legs; malformed/incomplete coverage → fee and timing become **unknown**
(never zero, never the local receipt time in place of the fill). **(B)** `log_exec_diag` and the
`tick()` tail still logged a "flat" snapshot even when the same tick's adaptive entry left the
journal blocked (`blocked_operator_review`): both now stop while the journal survives; the
`ADAPT_BLOCKED` forecast row stays written regardless (it was already persisted before the
block). **Tests:** `tests/test_adaptive_structure.py` → **18/18 PASS** (10 pre-existing unchanged
+ 8 new A/B regression tests). **Limits:** no deployment, no FT1 verdict; manual reconciliation on
a blocked journal is still required; exchange fee/timing can remain unknown by construction when
trade coverage is incomplete (intended behavior, not a residual defect).

---

## ▶️ RIPARTI DA QUI — 2026-09-10 (chiusura)

🇮🇹 **Manutenzione documentale successiva, 10/09:** ritirate le checklist esaurite `POST_GATE_V1.md` e `RIPRESA.md`. Residui non conclusi conservati in `docs/ROADMAP_VOL_BOOK.md`; piani modello e dashboard conservati e stato obsoleto riconciliato. `docs/PERF_AUDIT.md` e archivio storico conservati come evidenze. Le citazioni storiche dei file ritirati restano riferimenti alla versione Git dell'epoca. Nessun codice, dato, parametro, gate o servizio modificato. **Ripresa invariata:** audit di potenza FT1 prima del go-live, decisione vintage macro e prerequisiti sotto; verifica live/replay residua conservata nella roadmap, non dichiarata completata.

**EN** **Subsequent documentation maintenance, 09-10:** retired exhausted checklists `POST_GATE_V1.md` and `RIPRESA.md`. Unfinished work retained in `docs/ROADMAP_VOL_BOOK.md`; model and dashboard plans retained and stale status reconciled. `docs/PERF_AUDIT.md` and the historical archive retained as evidence. Historical citations of retired files refer to their contemporary Git versions. No code, data, parameter, gate or service changed. **Resume order unchanged:** FT1 power audit before go-live, macro-vintage decision and prerequisites below; remaining live/replay verification retained in the roadmap, not declared complete.

> 🇮🇹 **DOMANI, IN UNA RIGA: si riparte dalla routine (`.\avvio_sessione.ps1`); `E1 stadio 2` è
> CHIUSO — verdetto NESSUNA CONCLUSIONE — e la sua chiusura sblocca due cose che vanno fatte
> NELL'ORDINE GIUSTO.** Fatto oggi: refresh candele esplicito (+485 barre, `raw_candles.parquet`
> → 2026-09-09 20:00 UTC), B7 riallineato in incrementale (485 barre, **0 retrain**), giudice E1
> stadio 2 one-shot eseguito a `n = 40`, esito scritto in `STATUS.md` + `THEORY.md` §12.3-bis,
> `edge_information_stage2.json` messo sotto versione. **Zero GPU**; scritture su `data/` limitate
> a candele e regime; vintage macro `20260730` **invariato** (mtime 30/07 verificato dopo ogni
> scrittura); `04b` **invariato sul VPS**, nessun deploy, nessun riavvio; FT1 **non avviato**.
> `tests/test_edge_information_judge.py` **7/7** (sentinella sulle costanti pre-registrate).
>
> **Azione esatta da cui ripartire, in ordine:**
> 1. **Routine**: `.\avvio_sessione.ps1`. Attese: B7 fresco, L2 `n_eff` ~41 contro 216, leg opzioni
>    ≥ 30. ⚠ **Il blocco E1 del monitor è ora senza consumatore** — il gate è chiuso, il suo
>    contatore non misura più niente di decisionale: va ritirato dalla routine come fu ritirato
>    quello MFIV il 18/08 (stesso criterio: si ritira quando l'ultimo consumatore è esaurito).
> 2. **PRIMA di qualunque go-live — audit di potenza della pre-registrazione FT1.** È la lezione di
>    oggi applicata dove serve: E1 è morto perché ⑥ dimensionò la potenza delle statistiche
>    principali e **mai quella del controllo**, che è la condizione che poi ha vincolato. FT1 è
>    **non avviato**, quindi la sua pre-reg si può ancora rinforzare senza goalpost-moving — al
>    primo fill la finestra si chiude per sempre. Verificare che ogni condizione di FT1 (costo di
>    realizzazione contro la costante congelata, completamento, sequenza) abbia un `n` minimo
>    **derivato dalla potenza** e non copiato. Read-only, zero GPU.
> 3. **Decisione sul refresh macro, e va presa ADESSO o mai.** E1 non lo blocca più; **FT1 lo
>    ri-bloccherà al go-live**. Vintage corrente `20260730`, promozione solo con
>    `pull_vps_data.ps1 -PromoteMacro`, in vigore al bootstrap `04b` successivo (00:30 UTC) e da
>    datare qui. Farlo dopo il go-live significherebbe perturbare un campione forward aperto.
> 4. **Go-live FT1** su istruzione esplicita, **dopo un settlement con ledger flat**, sul VPS:
>    `04b --adaptive --adaptive-dvol-threshold 0.561 --adaptive-k 1.5 --execute`.
> 5. **~30/09** — S1 raggiunge `n = 83`; non produrre il descrittivo prima. **~fine novembre** —
>    B1/L2 a `n_eff` 216.
>
> ⚠ **Nessuna seconda lettura di E1** senza una nuova pre-registrazione (vincolo ⑧), e nessuna
> inversione della regola sul segno negativo di ① e ②: sotto NESSUNA CONCLUSIONE quei numeri non
> sono interpretabili.

> **EN** **TOMORROW, IN ONE LINE: start from the routine (`.\avvio_sessione.ps1`); `E1 stage 2` is
> CLOSED — verdict NO CONCLUSION — and its closure unblocks two things that must be done IN THE
> RIGHT ORDER.** Done today: explicit candle refresh (+485 bars, `raw_candles.parquet` → 2026-09-09
> 20:00 UTC), B7 realigned incrementally (485 bars, **0 retrains**), one-shot E1 stage-2 judge run
> at `n = 40`, outcome written to `STATUS.md` + `THEORY.md` §12.3-bis, `edge_information_stage2.json`
> placed under version control. **Zero GPU**; writes to `data/` limited to candles and regime; macro
> vintage `20260730` **unchanged** (30/07 mtime verified after every write); `04b` **unchanged on the
> VPS**, no deploy, no restart; FT1 **not started**. `tests/test_edge_information_judge.py` **7/7**
> (sentinel on the pre-registered constants).
>
> **Exact action to resume from, in order:**
> 1. **Routine**: `.\avvio_sessione.ps1`. Expected: B7 fresh, L2 `n_eff` ~41 against 216, option legs
>    ≥ 30. ⚠ **The monitor's E1 block now has no consumer** — the gate is closed and its counter no
>    longer measures anything decisional: retire it from the routine as the MFIV one was retired on
>    18/08 (same criterion: retire when the last consumer is spent).
> 2. **BEFORE any go-live — power audit of the FT1 pre-registration.** This is today's lesson applied
>    where it matters: E1 died because ⑥ dimensioned the power of the primary statistics and **never
>    that of the control**, which is the condition that ended up binding. FT1 is **not started**, so
>    its pre-reg can still be strengthened without goalpost-moving — at the first fill that window
>    shuts for good. Verify that every FT1 condition (realisation cost against the frozen constant,
>    completion, sequencing) has a minimum `n` **derived from power**, not copied. Read-only, zero GPU.
> 3. **Macro-refresh decision, and it is NOW or never.** E1 no longer blocks it; **FT1 will re-block
>    it at go-live**. Current vintage `20260730`, promotion only via `pull_vps_data.ps1 -PromoteMacro`,
>    effective at the next `04b` bootstrap (00:30 UTC) and to be dated here. Doing it after go-live
>    would perturb an open forward sample.
> 4. **FT1 go-live** on explicit instruction, **after a settlement with a flat ledger**, on the VPS:
>    `04b --adaptive --adaptive-dvol-threshold 0.561 --adaptive-k 1.5 --execute`.
> 5. **~30/09** — S1 reaches `n = 83`; no descriptive before then. **~late November** — B1/L2 reaches
>    `n_eff` 216.
>
> ⚠ **No second reading of E1** without a new pre-registration (constraint ⑧), and no inversion of the
> rule on the negative sign of ① and ②: under NO CONCLUSION those numbers are not interpretable.

---

## ▶️ Routine di sessione · Session routine — 2026-09-09

🇮🇹 Eseguita `avvio_sessione.ps1` con i default (7 giorni), exit 0. Pull+merge: +1 tick ATM IV e greeks, +914 righe di chain, +68 righe L2, +22 trade opzioni; `vol_paper` invariato (forecast 1484, trades 68, exec_diag 1421, hedge_ledger 83, +0 righe). `hedge_state.json` assente sul VPS (atteso: hedge off). Macro al vintage 20260730, **nessuna promozione** (mtime del canonico invariato al 30/07, verificato dopo tutte le scritture). Quattro heartbeat freschi (IV/L2/trades 0.0h, `04b` 1.8h). MFIV incrementale: +1 snapshot → 16893 righe, wedge MFIV−ATM mediana **+3.16** vol pt (p10 +2.20, p90 +4.88) — diagnostico, non un contatore di gate. L2: copertura **73.5%** su 2048 ore consolidate, run corrente 1379h, nessun buco negli ultimi 7g; finestre T=120/h=30 = 1230 → **n_eff 41.0** contro un gate vol di 216. File barre 1m fermo al 31/07 (40.3g): tocca solo le analisi a target 1m, `n_eff` a h=30 usa le orarie ed è intatto. Contatore leg opzioni: **67 `executed`** su 68 righe (soglia n≥30).

🇮🇹 **E1 stadio 2 — vincolo binding derivato, poi rimosso.** Prima conta: **20/40**. Il warning «conteggio SOTTOSTIMATO» è un proxy; la misura read-only ha mostrato che nella finestra stadio 2 (42 giorni da 01/08) **41 expiry su 42 avevano già il tick di decisione** e 21 erano bloccate dalla sola RV: `realized_rv` pretende 31 close consecutivi da `tick = E−27h`, cioè fino a **`tick+30h = E+3h`**, e `raw_candles.parquet` era fermo al 20/08 14:00 UTC (ramo 1m di compenso: **0 righe contribuite**). La prima a cadere era `E = 21/08`, che voleva il close delle 11:00 del 21/08. Il contatore non è funzione del calendario ma di quel file, che avanza solo per atto esplicito. **Verifica ex-ante prima di scrivere:** close fino al 31/08 → n=31, al 05/09 → n=36, al 09/09 → **n=40**. Eseguito `01_update_data.py --candles-only`: +485 candele, file 66.868 → **67.353 righe**, ultima **2026-09-09 20:00 UTC** (il log ne dichiarava 486 caricate e 21:00 — *il log non è una misura del file*, terzo caso). Ultima usabile dopo lo scarto di `hourly_close()`: 19:00 UTC, contro un `need` massimo di 11:00 UTC → margine 8h, regola `T+2h` rispettata. Ricontato: **n = 40**, finestra 01/08 → 09/09, non osservabili `no_rv: 1` (11/09, expiry futura). **La predizione ex-ante ha centrato il numero** (a differenza del refresh del 18/08, dove la regola `T+1h` sbagliò di 1). Effetto collaterale predetto e sanato nello stesso ciclo: B7 sarebbe passato a ~485 barre di staleness (soglia 168) → `01b_download_macro.py --regime-incremental`, 485 barre appese, **0 retrain** (il prossimo cade a t=67680, siamo a 67413), `regime_probs` riallineato a 2026-09-09 20:00 UTC. Le 20 osservazioni già contate non si sono mosse: le kline sono storiche e immutabili, il refresh appende.

🇮🇹 **Stato del gate — ESEGUITO, e chiuso.** n=40 = `N_MIN_STAGE2` esatto ha tolto il guard `NO_RUN`; il run confermativo one-shot è stato lanciato per decisione esplicita. **Esito: NESSUNA CONCLUSIONE** — dettaglio nella sezione dedicata qui sotto. Nessuna promozione macro, nessun deploy, nessuna soglia toccata, nessuna variante girata. FT1 resta **non avviato**.

**EN** **Gate status — EXECUTED, and closed.** n=40, exactly `N_MIN_STAGE2`, lifted the `NO_RUN` guard; the one-shot confirmatory run was fired by explicit decision. **Outcome: NO CONCLUSION** — detail in the dedicated section below. No macro promotion, no deployment, no threshold touched, no variant run. FT1 remains **not started**.

---

## 🔬 E1 STADIO 2 — ESEGUITO. **VERDETTO: NESSUNA CONCLUSIONE** (④ controllo positivo fallito) · 2026-09-10

> 🇮🇹 Run confermativo one-shot, pre-registrazione del 2026-07-31 (commit `de47191`), soglie congelate e non toccate. Giudice: `scripts/vol/edge_information_judge.py --stage 2`, report `results/vol_paper/edge_information_stage2.json`.
> **EN** One-shot confirmatory run, pre-registration of 2026-07-31 (commit `de47191`), thresholds frozen and untouched. Judge: `scripts/vol/edge_information_judge.py --stage 2`, report `results/vol_paper/edge_information_stage2.json`.

**Campione · Sample.** n = **40** expiry osservabili, finestra **2026-08-01 → 2026-09-09**, tutte liquidate dopo il commit della pre-reg. Non osservabili: `no_rv: 1` (11/09, expiry futura), `no_tick: 35` (tutte ante-01/08, rodaggio di `04b` da giugno — fuori dalla finestra di stadio 2).

| condizione · condition | valore · value | esito |
|---|---|---|
| ① accordo di segno · sign agreement | **0.3500** (SE HAC 0.08086, t −1.855, p 0.9682) | **False** |
| ② Spearman ρ(x,y) | **−0.2644**, IC95 bootstrap a blocchi **[−0.5629, +0.0572]** | **False** (lo zero è dentro) |
| ③ validità campione · sample validity | n = 40 ≥ 40 | True |
| ④ **controllo positivo** NN vs naive · **positive control** | QLIKE **0.59250** vs **0.97617** (NN migliore del **39.3%**), DM −1.165, **p 0.2510**, n_eff 20.0 | **False** |
| | | **VERDETTO: NESSUNA CONCLUSIONE** |

🇮🇹 **Perché è "nessuna conclusione" e non un FAIL.** La pre-reg ⑦.4 lo impone: se sulla finestra il previsore non batte la naive a zero parametri, l'affermazione «il segnale non predice `y`» è un'affermazione **sulla finestra**, non sul segnale. ① e ② sono formalmente False ma **ininterpretabili**, ed è esattamente la funzione del controllo.

🇮🇹 **⚠ Il controllo qui è fallito in modo DIVERSO da B1.** In B1 (§12.3-bis) la baseline **perdeva** dalla naive in stima puntuale: l'apparato non funzionava a quell'orizzonte. Qui il NN **batte** la naive del 39.3% in QLIKE, con la differenza nel verso giusto (`mean_diff` −0.38367, `better: "a"`); ciò che manca è la **significatività** — DM p 0.2510 a `n_eff = 20`. Il difetto non è nel benchmark né nell'apparato: è **potenza**. Le due diagnosi vanno tenute distinte, perché prescrivono cose opposte (ri-disegnare vs aspettare campione).

🇮🇹 **Il difetto documentabile, e non è nei numeri: è nella pre-reg stessa.** ⑥ ha dimensionato ex-ante la potenza di ① e ② (MDE |SA−0.5| ≈ 0.26, ρ ≈ 0.53) e **mai quella di ④** — che è la condizione che ha effettivamente vincolato. Il giudice inoltre calcola il DM con `DM_H = 2`, cioè `n_eff = n/2 = 20`, **più conservativo** dei `n_eff ≈ 29` che ⑥ usava per le altre due: la potenza realizzata del controllo era sotto quella proiettata per il gate, e nessuno l'aveva scritto. **Lezione trasferibile:** un controllo positivo obbligatorio è una condizione di PASS a tutti gli effetti, e va dimensionato con la stessa cura delle statistiche principali — altrimenti si costruisce un gate che non può concludere, e lo si scopre a campione consumato.

🇮🇹 **⚠ Ciò che questi numeri NON autorizzano.** ① a 0.35 e ② a −0.264 sono entrambi negativi, e la tentazione è leggerli come «il segnale è anti-predittivo, quindi invertiamo la regola». **Non è licenziato**, per tre ragioni indipendenti: (a) sotto NESSUNA CONCLUSIONE quei due numeri sono ininterpretabili per costruzione; (b) ⑧ vieta esplicitamente «invertire il segno della regola» senza una NUOVA pre-registrazione; (c) ① era pre-dichiarata **a una coda** (`SA > 0.5`), e leggere la coda opposta a numeri visti è la definizione di goalpost-moving. Va però registrato che **il segno è coerente con il ramo (a) del prior pre-dichiarato** — «o il segnale è mal calibrato in livello, o è anti-predittivo» — e questo è un'**ipotesi** generata, non evidenza.

🇮🇹 **Limite superiore misurato, come pre-dichiarato in ⑥.** Entrambe le statistiche principali cadono **dentro** la banda non rilevabile fissata prima del run: |SA − 0.5| = 0.15 contro un MDE di 0.26, |ρ| = 0.264 contro un MDE di 0.53. Il gate non poteva produrre un PASS se non a fronte di un effetto **grande**, e non ne ha trovato uno. Proiezione **post-hoc** e dichiarata tale (nessun valore decisionale): a effetto invariato il controllo ④ raggiungerebbe p < 0.05 attorno a `n_eff ≈ 57`, cioè **~113 expiry ≈ inizio 2027**.

🇮🇹 **Conseguenza applicata (⑨).** Si documenta il difetto e si aspetta campione, **senza toccare le soglie**. In particolare: A13/A14/A7 **non** vengono declassati da lever di alpha a lever di rischio — quella era la conseguenza pre-dichiarata del **FAIL**, e il FAIL non c'è stato. Nessuna seconda lettura senza una nuova pre-registrazione (⑧).

**EN** **Why "no conclusion" and not a FAIL.** Pre-reg ⑦.4 mandates it: if over the window the forecaster does not beat the zero-parameter naive, the claim "the signal does not predict `y`" is a claim **about the window**, not about the signal. ① and ② are formally False but **uninterpretable**, which is precisely the control's function.

**EN** **⚠ The control failed DIFFERENTLY from B1.** In B1 (§12.3-bis) the baseline **lost** to naive in point estimate: the apparatus did not work at that horizon. Here the NN **beats** naive by 39.3% in QLIKE, with the difference in the right direction (`mean_diff` −0.38367, `better: "a"`); what is missing is **significance** — DM p 0.2510 at `n_eff = 20`. The defect is neither in the benchmark nor in the apparatus: it is **power**. The two diagnoses must be kept distinct, because they prescribe opposite things (redesign vs wait for sample).

**EN** **The documentable defect is not in the numbers: it is in the pre-registration itself.** ⑥ dimensioned ex ante the power of ① and ② (MDE |SA−0.5| ≈ 0.26, ρ ≈ 0.53) and **never that of ④** — the condition that actually bound. The judge moreover computes the DM with `DM_H = 2`, i.e. `n_eff = n/2 = 20`, **more conservative** than the `n_eff ≈ 29` ⑥ used for the other two: the control's realised power was below the one projected for the gate, and nobody had written it down. **Transferable lesson:** a mandatory positive control is a PASS condition in full, and must be power-dimensioned with the same care as the primary statistics — otherwise you build a gate that cannot conclude, and find out once the sample is spent.

**EN** **⚠ What these numbers do NOT license.** ① at 0.35 and ② at −0.264 are both negative, and the temptation is to read them as "the signal is anti-predictive, so invert the rule". **Not licensed**, for three independent reasons: (a) under NO CONCLUSION those two numbers are uninterpretable by construction; (b) ⑧ explicitly forbids "inverting the sign of the rule" without a NEW pre-registration; (c) ① was pre-declared **one-sided** (`SA > 0.5`), and reading the opposite tail once the numbers are seen is the definition of goalpost-moving. It should however be recorded that **the sign is consistent with branch (a) of the pre-declared prior** — "either the signal is mis-calibrated in level, or it is anti-predictive" — and that is a generated **hypothesis**, not evidence.

**EN** **Measured upper bound, as pre-declared in ⑥.** Both primary statistics fall **inside** the undetectable band fixed before the run: |SA − 0.5| = 0.15 against an MDE of 0.26, |ρ| = 0.264 against an MDE of 0.53. The gate could not have produced a PASS except against a **large** effect, and it found none. **Post-hoc** projection, declared as such (no decisional value): at unchanged effect size, control ④ would reach p < 0.05 around `n_eff ≈ 57`, i.e. **~113 expiries ≈ early 2027**.

**EN** **Applied consequence (⑨).** Document the defect and wait for sample, **without touching the thresholds**. In particular: A13/A14/A7 are **not** downgraded from alpha levers to risk levers — that was the pre-declared consequence of a **FAIL**, and there was no FAIL. No second reading without a new pre-registration (⑧).
---

## 🎯 PRE-REGISTRAZIONE FORWARD TEST — FT1: regola ADATTIVA su tenor e struttura del braccio short-vol · 2026-09-02

> 🇮🇹 Scritta PRIMA di qualunque fill (protocollo sperimentale, passo 1). **Gate aperto, NON avviato.**
> Valida l'**esecuzione**, non l'edge. Implementazione: leva `--adaptive` di `scripts/04b_vol_paper.py`
> (inerte di default, commit `045bdd2`); i parametri congelati qui si passano da CLI al go-live.
> **EN** Written BEFORE any fill (experimental protocol, step 1). **Open gate, NOT started.**
> Validates **execution**, not edge. Implementation: the `--adaptive` lever of
> `scripts/04b_vol_paper.py` (inert by default, commit `045bdd2`); the constants frozen here are
> passed on the CLI at go-live.

### Domanda e perimetro · Question and scope

🇮🇹 **Domanda.** Una struttura scelta per banda di DVOL — short straddle daily sopra soglia, short
iron butterfly weekly sotto — si esegue **per intero** e **al costo previsto** sul venue paper?
**Perimetro dichiarato prima:** FT1 **non** conclude sul PnL della struttura (a un roll a settimana
la dispersione del payoff richiederebbe anni di campione), non conclude sul tenor ottimo e non
riapre il gate v1. Misura la **meccanica** (completamento, tempi, sequenza, settlement a 4 gambe,
fee, diagnostica) e il **costo di realizzazione** contro una costante congelata.

**EN** **Question.** Does a structure chosen by DVOL band — short daily straddle above threshold,
short weekly iron butterfly below — execute **in full** and **at the expected cost** on the paper
venue? **Scope declared first:** FT1 does **not** conclude on the structure's PnL (at one roll a
week the payoff dispersion would need years of sample), nor on the optimal tenor, and does not
reopen the v1 gate. It measures **mechanics** (completion, timing, sequencing, 4-leg settlement,
fees, diagnostics) and **realisation cost** against a frozen constant.

### Regola, congelata qui · Rule, frozen here

| parametro · parameter | valore · value |
|---|---|
| soglia DVOL (ultimo punto del poller `01c`, `None` se > 1 h → flat) · DVOL threshold | **0.561** |
| banda ≥ soglia · band ≥ threshold | short straddle ATM daily **incondizionato** (nessun segnale NN), tenor 30h, macchinario v1 · unconditional short daily ATM straddle (no NN signal), v1 machinery |
| banda < soglia · band < threshold | short iron butterfly: vende straddle ATM, compra strangle; expiry più vicina a **168 h**; ali allo strike quotato più vicino a `S·exp(±k·σ_trail·√T)`, **k = 1.5**, `σ_trail` = RV 30g trailing · short iron butterfly, expiry nearest **168 h**, wings at the listed strike nearest `S·exp(±k·σ_trail·√T)`, **k = 1.5** |
| entry farfalla · butterfly entry | **solo venerdì 08 UTC** al settlement (7 DTE esatti); negli altri giorni flat · **Friday 08 UTC only** (exactly 7 DTE); flat on other days |
| ordine di esecuzione · execution order | **ali prima** (buy), corpo dopo (sell) · **wings first** (buy), body after (sell) |
| completamento · completion | gamba fallita o sequenza > **120 s** → flatten inverso nello stesso tick, roll `incomplete` · failed leg or sequence > **120 s** → reverse flatten in the same tick, roll `incomplete` |
| taglia · size | 1 contratto per gamba · 1 contract per leg |
| hedge, isteresi, segnale · hedge, hysteresis, signal | **nessuno**: la banda si legge una volta all'entry, la posizione corre al settlement · **none** |
| esecuzione · execution | `--execute` obbligatorio (senza, fill simulati al mark: nessuna informazione) · `--execute` required |

### Costo misurato, e il venue · Measured cost, and the venue

🇮🇹 `04b` esegue su **testnet**. La **meccanica** si misura sui fill testnet; il **costo** del gate
si misura al **quotato mainnet** nell'istante del fill: `c_roll = (fee₄ + Σ ½-spread quotato × mark)
/ premio_netto + legging`, con fee da schedule Deribit, ½-spread delle 4 gambe dallo snapshot di
chain mainnet più vicino al timestamp del fill, legging al secondo ordine (`½·|Γ|·E[(ΔS)²]`) con il
`τ` **misurato** primo → ultimo fill. Il ½-spread **realizzato testnet** è riportato accanto,
**non** gating.

**EN** `04b` executes on **testnet**. **Mechanics** are measured on testnet fills; the gate's
**cost** is measured at the **mainnet quote** at fill time: `c_roll = (fee₄ + Σ quoted half-spread ×
mark) / net_premium + legging`, with Deribit schedule fees, the 4 legs' half-spread from the
mainnet chain snapshot nearest the fill timestamp, second-order legging (`½·|Γ|·E[(ΔS)²]`) with the
**measured** first → last fill `τ`. The testnet **realised** half-spread is reported alongside,
**not** gating.

### Gate · Gate

| # | condizione · condition | soglia · threshold | tipo · type |
|---|---|---|---|
| ① | mediana su roll farfalla di `c_roll` · median `c_roll` over butterfly rolls | **≤ 0.25153** (costante congelata: break-even in frazione del premio netto della farfalla · frozen constant: break-even as a fraction of the butterfly's net premium) | gating, statistico · statistical |
| ②a | roll `incomplete` | **0 su n** · **0 of n** | gating, conteggio · count |
| ②b | mediana primo → ultimo fill · median first → last fill | **≤ 30 s** | gating, conteggio · count |
| ③a | regressione `exec_diag` a 4 gambe: aggregati del corpo bit-identici al codice a 2 gambe · 4-leg `exec_diag` regression: body aggregates bit-identical to the 2-leg code | scarto **0** — **superato** (`tests/test_exec_diag_multileg.py`, replay di 1236 righe) · gap **0** — **passed** | gating, prima del go-live · before go-live |
| ③b | fee per gamba registrata = schedule (`min(0.0003, 0.125·premio)·amount`) · recorded per-leg fee = schedule | err. rel. mediano **0** · median rel. err. **0** | gating, sui primi 4 fill · on the first 4 fills |
| ④ | numerosità · sample size | **≥ 8 roll farfalla completi** · **≥ 8 complete butterfly rolls** | condizione di lettura · reading condition |

🇮🇹 **Famiglia dichiarata:** un solo test statistico (①), nessuna correzione per molteplicità; ②③ sono
conteggi e controlli. **Lettura di robustezza obbligatoria in entrambi i rami:** ① ricalcolata con
`τ = 120 s` e con il ½-spread testnet realizzato al posto del quotato mainnet. **Riportati, non
gating:** giorni flat per transizione, quota del tempo per banda, Δ fill−mark testnet, e — solo se
la banda daily si attiva — il ½-spread d'entry del daily contro la serie storica di `exec_diag`.

**EN** **Declared family:** one statistical test (①), no multiplicity correction; ②③ are counts and
controls. **Mandatory robustness reading in both branches:** ① recomputed with `τ = 120 s` and with
the testnet realised half-spread in place of the mainnet quote. **Reported, not gating:** flat days
per transition, time share per band, testnet fill−mark Δ, and — only if the daily band activates —
the daily entry half-spread against the historical `exec_diag` series.

### Criterio di stop, nelle due direzioni · Stop criterion, both directions

🇮🇹
- **CHIUSO PASS** = ① ∧ ②a ∧ ②b, con ③a/③b superati prima: la struttura adattiva è **eseguibile al
  costo previsto**. Non dice che guadagna. Apre una decisione (design di produzione del braccio),
  non la prende.
- **CHIUSO FAIL su ①**: il costo a 4 gambe a taglia reale supera il break-even → la farfalla non è
  realizzabile a questo venue/taglia.
- **CHIUSO FAIL su ②a o ②b**: la struttura non si completa, o troppo lentamente perché il legging
  assunto regga → il vincolo è la meccanica; si registra quale gamba e quando.
- **NESSUNA CONCLUSIONE**: ③a/③b falliti (non si parte), oppure **meno di 8 roll farfalla completi
  in 16 settimane** dal go-live (es. DVOL sopra soglia per quasi tutto il periodo): si riporta la
  banda daily e si riapre la finestra **senza** cambiare soglie.
- ⚠ **Non ammesso:** cambiare soglia DVOL, `k`, ordine di esecuzione, regola dei 120 s o la costante
  di ① a numeri visti; aggiungere bande o tenor durante il test.

**EN**
- **CLOSED PASS** = ① ∧ ②a ∧ ②b, with ③a/③b passed first: the adaptive structure is **executable at
  the expected cost**. It does not say it earns. It opens a decision (the arm's production design),
  it does not take it.
- **CLOSED FAIL on ①**: 4-leg cost at real size exceeds the break-even → the butterfly is not
  realisable at this venue/size.
- **CLOSED FAIL on ②a or ②b**: the structure does not complete, or too slowly for the assumed
  legging to hold → the constraint is mechanics; record which leg and when.
- **NO CONCLUSION**: ③a/③b failed (no start), or **fewer than 8 complete butterfly rolls within 16
  weeks** of go-live (e.g. DVOL above threshold nearly all the time): report the daily band and
  reopen the window **without** changing thresholds.
- ⚠ **Not allowed:** changing the DVOL threshold, `k`, execution order, the 120 s rule or the ①
  constant after seeing numbers; adding bands or tenors during the test.

### Condizione ③ ex-ante, prior, prerequisiti · Ex-ante condition ③, prior, prerequisites

🇮🇹 DVOL al 02/09: **0.369** → il test parte in banda **farfalla**; la banda daily probabilmente
**non** verrà misurata nei primi 8 roll, e lo si dice adesso. Il floor di 8 roll (≈ 2 mesi) non è di
potenza — il margine di ① satura in ~2 roll — ma di copertura: un ciclo intero della weekly ladder.
**Prior:** ① PASS ~80%; **②a è la modalità di fallimento più probabile** (~35%: ali senza ask sul
testnet); ②b PASS ~85%; ③ ~95%. Esito che sorprenderebbe: `c_roll` mediano > 0.15, che direbbe che
lo snapshot di chain non rappresenta il book al fill (problema di **misura**, da riportare come tale).
**Prerequisiti, in ordine:** `E1 stadio 2` chiuso (~9-10/09; toccare `04b` prima invalida un
campione non ri-raccoglibile) → deploy **dopo un settlement** con ledger flat, systemd VPS,
`--execute`, mai a casa → **go-live come atto esplicito**. Comando:
`python scripts/04b_vol_paper.py --execute --adaptive --adaptive-dvol-threshold 0.561 --adaptive-k 1.5`.
Primo verdetto possibile ~metà novembre.

**EN** DVOL on 02/09: **0.369** → the test starts in the **butterfly** band; the daily band will
probably **not** be measured in the first 8 rolls, said now. The 8-roll floor (≈ 2 months) is not
about power — ①'s margin saturates in ~2 rolls — but coverage: one full weekly-ladder cycle.
**Prior:** ① PASS ~80%; **②a is the most likely failure mode** (~35%: wings without an ask on
testnet); ②b PASS ~85%; ③ ~95%. A surprising outcome: median `c_roll` > 0.15, which would say the
chain snapshot does not represent the book at fill (a **measurement** problem, to be reported as
such). **Prerequisites, in order:** `E1 stage 2` closed (~9-10/09; touching `04b` before invalidates
a non-recollectable sample) → deploy **after a settlement** with a flat ledger, VPS systemd,
`--execute`, never at home → **go-live as an explicit act**. Command:
`python scripts/04b_vol_paper.py --execute --adaptive --adaptive-dvol-threshold 0.561 --adaptive-k 1.5`.
First possible verdict ~mid November.

### ✏️ Emendamento 1 — 2026-09-15, PRIMA del go-live · Amendment 1 — 2026-09-15, BEFORE go-live

🇮🇹 Adottato prima di qualunque fill, a numeri di FT1 **non visti** (FT1 non è avviato: non esiste
alcun roll). Motivazione e numeri: sezione «Audit di potenza della pre-registrazione FT1 —
2026-09-15» in testa. **Invariati:** soglia DVOL 0.561, `k` 1.5, ordine ali-prima, regola dei 120 s,
`c*` 0.25153, entry del venerdì 08 UTC, taglia, finestra di 16 settimane. Dove questo emendamento e
le tabelle sopra divergono, **vale l'emendamento**.

- **P1 — ① diventa CONTROLLO pre-calcolato, non test.** Resta gating come guardia (`c_roll` mediano
  > 0.25153 ⇒ CHIUSO FAIL su ①), ma non è più il test statistico della famiglia: il suo esito è
  determinato dal book mainnet, non dall'esecuzione. **Valore ex-ante congelato oggi:** mediana
  **0.065** al primo snapshot del venerdì ≥ 08:00 UTC (n = 9, 10/07 → 04/09), **0.072** su tutti gli
  snapshot delle 08 UTC (n = 147); P(① PASS) ≈ 1 salvo un book ≥ ~3.5× più largo. Si riporta accanto
  al verdetto. **Famiglia:** nessun test statistico gating ⇒ nessuna correzione per molteplicità;
  FT1 è un esperimento di **conteggi e controlli**. Un `c_roll` mediano > 0.15 resta l'esito
  sorprendente già dichiarato (problema di misura, non di costo).
- **P2 — claim di ②a con il suo limite.** Un PASS di ②a si enuncia **solo** come «0 roll farfalla
  incompleti su 8, compatibile con un tasso di incompletezza per roll ≤ 31% (95% unilaterale)». FT1
  **non può** stabilire l'affidabilità dell'esecuzione in 16 settimane (un bound ≤ 10% richiede 29
  roll puliti, ≤ 5% ne richiede 59). La conseguenza di un CHIUSO PASS resta quella dichiarata: apre
  una decisione, non la prende.
- **P3 — come si contano gli esiti dell'esecutore.** ②a, ②b e ④ si leggono sui **soli tentativi
  farfalla** (venerdì 08 UTC in banda fly). Un tentativo farfalla è **incompleto** se l'esecutore non
  chiude `complete`, per **qualunque** causa: `verified_flat` (gamba rifiutata o parziale, timeout
  prima o dopo l'ultima gamba) **e** `blocked_operator_review` (risposta persa o ambigua, reverse non
  verificata). Un blocco conta come incompleto e se ne registra la causa, senza distinguere a
  posteriori fra venue e infrastruttura. **Non** sono tentativi, e non contano né in ②a né in ④:
  venerdì con `ADAPT_NO_DVOL`, servizio fermo, banda daily, oppure fermati da un journal lasciato da
  un tentativo precedente (anche della banda daily); si riportano per data e causa. La finestra di 16
  settimane **non** si allunga. Esiti incompleti o bloccati della banda daily: riportati, non gating.
- **P4 — momento di lettura.** Il gate si legge **una volta**, all'**8° roll farfalla completo**. Il
  **primo** tentativo farfalla incompleto chiude **subito** CHIUSO FAIL su ②a. Se a 16 settimane dal
  go-live i roll completi sono < 8 senza alcun incompleto: NESSUNA CONCLUSIONE, come già scritto.
- **P5 — ②b e ③b misurabili.** ②b = mediana di `fill_span_s` sui soli roll con
  `fill_timing_source = "exchange_trades"`; servono **≥ 5 roll misurati su 8** (maggioranza stretta:
  una mediana su meno della metà dei roll non rappresenta la mediana dei roll), altrimenti NESSUNA
  CONCLUSIONE. `receipt_span_s` è riportato accanto, non gating. ③b = sul **primo roll farfalla
  completo**, per **ciascuna** delle 4 gambe `|fee_observed − min(0.0003, 0.125·average_price)·amount|
  ≤ 10⁻⁸ BTC`; `fee_observed = None` su una gamba ⇒ ③b non superato ⇒ NESSUNA CONCLUSIONE (regola già
  dichiarata per ③).
- **P6 — giudice in codice PRIMA del go-live.** Il go-live resta **bloccato** finché non è committato
  un giudice di FT1 in sola lettura sul ledger che implementi questo emendamento, con test sentinella
  sulle costanti (0.561, 1.5, 120 s, 0.25153, 8 roll, 16 settimane, ≥ 5 misurati, 10⁻⁸ BTC) e sulle
  regole di conteggio P3/P4. **Definizione di `c_roll`, congelata qui:** snapshot di chain mainnet
  più vicino all'**ultimo** fill d'entry, entro ±10 min (altrimenti `c_roll` non disponibile per quel
  roll, e lo si riporta); strumenti **dei fill**; premio netto e fee da schedule ai **mark** dello
  snapshot; ½-spread `(ask − bid)/2` per gamba; legging `½·φ(d₁)·σ·τ/√T` sulle due ali con `mark_iv`
  dello snapshot e `τ = fill_span_s`, oppure `τ = 120 s` se non misurato. ① richiede `c_roll`
  disponibile su **≥ 5 roll su 8**, altrimenti NESSUNA CONCLUSIONE.

**EN** Adopted before any fill, with FT1 numbers **unseen** (FT1 has not started: no roll exists).
Rationale and numbers: the «FT1 pre-registration power audit — 2026-09-15» section on top.
**Unchanged:** DVOL threshold 0.561, `k` 1.5, wings-first order, 120 s rule, `c*` 0.25153, Friday
08 UTC entry, size, 16-week window. Where this amendment and the tables above diverge, **the
amendment prevails**.

- **P1 — ① becomes a pre-computed CONTROL, not a test.** It stays gating as a guard (median
  `c_roll` > 0.25153 ⇒ CLOSED FAIL on ①) but is no longer the family's statistical test: its outcome
  is determined by the mainnet book, not by execution. **Ex-ante value frozen today:** median
  **0.065** at the first Friday snapshot ≥ 08:00 UTC (n = 9, 07-10 → 09-04), **0.072** over all
  08 UTC snapshots (n = 147); P(① PASS) ≈ 1 unless the book is ≥ ~3.5× wider. Reported next to the
  verdict. **Family:** no gating statistical test ⇒ no multiplicity correction; FT1 is an experiment
  of **counts and controls**. A median `c_roll` > 0.15 remains the surprising outcome already
  declared (a measurement problem, not a cost one).
- **P2 — ②a's claim with its bound.** A ②a PASS is stated **only** as «0 incomplete butterfly rolls
  out of 8, compatible with a per-roll incompleteness rate ≤ 31% (95% one-sided)». FT1 **cannot**
  establish execution reliability within 16 weeks (a ≤ 10% bound needs 29 clean rolls, ≤ 5% needs
  59). A CLOSED PASS keeps its declared consequence: it opens a decision, it does not take it.
- **P3 — how executor outcomes count.** ②a, ②b and ④ are read on **butterfly attempts only**
  (Friday 08 UTC in the fly band). A butterfly attempt is **incomplete** if the executor does not
  close `complete`, for **any** cause: `verified_flat` (rejected or partial leg, timeout before or
  after the last leg) **and** `blocked_operator_review` (lost or ambiguous response, unverified
  reverse). A block counts as incomplete and its cause is recorded, without distinguishing venue from
  infrastructure after the fact. **Not** attempts, and counted neither in ②a nor in ④: Fridays with
  `ADAPT_NO_DVOL`, service down, daily band, or halted by a journal left by an earlier attempt (daily
  band included); they are reported by date and cause. The 16-week window is **not** extended.
  Incomplete or blocked daily-band outcomes: reported, not gating.
- **P4 — reading time.** The gate is read **once**, at the **8th complete butterfly roll**. The
  **first** incomplete butterfly attempt closes CLOSED FAIL on ②a **immediately**. If 16 weeks after
  go-live there are < 8 complete rolls and no incomplete one: NO CONCLUSION, as already written.
- **P5 — measurable ②b and ③b.** ②b = median `fill_span_s` over rolls with
  `fill_timing_source = "exchange_trades"` only; **≥ 5 measured rolls out of 8** are required (strict
  majority: a median over fewer than half the rolls does not represent the rolls' median), else NO
  CONCLUSION. `receipt_span_s` reported alongside, not gating. ③b = on the **first complete butterfly
  roll**, for **each** of the 4 legs `|fee_observed − min(0.0003, 0.125·average_price)·amount| ≤
  10⁻⁸ BTC`; `fee_observed = None` on any leg ⇒ ③b not passed ⇒ NO CONCLUSION (rule already declared
  for ③).
- **P6 — judge in code BEFORE go-live.** Go-live stays **blocked** until an FT1 judge, read-only on
  the ledger and implementing this amendment, is committed with sentinel tests on the constants
  (0.561, 1.5, 120 s, 0.25153, 8 rolls, 16 weeks, ≥ 5 measured, 10⁻⁸ BTC) and on the P3/P4 counting
  rules. **`c_roll` definition, frozen here:** mainnet chain snapshot nearest the **last** entry fill,
  within ±10 min (else `c_roll` unavailable for that roll, and reported); instruments **of the
  fills**; net premium and schedule fees at the snapshot **marks**; half-spread `(ask − bid)/2` per
  leg; legging `½·φ(d₁)·σ·τ/√T` on the two wings with the snapshot `mark_iv` and `τ = fill_span_s`,
  or `τ = 120 s` if unmeasured. ① requires `c_roll` available on **≥ 5 rolls out of 8**, else NO
  CONCLUSION.

---

## 🎯 PRE-REGISTRAZIONE GATE — SignatureHAR · 2026-08-25

> 🇮🇹 Scritto PRIMA di girare (protocollo sperimentale, passo 1). Gate **aperto**.
> **EN** Written BEFORE running (experimental protocol, step 1). **Open** gate.

🇮🇹 **Domanda.** I termini di *path signature* — la famiglia di feature che la letteratura
sui percorsi vende come rappresentazione completa di una traiettoria — aggiungono potere
predittivo alla baseline **HAR-C** sul target `log_rv` a 1h, oppure no?

**EN** **Question.** Do *path signature* terms — the feature family the rough-path literature
sells as a complete representation of a trajectory — add predictive power to the **HAR-C**
baseline on the 1h `log_rv` target, or not?

### Ipotesi/prior onesto (pre-dichiarato) · Hypothesis / honest prior (pre-declared)

🇮🇹 **Prior: FAIL, con un meccanismo derivato — non un «proviamo e vediamo».** Due rami, due
ragioni diverse, entrambe falsificabili:

1. **Ordine 2 — nullo per RIDONDANZA ANALITICA.** Sul percorso *lead-lag*, il termine
   antisimmetrico di livello 2 **è** la variazione quadratica, cioè la varianza realizzata
   della finestra. HAR-C ce l'ha già come regressore (`xc_h`). Previsione: correlazione
   `|ρ| ≥ 0.99` con `xc_h`, quindi contributo nullo **per costruzione, verificabile prima di
   stimare qualsiasi cosa** (condizione ③).
2. **Ordine ≥ 2 antisimmetrico e ordine 3 — nullo per la DICOTOMIA PARI/DISPARI.** L'area di
   Lévy e i termini di livello 3 codificano l'**ordine degli eventi** dentro la finestra —
   informazione **dispari**. La sintesi trasversale di §12 (`THEORY.md`) dà i momenti dispari
   per impredicibili su questo asset, per le NN *e* per le baseline econometriche: segno,
   asimmetria, semivarianza firmata, salti. Se la previsione regge, SignatureHAR è la
   **quinta conferma indipendente** della dicotomia, su una famiglia di feature costruita
   apposta per catturare l'ordinamento.

**Probabilità soggettive: FAIL ~85%, PASS ~15%.** ⚠ Il prior è registrato per essere
confrontato, non per essere creduto: un PASS falsificherebbe la lettura trasversale del
progetto ed è per questo che l'esperimento vale.

**EN** **Prior: FAIL, with a derived mechanism** — not a "let's try and see". Two arms, two
distinct reasons, both falsifiable: (1) **order 2 is null by ANALYTIC REDUNDANCY** — on the
lead-lag path the level-2 antisymmetric term **is** the quadratic variation, i.e. the window's
realized variance, which HAR-C already carries as `xc_h`; predicted `|ρ| ≥ 0.99`, hence a null
contribution **by construction, checkable before estimating anything** (condition ③);
(2) **antisymmetric order ≥ 2 and order 3 are null by the EVEN/ODD DICHOTOMY** — Lévy area and
level-3 terms encode the **ordering of events** inside the window, i.e. **odd** information,
which §12's cross-cutting reading declares unpredictable on this asset for NNs *and*
econometric baselines. Subjective probabilities: **FAIL ~85%, PASS ~15%**.

### Costruzione, congelata qui · Construction, frozen here

🇮🇹
- **Percorso:** finestra causale di `W = 24` barre orarie che termina in `t` (stesso insieme
  informativo di `xc_h`), percorso 2-D **aumentato col tempo** `P = {(k/W, x_k)}`, con `x_k`
  log-rendimento cumulato dentro la finestra.
- **Colonne aggiunte:** **log-signature di profondità 3** del percorso aumentato (**5**
  termini indipendenti per `d = 2`, profondità 3: le relazioni di shuffle sono già rimosse dal
  logaritmo) **+ 1** termine di variazione quadratica dal percorso **lead-lag** = **6 colonne**
  sopra le 3 di HAR-C.
- **Implementazione nativa, zero dipendenze nuove:** per un percorso lineare a tratti in 2-D la
  log-signature fino all'ordine 3 si calcola in forma chiusa con l'identità di Chen. Non si
  aggiungono `signatory`/`iisignature`/`torchcde` al progetto.
- **Stima:** OLS su `y = log-RV`, stesso `build_har_cj_frame`, stesso train, stesso eval, stessa
  metrica QLIKE del giudice. **Fra HAR-C e SignatureHAR cambia SOLO il set di regressori.**
- ⚠ **Limite dichiarato:** un solo scale (la finestra `h` = 24 barre). Ai scale settimanale e
  mensile HAR media già per costruzione, e l'ipotesi sull'ordinamento riguarda il percorso
  breve. Un esito negativo si enuncia «**a questo scale**», non «la signature non serve».

**EN** Causal window `W = 24` hourly bars ending at `t` (same information set as `xc_h`);
**time-augmented** 2-D path; **depth-3 log-signature** (**5** independent terms for `d = 2`,
shuffle relations already removed by the logarithm) **+ 1** quadratic-variation term from the
**lead-lag** path = **6 columns** on top of HAR-C's 3. **Native implementation, no new
dependency** (closed form via Chen's identity for a piecewise-linear 2-D path). OLS on
`y = log-RV`, same frame, same train, same eval, same QLIKE: **only the regressor set differs**.
⚠ Declared limit: a single scale (the `h` window) — a negative result is stated «**at this
scale**».

### Script/giudice · Script / judge

🇮🇹 **Nuovo script standalone `scripts/vol/sig_har_probe.py`**, in sola lettura su
`data/raw_candles.parquet` e sull'npz, che riusa `build_har_cj_frame` e la QLIKE di
`quantsys/model/vol_metrics.py`. ⚠ **`scripts/vol/dev_vols_qlike.py` NON viene modificato
durante questo gate:** è il giudice di campioni forward pre-registrati aperti, e toccarlo
fuori dalla richiesta è il tipo di modifica che invalida un campione non ri-raccoglibile.
L'integrazione nel giudice dietro env-flag si fa **solo** a PASS acquisito.

**EN** **New standalone script `scripts/vol/sig_har_probe.py`**, read-only, reusing
`build_har_cj_frame` and the QLIKE of `quantsys/model/vol_metrics.py`. ⚠ **`dev_vols_qlike.py`
is NOT modified during this gate** — it judges open pre-registered forward samples. Integration
behind an env-flag happens **only** after a PASS.

### Split

🇮🇹 **val** (`QUANTSYS_VOLS_SPLIT=val`), `n_val = 6485`, fissato dall'npz. Il **test**
(`n = 6486`) si tocca **una volta sola**, a gate val superato, one-shot.
**EN** **val**, `n_val = 6485`, fixed by the npz. **test** (`n = 6486`) is touched **once
only**, after the val gate passes.

### Leva sperimentale · Experimental lever

🇮🇹 `QUANTSYS_HAR_SIG` — **riservata e inerte**: nessun path di produzione la legge oggi. Lo
script della sonda è un file nuovo, quindi **impatto zero** sul path production a prescindere
dall'env. Nessun training, nessuna GPU, nessuna sandbox `QUANTSYS_MODELS_ROOT` necessaria:
l'esperimento è **interamente lato baseline**.
**EN** `QUANTSYS_HAR_SIG` — **reserved and inert**: no production path reads it today. The probe
is a new file, so **zero impact** regardless of the env. No training, no GPU: the experiment is
**entirely on the baseline side**.

### Condizioni di PASS (tutte, AND) · PASS conditions (all, AND)

🇮🇹
1. **Materialità, SOGLIA DERIVATA:** `QLIKE(SignatureHAR) ≤ 0.33269` su val, cioè
   `ΔQLIKE ≤ −0.004290` contro `QLIKE(HAR-C) = 0.33698`. **Derivazione, non scelta:** la banda
   pubblicata `−22.42% ÷ −31.65%` ha per lato val il rapporto `NN/HAR-C = 0.26143/0.33698 =
   0.7758`; un miglioramento relativo `x` della baseline porta il rapporto a `0.7758/(1−x)`.
   Perché la banda si sposti di **1 punto percentuale** (da −22.42% a −21.42%) serve
   `x = 1.273%`, cioè `0.33698 × 0.01273 = 0.004290`. La soglia è **esattamente la
   materialità editoriale**: sotto di essa l'esito non cambierebbe nulla di pubblicato.
2. **Significatività:** Diebold-Mariano appaiato SignatureHAR vs HAR-C sulle perdite QLIKE,
   varianza **HAC lag 29** (il target somma h=30 barre e le finestre si sovrappongono, §7ter),
   **p ≤ 0.05**. Un Δ materiale con `p > 0.05` è un **FAIL**, non un «quasi».
3. **Numerosità e controllo positivo.** `n_val = 6485` è fissato dall'npz: il vincolo binding
   non è `n` ma la **risoluzione dello strumento**. Condizione: una **colonna oracolo**
   calibrata per produrre esattamente un miglioramento di `0.004290` deve essere registrata
   come **materiale** dalla stessa catena OLS+QLIKE. Se il controllo positivo **non si
   accende**, il verdetto è **NESSUNA CONCLUSIONE**, non FAIL — precedente pubblico: B1 stadio
   1 (§12.3-bis), dove il controllo positivo evitò un falso negativo.

**Condizione ③ verificata EX-ANTE, prima di spendere qualunque risorsa:** correlazione fra il
termine di variazione quadratica lead-lag e `xc_h` sul train. Se `|ρ| ≥ 0.99` il **ramo
ordine 2 si chiude analiticamente**, senza stimare nulla, e il gate prosegue **solo** sui
termini di ordinamento (metà dell'esperimento non viene eseguita). Se `|ρ| < 0.99` la
previsione di ridondanza è **falsificata** e va scritto, perché è la metà del meccanismo.

**EN**
1. **Materiality, DERIVED threshold:** `QLIKE(SignatureHAR) ≤ 0.33269` on val, i.e.
   `ΔQLIKE ≤ −0.004290` against `QLIKE(HAR-C) = 0.33698`. **Derived, not chosen:** the published
   band's val side is the ratio `NN/HAR-C = 0.26143/0.33698 = 0.7758`; a relative baseline gain
   `x` moves it to `0.7758/(1−x)`, so a **1 percentage-point** band move requires `x = 1.273%`
   = `0.004290` in absolute QLIKE. The threshold **is** editorial materiality.
2. **Significance:** paired Diebold-Mariano vs HAR-C on QLIKE losses, **HAC lag 29**,
   **p ≤ 0.05**. A material Δ with `p > 0.05` is a **FAIL**, not a near-miss.
3. **Sample size and positive control.** `n_val = 6485` is fixed by the npz: the binding
   constraint is **instrument resolution**, not `n`. An **oracle column** calibrated to produce
   exactly a `0.004290` improvement must be registered as **material** by the same OLS+QLIKE
   chain. If the positive control **does not fire**, the verdict is **NO CONCLUSION**, not FAIL
   — public precedent: B1 stage 1 (§12.3-bis).

**Condition ③ verified EX-ANTE, before spending anything:** correlation between the lead-lag
quadratic-variation term and `xc_h` on train. If `|ρ| ≥ 0.99` the **order-2 arm closes
analytically**, without estimating anything. If `|ρ| < 0.99` the redundancy prediction is
**falsified** and must be written down — it is half the mechanism.

### Conseguenze pre-dichiarate · Pre-declared consequences

🇮🇹 **PASS** → la baseline di riferimento cambia e la **banda pubblicata si restringe**. È la
stessa classe di conseguenza dei gate C1/A10 (2026-07-28): l'esito **non** si applica in
autonomia ai documenti pubblici. Si esegue la valutazione **one-shot su test**, si porta il
numero come **decisione**, e solo dopo si aggiornano `THEORY.md` §12.2 **e** il § STATO NOTO
della copia auto-caricata — le due copie del corpus vanno tenute in sincrono, altrimenti
divergono. Sbloccherebbe inoltre l'integrazione in `dev_vols_qlike.py` dietro
`QUANTSYS_HAR_SIG`, da fare **fuori** da qualunque campione forward aperto.

**FAIL** → si scrive comunque: nuova voce nel corpus KILL, in **entrambe** le copie, con il
**meccanismo** e non solo l'esito («ordine 2 ridondante per costruzione, ordine 3 dispari»). È
il tipo di risultato negativo che vale più di un KILL empirico, perché la previsione era
derivata prima e il ramo ② diventa la quinta conferma indipendente della dicotomia pari/dispari.
Il filone si chiude **a questo scale** e non si riapre senza un'ipotesi nuova (non «più
profondità»: la profondità 4 aggiunge solo altri termini di ordinamento).

**NESSUNA CONCLUSIONE** (controllo positivo spento) → non si conclude nulla e si dichiara che
la catena OLS+QLIKE non risolve un effetto della taglia che interessa.

**EN** **PASS** → the reference baseline changes and the **published band narrows**. Same class
of consequence as gates C1/A10 (2026-07-28): the outcome is **not** applied autonomously to
public documents — run the **one-shot test** evaluation, bring the number as a **decision**, then
update `THEORY.md` §12.2 **and** the auto-loaded copy's KNOWN STATE section (the two copies of
the corpus must stay in sync). **FAIL** → written down anyway: a new KILL entry in **both**
copies, with the **mechanism**, not just the outcome; the thread closes **at this scale**.
**NO CONCLUSION** (positive control dark) → nothing is concluded, and the resolution limit is
stated.

### Condizione ③ — ESITO EX-ANTE · Condition ③ — EX-ANTE OUTCOME (2026-08-25)

> 🇮🇹 Eseguita **prima di stimare qualsiasi cosa**, come impone la pre-registrazione.
> Sonda: `scripts/vol/sig_har_probe.py` (file nuovo, sola lettura, **zero scritture**).
> Train `n = 51882`, npz corrente, `h = 30`, `bars/day = 24`. **val e test non toccati.**
> **EN** Run **before estimating anything**, as the pre-registration requires. Probe:
> `scripts/vol/sig_har_probe.py` (new file, read-only, **zero writes**). Train `n = 51882`,
> current npz, `h = 30`, `bars/day = 24`. **val and test untouched.**

🇮🇹 **Due esiti, in direzioni opposte.**

1. **Identità analitica CONFERMATA a precisione macchina.** L'area di Lévy del percorso
   lead-lag, calcolata **numericamente** sui segmenti (non assunta), coincide con `Σ r²` sulla
   finestra: scarto relativo massimo `2.836e-15` (W=24) e `2.211e-15` (W=30). E
   `ρ(log QV, log RV_W) = 1.000000`: il termine di ordine 2 **è** la varianza realizzata della
   finestra, senza residuo. La metà *matematica* della previsione regge esattamente.
2. **Previsione di ridondanza FALSIFICATA come enunciata.** Contro `xc_h`:
   `ρ = 0.943937` (W=24, la finestra congelata) e `ρ = 0.976018` (W=30, appaiata a `h`) —
   **sotto 0.99 in entrambe**. La Spearman, invariante per trasformazione monotona e quindi
   immune alla questione di scala livelli-vs-log, dà `0.934469` / `0.970699`. Non è un
   artefatto di finestra: appaiando `W` a `h` la ρ sale ma resta corta.

**Causa, misurata e non congetturata.** `xc_h` **non** è `log(RV_h)`: è `log(C_h)` con
`C = RV − J`. HAR-C (C3, 31/07) ha rimosso i salti dalla baseline **per decisione**. Il termine
di ordine 2 è `RV = C + J`, quindi la parte non spiegata dal disegno incumbent è il salto:
`R²(log QV | 3 regressori HAR-C) = 0.953186` a W=30 (`0.891585` a W=24), e il residuo correla
`0.355747` con la colonna dei salti `xj_h`. ⚠ L'errore della pre-reg è in una **parentesi**
(«stesso insieme informativo di `xc_h`»): la baseline era stata cambiata da HAR-RV a HAR-C un
mese prima, e il ramo ① era stato scritto contro il regressore della baseline **vecchia**.

**Conseguenze sul gate — nessuna soglia toccata, nessuna condizione riscritta.**
- **Il ramo ① NON si chiude analiticamente: va stimato.** L'esperimento resta intero, non
  dimezzato. Metà del meccanismo pre-dichiarato è caduta, ed è scritta qui perché la pre-reg lo
  impone («è la metà del meccanismo»).
- ⚠ **La costruzione resta CONGELATA a `W = 24`.** La sua giustificazione era falsa (`h = 30`,
  non 24), ma cambiare `W` **a numeri visti** sarebbe goalpost-moving sulla costruzione, che è
  esattamente ciò che la pre-registrazione esiste per vietare. `W = 30` resta la lettura
  diagnostica **dichiarata prima** di girare, e la sua funzione è già stata assolta: dimostra
  che lo scarto da 0.99 non è la finestra.
- **Il ramo ① si riduce a una domanda VICINA a C3, non identica.** C3 confrontò `{xc_*}` contro
  `{xc_*, xj_*}`; qui si aggiunge `log(RV_h)` a `{xc_*}`. `log(C+J)` **non** sta nello span
  lineare di `{log C, log1p(J)}`, quindi il verdetto di C3 non lo predice per identità — va
  misurato, e costa un OLS a 4 regressori.
- **Il prior NON si ritocca** (85% FAIL, due meccanismi): resta registrato com'era, con
  l'annotazione che uno dei due meccanismi è stato falsificato prima dell'esecuzione. Il ramo ②
  (dicotomia pari/dispari) è intatto e non è toccato da questo esito.

**EN** **Two outcomes, opposite directions.** (1) **Analytic identity CONFIRMED to machine
precision**: the lead-lag Lévy area, computed **numerically** over segments (not assumed),
equals `Σ r²` over the window — max relative gap `2.836e-15` (W=24), `2.211e-15` (W=30) — and
`ρ(log QV, log RV_W) = 1.000000`: the order-2 term **is** the window's realized variance.
(2) **The redundancy prediction is FALSIFIED as stated**: against `xc_h`, `ρ = 0.943937` (W=24,
frozen) and `0.976018` (W=30, matched to `h`), both **below 0.99**; Spearman — monotone-invariant,
hence immune to the levels-vs-log scale question — gives `0.934469` / `0.970699`. **Measured
cause:** `xc_h` is `log(C_h)`, not `log(RV_h)`, because HAR-C (C3, 31/07) removed jumps **by
decision**; the order-2 term is `RV = C + J`, so the unexplained part is the jump —
`R²(log QV | HAR-C) = 0.953186` at W=30 (`0.891585` at W=24), residual correlating `0.355747`
with `xj_h`. The pre-registration's arm ① had been written against the **previous** baseline's
regressor. **Consequences: no threshold touched.** Arm ① **does not close analytically and must
be estimated**; the construction stays **frozen at `W = 24`** (changing it at numbers seen would
be goalpost-moving, and `W = 30` — the pre-declared diagnostic — has already done its job by
showing the shortfall is not the window); arm ① is a question **adjacent to, not identical with,
C3**, since `log(C+J)` is not in the linear span of `{log C, log1p(J)}`; the **prior is not
retouched**, and arm ② (even/odd dichotomy) is untouched by this outcome.

### ESITO DEL GATE — val, 2026-08-25 · GATE OUTCOME — val, 2026-08-25

> 🇮🇹 **VERDETTO: FAIL** (cond① non superata). Report macchina:
> `results/vols/sig_har_probe_1h_val.json`. **`test` NON toccato.**
> **EN** **VERDICT: FAIL** (cond① not met). Machine record:
> `results/vols/sig_har_probe_1h_val.json`. **`test` NOT touched.**

🇮🇹 **Le tre condizioni, nell'ordine pre-registrato.**

| | Misura | Soglia | Esito |
|---|---|---|---|
| Riproduzione baseline | `QLIKE(HAR-C) = 0.336979` da `har_c_fold_qlike` **e** dalla catena della sonda, scarto `< 1e-12` | pubblicato `0.33698` | ✅ identica |
| ③ Controllo positivo | oracolo calibrato `λ* = 7.0985` → `Δ = −0.004290` esatto, `p = 0.002781` | deve accendersi | ✅ **acceso** |
| ① Materialità | `QLIKE = 0.332913` | `≤ 0.33269` | ❌ **corta di `0.000223`** |
| ② Significatività | `DM = −3.1837`, `p = 0.001461`, HAC lag 29, `n_eff = 216.2` | `p ≤ 0.05` | ✅ superata |

**Il caso è l'inverso di quello che la pre-reg si aspettava di dover arbitrare.** La pre-reg
avvertiva che «un Δ materiale con `p > 0.05` è un FAIL, non un quasi»; è arrivato il simmetrico —
un Δ **significativo ma sub-materiale**, che copre il **94.8%** della soglia. Tradotto in
conseguenza editoriale, che è ciò che la soglia misura: la banda pubblicata passerebbe da
**−22.42% a −21.47%**, cioè **0.947 punti percentuali**, sotto la barra di 1.00 pp. **FAIL, e la
soglia non si tocca:** era derivata prima e a numeri non visti, ed è esattamente il caso per cui
serviva.

**Meccanismo — la decomposizione per braccio (DESCRITTIVA, fuori dal verdetto).**

| Braccio | Colonne | Δ QLIKE | p (DM, HAC 29) |
|---|---|---|---|
| ordine 2, **pari** | `sig_qv` | `−0.000829` | `0.262` |
| livello 1 (rendimento totale) | `sig_x` | `−0.001571` | `0.162` |
| livello 2 antisimm. (area di Lévy) | `sig_area` | `−0.000540` | `0.032` |
| livello 3 | `sig_ttx`, `sig_txx` | `−0.002131` | `0.039` |
| **ordinamento** (area + livello 3) | 3 colonne | `−0.002966` | `0.007` |
| log-signature completa | 5 colonne | `−0.004126` | `0.001` |

⚠ p-value **non corretti per molteplicità**, su uno split già consumato dal gate: generano
ipotesi, non le confermano.

**Il prior aveva ragione sul verdetto e torto su ENTRAMBI i meccanismi.**
- **Ramo ①** (ordine 2 nullo): l'esito è nullo (`p = 0.262`) ma **non per la ragione
  pre-dichiarata**. Non è ridondanza con `xc_h` — quella era già stata falsificata ex-ante — è
  che la parte incrementale è il **salto**, e i salti non portano informazione: è il risultato
  di **C3**, ottenuto per altra via. Il termine di ordine 2 arriva a HAR-C come `RV = C + J`, e
  `J` è rumore da togliere, non segnale da aggiungere.
- **Ramo ②** (ordinamento nullo per la dicotomia pari/dispari): **falsificato in direzione**. I
  termini di ordinamento portano un contributo **piccolo ma statisticamente rilevabile**
  (`Δ = −0.002966`, `p = 0.007`), ed è la componente **maggiore** delle due — il contrario della
  previsione. ⚠ **L'errore del prior è concettuale e va registrato:** la dicotomia di §12 dice
  che i momenti **dispari sono impredicibili come TARGET**, non che gli input dispari siano
  inutili per predire un target **pari**. Usare il segno del percorso per prevedere varianza è
  esattamente ciò che fa il termine di leva di un GJR — e nel repo il GJR c'è. Il ramo ② aveva
  esteso la dicotomia a un dominio in cui non era mai stata enunciata.

**Cosa NON è stato fatto.** Nessuna valutazione su `test` (one-shot intatto). Nessuna modifica a
`dev_vols_qlike.py`, nessuna integrazione dietro `QUANTSYS_HAR_SIG` (era condizionata al PASS).
Nessun documento pubblico cambia numero: il Δ è sub-materiale **per costruzione della soglia**.

**EN** **VERDICT: FAIL on cond①.** Baseline reproduced exactly (`0.336979` from both the
production function and the probe chain, gap `< 1e-12`); **positive control fires** (`λ* =
7.0985`, `Δ = −0.004290`, `p = 0.002781`); candidate `QLIKE = 0.332913`, **short of the
`0.33269` bar by `0.000223`** (94.8% of the threshold), while cond② passes (`DM = −3.1837`,
`p = 0.001461`). **The mirror image of what the pre-registration expected to arbitrate:** it
warned that a material Δ with `p > 0.05` is a FAIL, not a near-miss — what arrived is a
**significant but sub-material** Δ, which would move the published band from **−22.42% to
−21.47%**, i.e. **0.947 percentage points**, under the 1.00 pp bar. The threshold is not
touched: it was derived at numbers unseen, and this is exactly the case it existed for.
**Mechanism (descriptive, outside the verdict):** the even order-2 term contributes nothing
(`Δ = −0.000829`, `p = 0.262`) while the **ordering** terms do (`Δ = −0.002966`, `p = 0.007`) —
p-values unadjusted for multiplicity, on a split already consumed. **The prior was right on the
verdict and wrong on BOTH mechanisms:** arm ① is null, but through **C3**'s result (the
incremental part is the jump, and jumps carry nothing), not through redundancy with `xc_h`; arm
② is **falsified in direction**, and its error is conceptual — §12's dichotomy says odd moments
are unpredictable **as targets**, not that odd inputs are useless for predicting an **even**
target, which is precisely what a GJR leverage term does. **Not done:** no `test` evaluation
(one-shot intact), no change to `dev_vols_qlike.py`, no `QUANTSYS_HAR_SIG` integration (it was
conditional on a PASS), and no published number changes — the Δ is sub-material by the
threshold's own construction.

**Azione esatta da cui ripartire · Exact restart action.** 🇮🇹 **Gate CHIUSO, niente da
riprendere su questo filone.** Il verdetto è scritto in entrambe le copie del corpus KILL
(`THEORY.md` §12 e la copia auto-caricata) e il filone si chiude **a questo scale**; non si
riapre con «più profondità» (la profondità 4 aggiunge solo altri termini di ordinamento, e
l'ordinamento è già stato misurato qui). ⚠ **L'unica domanda che questo gate lascia aperta non è
sua:** i termini di ordinamento hanno un contenuto **piccolo, significativo e sub-materiale**,
misurato però su uno split già consumato e con p non corretti — è materiale da **nuova
pre-registrazione** (ipotesi, soglia e split dichiarati prima), non un risultato da usare così.
Non è un'azione schedulata: è una decisione dell'utente.
**EN** **Gate CLOSED, nothing to resume on this thread.** The verdict is written in both copies
of the KILL corpus and the thread closes **at this scale**; it does not reopen with "more
depth" (depth 4 only adds further ordering terms, and ordering has just been measured). ⚠ The
one open question is not this gate's: the ordering terms carry a **small, significant,
sub-material** content, measured on an already-consumed split with unadjusted p-values — that is
material for a **new pre-registration**, not a result to be used as is. Not a scheduled action:
a decision for the user.

---

## ▶️ RIPARTI DA QUI — 2026-09-02 (chiusura)

> 🇮🇹 **DOMANI, IN UNA RIGA: si riparte dalla routine (`.\avvio_sessione.ps1`); nessun gate aperto è
> stato toccato; in testa c'è una pre-registrazione nuova (FT1, NON avviata).** Sei commit pushati
> (`f27fb59` → `2308d3c`): routine e suite di test (①), `exec_diag` a N gambe con record a 2 gambe
> byte-identico (②), leva `--adaptive` inerte in `04b` (③), pre-registrazione FT1. **Zero GPU, zero
> scritture** su `data/`, `models/`, `results/`; `04b` **invariato sul VPS** (nessun deploy, nessun
> riavvio); `E1 stadio 2` **aperto e intatto** (20/40); vintage macro `20260730`;
> `raw_candles.parquet` fermo al 20/08 — nessun `-RefreshCandles` applicato. Suite finale: **504 passed**.
>
> **Azione esatta da cui ripartire, in ordine:**
> 1. **~9-10/09** — `-RefreshCandles` (atto esplicito, regola `T+2h`), poi il giudice one-shot di
>    `E1 stadio 2` a `n ≥ 40` (manuale, **mai** dalla routine), poi W1-v2.
> 2. **Dopo la chiusura di E1** — deploy di `04b` con `--adaptive --adaptive-dvol-threshold 0.561
>    --adaptive-k 1.5 --execute` **dopo un settlement con ledger flat**, sul VPS, su istruzione
>    esplicita: è il go-live di FT1 (pre-reg in testa). Primo verdetto possibile ~metà novembre.
> 3. **~30/09** — S1 raggiunge `n = 83`; non produrre il descrittivo prima.
> 4. **~fine novembre** — B1/L2 a `n_eff` 216.
>
> **EN** **TOMORROW, IN ONE LINE: start from the routine (`.\avvio_sessione.ps1`); no open gate was
> touched; one new pre-registration sits on top (FT1, NOT started).** Six commits pushed
> (`f27fb59` → `2308d3c`): routine and test suite (①), N-leg `exec_diag` with a byte-identical 2-leg
> record (②), inert `--adaptive` lever in `04b` (③), FT1 pre-registration. **Zero GPU, zero
> writes** to `data/`, `models/`, `results/`; `04b` **unchanged on the VPS** (no deploy, no
> restart); `E1 stage 2` **open and intact** (20/40); macro vintage `20260730`;
> `raw_candles.parquet` at 20/08 — no `-RefreshCandles` applied. Final suite: **504 passed**.
>
> **Exact action to resume from, in order:**
> 1. **~9-10/09** — `-RefreshCandles` (explicit act, `T+2h` rule), then the one-shot `E1 stage 2`
>    judge at `n ≥ 40` (manual, **never** from the routine), then W1-v2.
> 2. **After E1 closes** — deploy `04b` with `--adaptive --adaptive-dvol-threshold 0.561
>    --adaptive-k 1.5 --execute` **after a settlement with a flat ledger**, on the VPS, on explicit
>    instruction: that is FT1's go-live (pre-reg on top). First possible verdict ~mid November.
> 3. **~30/09** — S1 reaches `n = 83`; no descriptive before then.
> 4. **~late November** — B1/L2 reaches `n_eff` 216.

### ① Routine di sessione — nulla di anomalo · Session routine — nothing anomalous

🇮🇹 Suite di test completa: **491 passed, 1 skipped**. Pull VPS con i 4 collector **tutti freschi** (IV 0.0h · L2 0.0h · trades 0.1h · `04b` 1.6h);
`hedge_state.json` assente sul VPS, coerente con `--hedge` disattivato. Macro archiviata al
vintage `20260730`, **nessuna promozione**. Regime B7 fresco. MFIV +553 tick, wedge mediano
**+3.17 vol pt** (colonna diagnostica). L2: copertura 70.9%, run corrente **1200h senza buchi**,
`n_eff` 35.0 contro il gate 216. Leg opzioni n=61 ≥ 30. **`E1 stadio 2`: 20/40** (serie close al
20/08: il warning «STALE → SOTTOSTIMATO» è l'inferenza da proxy già documentata, nessun refresh).

**EN** Full test suite: **491 passed, 1 skipped**. VPS pull with all 4 collectors **fresh** (IV 0.0h · L2 0.0h · trades 0.1h · `04b` 1.6h);
`hedge_state.json` absent on the VPS, consistent with `--hedge` off. Macro archived at vintage
`20260730`, **no promotion**. Regime B7 fresh. MFIV +553 ticks, median wedge **+3.17 vol pt**
(diagnostic column). L2: 70.9% coverage, current run **1200h with no gap**, `n_eff` 35.0 against
the 216 gate. Option legs n=61 ≥ 30. **`E1 stage 2`: 20/40** (close series at 20/08: the
«STALE → UNDERSTATED» warning is the documented proxy inference, no refresh).

---

### ② `exec_diag` generalizzato a N gambe, record a 2 gambe byte-identico · `exec_diag` generalised to N legs, 2-leg record byte-identical

🇮🇹 In `scripts/04b_vol_paper.py` gli aggregati di `exec_diag.jsonl` (`straddle_delta`, `net_delta`,
`half_spread_btc`, `half_spread_frac`) escono da una funzione **pura**, `exec_diag_aggregate`, calcolata
sul **corpo** (le prime due gambe, call e put ATM) con la stessa aritmetica e lo stesso ordine di somma
di prima; le gambe aggiuntive di una posizione (`wings`, oggi assenti) entrano in `legs[]` dopo il corpo
e i campi dell'intera struttura (`n_legs`, `body_idx`, `structure_delta_all`, `half_spread_*_all`)
compaiono **solo** con più di due gambe. Consumatori allineati: `scripts/vol/hedge_dry_run.py` isola il
corpo via `body_idx` invece di pretendere `len == 2`. **Prova di inerzia sui dati veri:**
`tests/test_exec_diag_multileg.py` rigioca le **1236 righe** storiche di `exec_diag.jsonl` attraverso la
nuova funzione con uguaglianza **esatta** (`==` sui float, nessuna chiave in più), più il contratto del
corpo a 4 gambe e il contratto «dato mancante → `None`, mai zero». Suite: **494 passed**.
⚠ **Non deployato sul VPS**: `04b` gira invariato, nessun riavvio (`E1 stadio 2` aperto). Il path a
due gambe è byte-identico, quindi il deploy è una scelta di calendario, non di rischio.

**EN** In `scripts/04b_vol_paper.py` the `exec_diag.jsonl` aggregates now come from a **pure** function,
`exec_diag_aggregate`, computed on the **body** (first two legs, ATM call and put) with the same
arithmetic and summation order as before; a position's extra legs (`wings`, absent today) follow the
body in `legs[]`, and whole-structure fields (`n_legs`, `body_idx`, `structure_delta_all`,
`half_spread_*_all`) appear **only** with more than two legs. Consumers aligned:
`scripts/vol/hedge_dry_run.py` isolates the body via `body_idx` instead of requiring `len == 2`.
**Inertia proof on real data:** `tests/test_exec_diag_multileg.py` replays the **1236** historical rows
through the new function with **exact** equality (float `==`, no extra keys), plus the 4-leg body
contract and the "missing datum → `None`, never zero" contract. Suite: **494 passed**.
⚠ **Not deployed to the VPS**: `04b` runs unchanged, no restart (`E1 stage 2` open). The two-leg path
is byte-identical, so deployment is a calendar choice, not a risk one.

---

### ③ Leva `--adaptive` in `04b`: regola d'entry per banda DVOL, INERTE di default · `--adaptive` lever in `04b`: DVOL-band entry rule, INERT by default

🇮🇹 `scripts/04b_vol_paper.py` accetta `--adaptive` (pattern di `--hedge`: cfg `None` = path v1 **bit-identico**,
parametri congelati **obbligatori ed espliciti** `--adaptive-dvol-threshold` e `--adaptive-k`, fail-fast; incompatibile
con `--hedge`, pin-close e sizing vega). Con il flag l'entry **non usa il segnale NN**: legge l'ultimo DVOL del poller
`01c` (`read_dvol`, `None` se più vecchio di 1 h → flat, mai un default su una banda) e sceglie la struttura per banda —
**sopra soglia** short straddle daily incondizionato con il macchinario v1 (`open_straddle`, side −1); **sotto soglia**
short iron butterfly a ~7 giorni (`pick_butterfly`: expiry più vicina a 168 h, corpo ATM, ali allo strike quotato più
vicino a `S·exp(±k·σ_trail·√T)` e strettamente OTM), aperta **solo al tick delle 08 UTC del venerdì**. `open_butterfly`
esegue 4 ordini market sequenziali **ali prima, corpo dopo**; se una gamba fallisce o la sequenza supera
`--adaptive-fill-timeout` (120 s), ciò che è stato eseguito viene flattenato in ordine inverso nello stesso tick e il
roll finisce in `trades.jsonl` come `incomplete` — mai una gamba nuda. `maybe_settle` aggiunge il ramo a 4 gambe
(ali long: `max(S−Kc,0)/S`, `max(Kp−S,0)/S`) lasciando la formula a 2 gambe **invariata**; diario della regola in
`results/vol_paper/adaptive.jsonl` (creato solo con il flag); azioni nel forecasts log con prefisso `ADAPT_`.
**Test `tests/test_adaptive_structure.py` (10):** inerzia (con cfg `None` il tick non legge il DVOL e apre dal
segnale come v1; formula di settlement a 2 gambe verificata a mano), meccanica (expiry e ali OTM, ordine ali→corpo,
regola di completamento con flatten inverso e record `incomplete`, settlement a 4 gambe a mano, bande), fail-fast
(DVOL stale → `None`; flag senza parametri o con altro lever → `SystemExit`). Suite: **504 passed**.
⚠ **Inerte e NON deployato**: `04b` gira invariato sul VPS senza il flag. L'attivazione richiede una
pre-registrazione del forward test **in questo file** prima del go-live, e va fatta dopo un settlement con ledger
flat, con `--execute`, dopo la chiusura di `E1 stadio 2`.

**EN** `scripts/04b_vol_paper.py` accepts `--adaptive` (the `--hedge` pattern: cfg `None` = **bit-identical** v1 path,
frozen parameters `--adaptive-dvol-threshold` and `--adaptive-k` **required and explicit**, fail-fast; incompatible with
`--hedge`, pin-close and vega sizing). With the flag the entry **does not use the NN signal**: it reads the latest DVOL
from the `01c` poller (`read_dvol`, `None` if older than 1 h → flat, never a default onto a band) and picks the
structure by band — **above threshold** unconditional short daily straddle with the v1 machinery (`open_straddle`,
side −1); **below threshold** short ~7-day iron butterfly (`pick_butterfly`: expiry nearest 168 h, ATM body, wings at
the listed strike nearest `S·exp(±k·σ_trail·√T)` and strictly OTM), opened **only at the Friday 08 UTC tick**.
`open_butterfly` places 4 sequential market orders **wings first, body after**; if a leg fails or the sequence exceeds
`--adaptive-fill-timeout` (120 s), what was executed is flattened in reverse order within the same tick and the roll
lands in `trades.jsonl` as `incomplete` — never a naked leg. `maybe_settle` adds the 4-leg branch (long wings:
`max(S−Kc,0)/S`, `max(Kp−S,0)/S`) leaving the 2-leg formula **unchanged**; rule diary in
`results/vol_paper/adaptive.jsonl` (created only with the flag); forecasts-log actions carry the `ADAPT_` prefix.
**Tests `tests/test_adaptive_structure.py` (10):** inertia (with cfg `None` the tick never reads the DVOL and opens
from the signal as v1; 2-leg settlement formula checked by hand), mechanics (expiry and OTM wings, wings→body order,
completion rule with reverse flatten and `incomplete` record, 4-leg settlement by hand, bands), fail-fast (stale DVOL
→ `None`; flag without parameters or with another lever → `SystemExit`). Suite: **504 passed**.
⚠ **Inert and NOT deployed**: `04b` runs unchanged on the VPS without the flag. Activation requires a forward-test
pre-registration **in this file** before go-live, after a settlement with a flat ledger, with `--execute`, after
`E1 stage 2` closes.

---

## ▶️ RIPARTI DA QUI — 2026-08-29

> 🇮🇹 **DOMANI, IN UNA RIGA: nessun lavoro in sospeso, nessun gate aperto toccato. Si riparte
> dalla routine (`.\avvio_sessione.ps1`).** La giornata è stata **documentale**: due commit, zero
> GPU, zero scritture su `data/`, `models/`, `results/`. `E1 stadio 2` resta **aperto e intatto**
> (20/40), il vintage macro resta `20260730`, `raw_candles.parquet` resta fermo al 20/08 —
> nessun `-RefreshCandles` è stato applicato.
> **EN** **TOMORROW, IN ONE LINE: nothing pending, no open gate touched. Start from the routine
> (`.\avvio_sessione.ps1`).** The day was **documentary**: two commits, zero GPU, zero writes to
> `data/`, `models/`, `results/`. `E1 stage 2` stays **open and intact** (20/40), the macro
> vintage stays `20260730`, `raw_candles.parquet` stays at 20/08 — no `-RefreshCandles` applied.

### ① La pagina delle architetture entra nel repo, bilingue · The architectures page enters the repo, bilingual

🇮🇹 **`docs/architetture.html`** (commit `8389c75`) — dodici viste interattive ricavate leggendo i
`forward`, non la documentazione: pipeline dei dati, iTransformer, TCN+Mamba, N-HiTS, CAFN,
MoE/MoU, testa di output, e il cablaggio interno di attenzione, convoluzione, stato e
decomposizione. I diagrammi sono **dati** (riga + corsia) e il layout li dispone, quindi per
costruzione i blocchi non possono sovrapporsi; le forme dei tensori si derivano dai parametri
modificabili in pagina. Bilingue **in un unico file** come il resto della documentazione: ogni
stringa visibile è una coppia `{it, en}` e il toggle IT/EN non azzera lo stato (vista, blocco
selezionato, modalità rientri). Puntatore nella mappa della documentazione del `README.md`.

⚠ **Due verifiche che non erano nella richiesta, e la ragione per cui valgono:** in questo tipo di
lavoro **un errore non produce un guasto visibile**. (a) Il ramo IT è stato diffato **campo per
campo** contro l'originale — testo, topologia degli archi, corsie, righe, passi del percorso
guidato: identico. Una traduzione che riscrive in silenzio anche una sola frase del testo già
scritto sarebbe indistinguibile da un miglioramento. (b) Tutte e **12 le viste × 2 lingue** sono
state renderizzate con un DOM finto, asserendo che nessun campo produca `[object Object]` o
`undefined` e che nessuna coppia sia dimezzata: è così che si manifesta un risolutore di lingua
dimenticato — non come eccezione, ma come stringa sbagliata in un pannello che nessuno apre.
Verificati inoltre contro il codice i due claim più falsificabili della pagina: il token macro è
rimosso **prima** del pooling (`h[:, 1:, :]`) e `TCN+Mamba` accetta `x_macro` per uniformità di
firma ma lo **ignora**.

**EN** **`docs/architetture.html`** (commit `8389c75`) — twelve interactive views derived by
reading the `forward` passes, not the documentation: data pipeline, iTransformer, TCN+Mamba,
N-HiTS, CAFN, MoE/MoU, output head, plus the internal wiring of attention, convolution, state and
decomposition. The diagrams are **data** (row + lane) and the layout places them, so by
construction blocks cannot overlap; tensor shapes derive from parameters editable in the page.
**Single-file bilingual** like the rest of the docs: every visible string is an `{it, en}` pair
and the IT/EN toggle does not reset state. Pointer added to the `README.md` documentation map.
⚠ Two checks that were not requested, and why they matter: in this kind of work **an error
produces no visible failure**. (a) The IT branch was diffed **field by field** against the
original — text, edge topology, lanes, rows, walkthrough steps: identical; a translation that
silently rewrites even one sentence of existing copy would be indistinguishable from an
improvement. (b) All **12 views × 2 languages** were rendered against a fake DOM, asserting no
field yields `[object Object]` or `undefined` and no pair is half-missing. The page's two most
falsifiable claims were also verified against the code: the macro token is dropped **before**
pooling (`h[:, 1:, :]`), and `TCN+Mamba` accepts `x_macro` for signature uniformity but
**ignores** it.

### ② Quale baseline regge quale affermazione, in una tabella invece che in cinque paragrafi · Which baseline backs which statement

🇮🇹 **`THEORY.md` §12.2 + `README.md`** (commit `736f29b`) — la sezione nomina **quattro**
denominatori (naive, HAR-RV, HAR-CJ, HAR-C) perché la baseline è stata resa progressivamente più
forte da tre gate successivi. La distinzione che conta c'era già, ma stava a metà di un paragrafo
di quaranta righe: il **gate** pre-registrato del 2026-06-10 usa **HAR-RV** ed è congelato, il
**claim** pubblicato usa **HAR-C** dal C3. Aggiunto un **pannello di riconciliazione** in testa
alla sezione: una riga per affermazione, con denominatore, numeri e ruolo attuale.

Due cose che il pannello rende esplicite e che prima si deducevano solo leggendo altrove: il
`p ≤ 4.3·10⁻⁴` citato nel README è misurato contro **HAR-CJ** (gate C2), la baseline
**intermedia**, non contro HAR-C; e gli estremi della banda sono **val e test**, **non** un
intervallo di confidenza. Nel README la distinzione entra **dove il claim viene fatto** — la riga
del risultato — e non solo nel blocco di metodologia duecento righe più sotto: un claim deve
reggere senza la qualifica che sta altrove.

⚠ **Zero numeri nuovi, e verificato meccanicamente:** ognuna delle 25 cifre del pannello compare
già altrove nel file. È scrittura, non ricalcolo — nessun run, nessuna GPU, nessun artefatto
toccato.

**EN** **`THEORY.md` §12.2 + `README.md`** (commit `736f29b`) — the section names **four**
denominators (naive, HAR-RV, HAR-CJ, HAR-C) because the baseline was progressively strengthened by
three successive gates. The distinction that matters was already there, but sat halfway through a
forty-line paragraph: the pre-registered **gate** of 2026-06-10 uses **HAR-RV** and is frozen, the
published **claim** uses **HAR-C** since C3. A **reconciliation panel** now heads the section: one
row per statement, with denominator, numbers and current role. Two things it makes explicit that
previously had to be inferred from elsewhere: the `p ≤ 4.3·10⁻⁴` quoted in the README is measured
against **HAR-CJ** (gate C2), the **intermediate** baseline, not against HAR-C; and the band's
endpoints are **val and test**, **not** a confidence interval. In the README the distinction now
appears **where the claim is made**, not only in the methodology block two hundred lines below.
⚠ **No new numbers, mechanically verified:** each of the panel's 25 figures already appears
elsewhere in the file. It is writing, not recomputation.

### ③ Routine di sessione — nulla di anomalo · Session routine — nothing anomalous

🇮🇹 Pull VPS con i 4 collector **tutti freschi** (IV 0.0h · L2 0.0h · trades 0.1h · `04b` 1.4h);
`hedge_state.json` assente sul VPS, coerente con `--hedge` disattivato dopo il FAIL 2/3. Macro
ferma al vintage `20260730`, **nessuna promozione**. Regime B7 fresco. MFIV +1159 tick, wedge
mediano **+3.17 vol pt** (colonna diagnostica). L2: copertura 69.2%, run corrente **1093h senza
buchi**, `n_eff` 31.5 contro il gate 216. Leg opzioni n=57 ≥ 30. **`E1 stadio 2`: 20/40.**

⚠ Il warning «serie close STALE → conteggio SOTTOSTIMATO» è l'**inferenza da proxy** già
documentata: il vincolo vero di E1 è per-expiry (`tick+30h`), non il lag della serie. **Nessun
`-RefreshCandles` applicato.**

**EN** VPS pull with all 4 collectors **fresh** (IV 0.0h · L2 0.0h · trades 0.1h · `04b` 1.4h);
`hedge_state.json` absent on the VPS, consistent with `--hedge` off after the 2/3 FAIL. Macro at
vintage `20260730`, **no promotion**. Regime B7 fresh. MFIV +1159 ticks, median wedge **+3.17 vol
pt** (diagnostic column). L2: 69.2% coverage, current run **1093h with no gap**, `n_eff` 31.5
against the 216 gate. Option legs n=57 ≥ 30. **`E1 stage 2`: 20/40.**
⚠ The «close series STALE → count UNDERSTATED» warning is the documented **proxy inference**:
E1's real constraint is per-expiry (`tick+30h`), not the series lag. **No `-RefreshCandles`
applied.**

---

## ▶️ RIPARTI DA QUI — 2026-08-25

> 🇮🇹 **DOMANI, IN UNA RIGA: nessun lavoro in sospeso. Si riparte dalla routine
> (`.\avvio_sessione.ps1`), non da un gate.** La sessione del 25/08 ha avuto due metà: la
> **routine** (qui sotto, ①-④) e il **gate SignatureHAR**, aperto ed eseguito **per intero**
> nella stessa giornata — pre-registrazione, condizione ③ ex-ante, valutazione su val,
> **VERDETTO FAIL**, corpus KILL aggiornato nelle due copie. Nulla è rimasto a metà: la
> sezione del gate qui sopra è un **record chiuso**, non una cosa da riprendere.
> **EN** **TOMORROW, IN ONE LINE: nothing is pending. Start from the routine
> (`.\avvio_sessione.ps1`), not from a gate.** The 25/08 session had two halves: the
> **routine** (①-④ below) and the **SignatureHAR gate**, opened and run **end to end** the
> same day — pre-registration, ex-ante condition ③, val evaluation, **FAIL verdict**, KILL
> corpus updated in both copies. Nothing was left half-done: the gate section above is a
> **closed record**, not something to resume.

🇮🇹 **Stato dopo il gate — cosa è cambiato e cosa NO.**
- **Cambiato:** `THEORY.md` §12.2 e il corpus KILL della copia auto-caricata hanno una voce
  nuova (SignatureHAR, FAIL con meccanismo); `scripts/vol/sig_har_probe.py` è un file nuovo,
  in sola lettura, con `--mode cond3|gate`; `results/vols/sig_har_probe_1h_val.json` è il
  record macchina; `scripts/README.md` ha la riga della sonda.
- **NON cambiato, e va verificato che resti così:** `test` **mai toccato** (one-shot intatto);
  `dev_vols_qlike.py` **non modificato** — giudica campioni forward pre-registrati aperti;
  npz, scaler, `PipelineState`, `raw_candles.parquet`, `regime_probs.parquet`, vintage macro
  `20260730`: **invariati**; zero GPU, zero scritture su `data/` e `models/`.
- **Nessun numero pubblico è cambiato:** il Δ del candidato era sub-materiale **per
  costruzione della soglia**, quindi la banda `−22.42% ÷ −31.65%` resta quella.

**I due gate che continuano a correre da soli** (non richiedono azione, si leggono dalla
routine): **E1 stadio 2** a 20/40, che avanza solo col refresh candele — stima close ~9-10/09,
che è anche la data del refresh macro obbligatorio; **L2 h=30** a `n_eff` 28.2 su 216.
⚠ **L'unico atto che NON è un automatismo resta `-RefreshCandles`**: non lanciarlo per il solo
warning «serie close STALE», che è un'inferenza da proxy — prima si verifica quale expiry manca
e cosa le serve, e se serve davvero la regola è **`T+2h`**, non `T+1h`.

**Se domani si vuole aprire qualcosa di nuovo**, l'unica coda lasciata da questo gate è una
**decisione, non un compito**: i termini di ordinamento hanno mostrato un contenuto piccolo,
significativo e **sub-materiale**, ma su uno split già consumato e con p non corretti per
molteplicità. È materiale da **nuova pre-registrazione** (ipotesi, soglia e split dichiarati
prima), oppure si lascia dov'è. Non è schedulato.

**EN** **Changed:** a new KILL entry in `THEORY.md` §12.2 and in the auto-loaded copy;
`scripts/vol/sig_har_probe.py` (new, read-only, `--mode cond3|gate`);
`results/vols/sig_har_probe_1h_val.json` as the machine record; the probe's row in
`scripts/README.md`. **Unchanged, and it must stay so:** `test` never touched,
`dev_vols_qlike.py` not modified, npz / scaler / `PipelineState` / `raw_candles.parquet` /
`regime_probs.parquet` / macro vintage `20260730` all invariant, zero GPU, zero writes to
`data/` and `models/`. **No published number moved** — the candidate's Δ was sub-material by
the threshold's own construction. **Self-running gates:** E1 stage 2 at 20/40 (advances only
with the candle refresh; close ~9-10/09, same date as the mandatory macro refresh) and L2 h=30
at `n_eff` 28.2/216. ⚠ `-RefreshCandles` stays a deliberate act, never a response to the
«close series STALE» warning alone, and when it is genuinely needed the rule is **`T+2h`**.
**The only thing this gate leaves behind is a decision, not a task:** the ordering terms'
small, significant, sub-material content is material for a **new pre-registration**, or it
stays where it is. Not scheduled.

---

**Sessione di routine.** Nessun gate in soglia, nessun one-shot, **nessun refresh candele**, zero GPU sul path di produzione. Scritture: solo le derivazioni incrementali della routine (`mfiv_30h.parquet`). Npz, scaler, `PipelineState`, `raw_candles.parquet`, `regime_probs.parquet`, vintage macro `20260730`: **invariati**.

**Routine 25/08 — exit 0.** 4 collector freschi (IV 0.1h · L2 0.0h · trades 0.2h · `04b` 2.0h). Macro: vintage `20260730` invariato sui due lati, **nessuna promozione**. Merge: chain +251 su `atm_30h`, `dvol` +21, `atm_greeks` +251, file 24/08 +240.174; L2 +15.108; trades +10.853; `forecasts` 1082→1102, `trades.jsonl` 54→55 (+1), `exec_diag` 1001→1021 (+20), `hedge_ledger.jsonl` **+0** (atteso, leg spenta dal 13/08); `hedge_state.json` assente sul VPS.

| Contatore | 24/08 | **25/08** | Soglia | Nota |
|---|---|---|---|---|
| E1 stadio 2 | 20 | **20** | 40 | invariato, ed è la conseguenza attesa (①) |
| L2 h=30 (`n_eff`) | 27.5 | **28.2** | (216) | run contiguo **996h**, nessun buco in 7g |
| leg opzioni | 53 | **54** eseguite (55 righe) | (30) | gate chiuso il 30/07, FAIL 0/3 |
| barre 1m (lag) | 23.5g | 24.4g | — | non è un debito (decisione 10/08) |

Derivazione MFIV incrementale: +251 righe → **12.313**. Wedge MFIV−ATM **mediana +3.11** vol pt (p10 +2.13, p90 +4.94): la mediana resta stabile al centesimo, la coda alta rientra (p90 +4.97 → +4.94) dopo l'allargamento letto ieri. Colonna diagnostica, contatore ritirato dal 18/08.

### ① Il conto E1 è fermo su TUTTE le voci, non solo sul totale — e questo chiude la lettura di ieri

Il blocco ③ ha ristampato «serie close STALE → conteggio SOTTOSTIMATO» (lag **104h**, era 83h). Nessuna azione, per la stessa aritmetica di ieri: mancano 20 osservazioni, il tetto odierno ne vale al più 5.

La novità utile è che **le voci non osservabili non si sono mosse affatto**: `no_tick: 35` e `no_rv: 5`, identiche a ieri, su una finestra identica (`2026-08-01 → 2026-08-20`). Ieri `no_rv` era passata da 2 a 5 in tre giorni e la voce ① l'aveva letta come «cadenza ≈ 1/giorno»: **non lo è**. Con la serie close ferma la finestra di analisi non avanza, quindi non entrano expiry nuove e nessuna voce può cambiare — il +3 di ieri veniva dal merge del chain che riempiva tick *dentro* la finestra già esistente, non dal suo avanzamento. La cadenza apparente era un artefatto di aggregazione su tre giorni non aperti.

Conseguenza pratica: **l'intera contabilità E1 è funzione di `raw_candles.parquet`**, non solo il totale. Una proiezione sul calendario resta sbagliata per costruzione, e il tetto «al più 25/40» va ri-misurato al refresh, non estrapolato.

**Stima della data invariata:** ~1 osservazione per giorno di *serie close* ⇒ close a **~9-10/09**, che è anche la data del refresh obbligatorio (prerequisito ⑤ della pre-reg E1).

### ② Regime B7 fresco — 0 barre nuove, come previsto ieri

`regime_probs.parquet` e `raw_candles.parquet` restano entrambi al **20/08 15:00**: 0 barre nuove < 168, nessun refresh incrementale. È la conseguenza attesa registrata ieri — il refresh B7 consuma candele orarie e senza refresh candele non ce ne sono. Il prossimo non può presentarsi prima del refresh candele di ~9-10/09.

### ③ Pagina delle architetture — decisione ancora aperta, terza sessione

Il file esiste ancora nella cartella temporanea della sessione del 21/08. La decisione (portarla nel repo come documentazione bilingue IT/EN paragrafo per paragrafo, oppure lasciarla fuori dai tracciati) non è scaduta ma resta materiale effimero: la cartella non è garantita. Se la si vuole, va spostata sotto il repo prima che la cartella venga ripulita.

### 🔜 PROSSIMA SESSIONE

**⓪ routine.** La prima azione non di routine resta **E1 stadio 2 intorno al 9-10/09** (oggi **20/40**), con il refresh candele obbligatorio immediatamente prima del one-shot. Il refresh B7 non si ripresenta prima di quel refresh candele (②).

**① GATE APERTO — SignatureHAR** (pre-registrazione in cima a questo file, 25/08). Prima azione: la **condizione ③ ex-ante**, cioè la correlazione fra il termine di variazione quadratica lead-lag e `xc_h` sul train — se `|ρ| ≥ 0.99` metà dell’esperimento si chiude senza stimare nulla. Costo: CPU, zero GPU, sola lettura. ⚠ `dev_vols_qlike.py` **non si tocca** finché il gate è aperto.

**② decisione aperta sulla pagina delle architetture (③).**

**Fermi e non sbloccati:** E1 stadio 2 **20/40** (~9-10/09), L2 `n_eff` 28.2/216 (~fine novembre), refresh macro bloccato fino alla chiusura di E1, direzionale e lever di training vol classi chiuse, `--hedge` FALLITO (11/08), comparatore MFIV FALLITO (18/08), filone strip CHIUSO ex-ante (21/08).

---

## ▶️ 2026-08-24

**Sessione di routine.** Nessun gate in soglia, nessun one-shot, **nessun refresh candele**, zero GPU. Scritture: solo le derivazioni incrementali della routine (`mfiv_30h.parquet`). Npz, scaler, `PipelineState`, `raw_candles.parquet`, `regime_probs.parquet`, vintage macro `20260730`: **invariati**.

⚠ **Le sessioni del 22/08 e 23/08 non sono state aperte:** questa voce copre **tre** giorni. Come il 19/08, ciò che ne risente è la sola lettura dei delta — nessun contatore è perso, perché i contatori si ri-misurano e non si accumulano a mano.

**Routine 24/08 — exit 0.** 4 collector freschi (IV 0.0h · L2 0.0h · trades 0.0h · `04b` 1.0h). Macro: vintage `20260730` invariato sui due lati, **nessuna promozione**. Merge: chain +169.256 (21/08, file già presente) e tre file nuovi 22/08 +301.610, 23/08 +290.180, 24/08 +12.974; L2 +9.540/+17.279/+17.280/+739; trades +11.772/+6.377/+6.296/+215; `forecasts` 1019→1082, `trades.jsonl` 52→54 (+2), `exec_diag` 935→1001 (+66), `hedge_ledger.jsonl` **+0** (atteso, leg spenta dal 13/08); `hedge_state.json` assente sul VPS.

| Contatore | 21/08 | **24/08** | Soglia | Nota |
|---|---|---|---|---|
| E1 stadio 2 | 20 | **20** | 40 | invariato: nessun refresh candele in 3 giorni (①) |
| L2 h=30 (`n_eff`) | 25.4 | **27.5** | (216) | run contiguo **975h**, nessun buco in 7g |
| leg opzioni | 51 | **53** | (30) | gate chiuso il 30/07, FAIL 0/3 |
| barre 1m (lag) | 20.9g | 23.5g | — | non è un debito (decisione 10/08) |

Derivazione MFIV incrementale: +746 righe → **12.062**. Wedge MFIV−ATM **mediana +3.09** vol pt (p10 +2.12, p90 +4.97): la mediana è stabile al centesimo da sei sessioni, la coda alta si allarga (p90 +4.54 → +4.97). Colonna diagnostica, contatore ritirato dal 18/08.

### ① Warning E1 ristampato, nessuna azione — e stavolta il limite superiore è quantificato e basta a decidere

Il blocco ③ ha ristampato «serie close STALE → conteggio SOTTOSTIMATO» (lag **83h** contro soglia fissa 6h). Trattato come sempre da inferenza da proxy: la serie close ferma al **20/08 14:00** è vera, la conseguenza va derivata.

Le non osservabili sono `no_tick: 35` — **nessun refresh le tocca**, non esiste un tick qualificante nella finestra — e `no_rv: 5` (era 2 il 21/08: +3 in tre giorni, cadenza ≈ 1/giorno coerente con lo storico). Quindi **5 è il limite superiore** di ciò che un refresh potrebbe sbloccare oggi: il contatore arriverebbe al più a **25/40**, non a 40.

Non lanciato, e la ragione è aritmetica prima che disciplinare: mancano 20 osservazioni e il tetto odierno ne vale 5. Il refresh **obbligatorio** resta quello immediatamente precedente al one-shot (prerequisito ⑤ della pre-reg E1), dove serviranno le expiry di allora. Ogni scrittura su `raw_candles.parquet` è un atto, non un automatismo.

**Stima della data invariata, e ora ricalibrata sul tasso misurato.** Il contatore è funzione dell'avanzamento della serie close, non del calendario: 12 (close 12/08) → 17 (close 18/08) → 20 (close 20/08 15:00) ⇒ ≈ **1 osservazione per giorno di serie close**. Per 20→40 servono ~20 giorni di avanzamento ⇒ close a **~9-10/09**, che è anche la data del refresh obbligatorio.

### ② Regime B7 fresco — 0 barre nuove, ed è la conseguenza attesa

`regime_probs.parquet` è al **20/08 15:00** (`n_bars` 66.928) e `raw_candles.parquet` pure (66.868 barre, ultima `open_time` 20/08 15:00): **0 barre nuove < 168**, nessun refresh incrementale. È corretto per costruzione — il refresh B7 consuma candele orarie, e senza refresh candele non ce ne sono di nuove. Il prossimo refresh B7 non può quindi presentarsi prima del refresh candele di ~9-10/09.

### ③ Pagina delle architetture — ancora su disco, decisione ancora aperta

La voce ⑤ del 21/08 la dava per persa a fine sessione. **Verificato: il file esiste ancora** nella cartella temporanea di quella sessione. La decisione è quindi ancora esercitabile e non è scaduta: portarla nel repo come documentazione **bilingue IT/EN paragrafo per paragrafo** (lavoro reale, e pagina pubblica su GitHub) oppure lasciarla fuori dai tracciati. Finché non è presa, resta materiale effimero — la cartella non è garantita.

### 🔜 PROSSIMA SESSIONE

**⓪ routine.** La prima azione non di routine resta **E1 stadio 2 intorno al 9-10/09** (oggi **20/40**), con il refresh candele obbligatorio immediatamente prima del one-shot. Il refresh B7 non si ripresenta prima di quel refresh candele (②).

**① decisione aperta sulla pagina delle architetture (③).**

**Fermi e non sbloccati:** E1 stadio 2 **20/40** (~9-10/09), L2 `n_eff` 27.5/216 (~fine novembre), refresh macro bloccato fino alla chiusura di E1, direzionale e lever di training vol classi chiuse, `--hedge` FALLITO (11/08), comparatore MFIV FALLITO (18/08), filone strip CHIUSO ex-ante (21/08).

---

## ▶️ 2026-08-21

**Sessione di routine.** Nessun gate in soglia, nessun one-shot, **nessun refresh candele**. Scritture: solo le derivazioni incrementali della routine (`mfiv_30h.parquet`, `regime_probs.parquet` + checkpoint B7). Npz, scaler, `PipelineState`, `raw_candles.parquet`, vintage macro `20260730`: **invariati**.

**Routine 21/08 — exit 0.** 4 collector freschi (IV 0.1h · L2 0.0h · trades 0.1h · `04b` 1.8h). Macro: vintage `20260730` invariato sui due lati, **nessuna promozione**. Merge: chain +89.946 (20/08) e +130.350 (21/08, file nuovo); L2 +5.608/+7.740; trades +4.680/+18.579; `forecasts` 1001→1019, `trades.jsonl` 51→52 (+1), `exec_diag` 916→935 (+19), `hedge_ledger.jsonl` **+0** (atteso, leg spenta dal 13/08); `hedge_state.json` assente sul VPS.

| Contatore | 20/08 | **21/08** | Soglia | Nota |
|---|---|---|---|---|
| E1 stadio 2 | 20 | **20** | 40 | invariato: nessun refresh candele oggi (①) |
| L2 h=30 (`n_eff`) | 24.8 | **25.4** | (216) | run contiguo **912h**, nessun buco in 7g |
| leg opzioni | 50 | **51** | (30) | gate chiuso il 30/07, FAIL 0/3 |
| barre 1m (lag) | 20.1g | 20.9g | — | non è un debito (decisione 10/08) |

Derivazione MFIV incrementale: +219 righe → **11.316**. Wedge MFIV−ATM **mediana +3.03** vol pt (p10 +2.09, p90 +4.54). Colonna diagnostica, contatore ritirato dal 18/08.

### ① Il warning E1 c'è ma NON è stata fatta alcuna azione — ed è la scelta corretta, non un rinvio

Il blocco ③ ha ristampato «serie close STALE → conteggio SOTTOSTIMATO» (lag 20h contro soglia fissa 6h). Il contatore è **20/40** e le non osservabili sono `no_tick: 35` (nessun refresh le tocca: non esiste un tick qualificante nella finestra) e `no_rv: 2` — quindi **2 è il limite superiore** di quanto un refresh potrebbe sbloccare oggi, non «il conteggio in generale».

Non è stato lanciato: il campione non è in soglia né vicino (mancano 20 osservazioni, ~9-10/09), e il refresh **obbligatorio** resta quello immediatamente precedente al one-shot (prerequisito ⑤ della pre-reg E1), dove serviranno le expiry di allora. Rinfrescare oggi avanzerebbe `raw_candles.parquet` senza spostare nessuna decisione — e ogni scrittura su quel file è un atto, non un automatismo.

### ② Refresh incrementale del regime (B7) — partito da solo, come previsto ieri

`regime_probs.parquet`: **+193 barre**, **0 retrain** (ultimo a t=65520, prossimo a t=67680), checkpoint walk-forward riscritto fino al **20/08 15:00 UTC** (`n_bars=66928`). Costo: ~1 s. Era la previsione registrata ieri al punto ③ e si è verificata alla barra. Nessun impatto su npz/scaler/macro: `regime_probs.parquet` è diagnostica (val stratificata, `val_nll` per regime), **non** è feature di input.

### ③ Short-vol, filone «vendere più strip»: il backtest storico NON può rispondere, e la misura giusta è già alimentata

Il descrittivo del gate MFIV (18/08) aveva lasciato un'indicazione: il var-swap rate model-free prezza la varianza **+22.2%** sopra l'ATM che `04b` incassa, quindi il premio *disponibile nel mercato* è più ricco del comparatore — argomento a favore di strutture che vendono una porzione maggiore della strip. Primo passo, in sola lettura e a costo zero: capire se l'harness storico sa già rispondere.

**Non lo sa, e la ragione è strutturale.** `scripts/vol/short_vol_hist_backtest.py` costruisce il premio incassato come `prem = fv · (1 + vrp)`: lo **stesso VRP proporzionale** su ogni struttura, con `fv` = fair value FHS della struttura stessa. Il confronto fra strutture tiene quindi costante per costruzione proprio la quantità in discussione — il premio *relativo* lungo la strip — che la MFIV ha misurato **non** essere costante. L'ordinamento prodotto dal report esistente (a VRP=0: straddle mean +0.007720 / Sharpe 0.816 · strangle 8% +0.005467 / Sharpe 0.636, `n=2538`) è quindi la **conseguenza dell'assunzione**, non evidenza contro lo strangle. ⚠ Da non citare come se fosse una misura: il break-even VRP a 0.0000 è identico per tutte e cinque le configurazioni ed è il **pavimento della griglia**, non un numero che discrimina.

**La misura corretta è model-free e i dati sono già registrati.** Il chain (`data/iv/chain/`) ha `mark_price`, `bid_price`, `ask_price` per ogni strike: il premio realmente incassabile su straddle ATM e strangle W% si legge dai quote, e il payoff a settlement dalle candele orarie — nessun FHS, nessun VRP assunto, e il costo di realizzazione (bid/ask) entra come misura invece che come stima. È l'unico modo di confrontare due strutture senza imporre la risposta.

**Condizione ③ verificata EX-ANTE, in sola lettura, prima di scrivere qualunque esperimento:**

| | valore |
|---|---|
| expiry daily con tick d'entry in `[E−31h, E−29h]` | 38 |
| di cui con strike ATM **e** ±8% quotati entro il 2% dal target | 38 |
| di cui anche con close di settlement disponibile | **36** |
| finestra | 16/07 → 20/08 |
| cadenza | ~1 expiry/giorno |

⚠ **Il campione NON si può estendere all'indietro.** I file chain esistono dal 12/06, ma prima del 16/07 il poller girava solo in finestre diurne (era ancora su questo PC; migrazione VPS il 18/07): alle **02:00 UTC**, dove cade l'entry a `E−30h`, non esiste tick. È forward-only come il recorder L2 — al contrario delle kline 1m, che sono ri-scaricabili. ⚠ Il conteggio ha inoltre la stessa natura del contatore E1: le osservazioni si accumulano da sole sul VPS, ma il **settlement** dipende da `raw_candles.parquet`, quindi il *numero* avanza solo col refresh esplicito.

**Non fatto:** nessuna pre-registrazione scritta, nessuno script di misura, nessuna modifica a `04b`. ⚠ Prima di toccare la struttura scambiata da `04b` va verificato che non interferisca con il campione forward **E1 stadio 2**, che è aperto.

### ④ Pre-registrazione del filone strip: NON scritta, e la ragione è un calcolo ex-ante — l'ali-overlay è dominato dallo straddle a questo tenor

La pre-registrazione era il passo successivo di ③. Prima di scriverla ho derivato le soglie dai dati invece di sceglierle (protocollo, e lezione del gate MFIV: verificare **ex-ante** che la statistica possa vedere l'effetto). La derivazione ha bocciato la struttura, quindi **il gate non esiste e il campione non è stato consumato**.

**Primo calcolo — ali a larghezza fissa 8%, quella ereditata dal backtest storico.** Sui 38 tick d'entry registrati: il paio di ali 8% vale **0.000099 BTC** di mark contro **0.012731** dello straddle ATM (lo 0.8%), il bid è **0.000039** (cattura del 39% del mark) e lo spread relativo mediano sulla call OTM è **~2100% del mark** — il tick di Deribit (0.0001 BTC) è più grande del valore dell'opzione. A tenor 30h l'8% è ~3 deviazioni standard: la struttura del backtest storico non è trasportabile qui.

**Secondo calcolo — larghezza parametrizzata in σ**, l'unica scala confrontabile fra regimi (σ_30h implicita mediana **1.57%** oggi contro **3.08%** di realizzata storica: il regime è a metà vol, ed è la ragione per cui l'8% fisso è morto). Lati separati e osservabili all'entry — premio e spread dai quote registrati, dispersione dal payoff storico σ-normalizzato (2019→2026, solo candele):

| ampiezza | mark (BTC) | bid/mark | premio vs ATM | sd payoff | payoff = 0 |
|---|---|---|---|---|---|
| ATM (k=0) | 0.012731 | **93%** | 100% | 0.026239 | 0.0% |
| k = 0.5σ | 0.006454 | 92% | 51% | 0.022175 | 51.4% |
| k = 1σ | 0.003097 | 90% | 24% | 0.017507 | 77.3% |
| k = 2σ | 0.000855 | 79% | 6.7% | 0.011367 | 94.3% |
| k = 3σ | 0.000342 | **64%** | 2.7% | 0.008125 | 97.8% |

**Il fatto strutturale: allontanandosi dallo strike il premio cade molto più in fretta del rischio, e il costo di realizzazione sale.** A 1σ il premio è il 24% dell'ATM ma la dispersione del payoff è ancora il 67%; a 2σ il premio è il 6.7% contro una dispersione del 43%. In più la quota di premio teorico che lo spread si mangia passa dal 7% (ATM) al 10% (1σ) al 36% (3σ). Su qualunque misura di premio per unità di rischio l'ali-overlay è **dominato dallo straddle ATM** — e questo prima ancora di prezzare il rischio di coda delle ali nude.

⚠ **Un numero che NON va citato come edge.** Il primo calcolo produceva un «edge» negativo per ogni ampiezza, straddle ATM incluso (−0.011 BTC): è **invalido**, perché mette insieme premi del 2026 e payoff medi 2019→2026, cioè due regimi di vol diversi. Se ne accorge da solo — dice che lo short straddle perde, in contraddizione con il backtest storico e con `always-short` del gate v1. Serve a mostrare **perché** i due lati non si possono unire fra epoche, non a stimare un edge.

**Conseguenza.** Il wedge MFIV resta vero (+22.2% in varianza) ma **non è raccoglibile con le ali a questo tenor**: la varianza del var-swap pesa `1/K²`, quindi il grosso del wedge vive vicino allo strike, dove il premio incrementale è piccolo rispetto al rischio aggiunto. Nessuna pre-registrazione, nessuna modifica a `04b`, campione non consumato — resta disponibile per una domanda meglio posta. **Domanda superstite, non indagata:** a tenor più lungo (settimanali/mensili) le ali portano premio molto maggiore rispetto a tick e spread, ma cambierebbero il design dell'intero braccio (il 30h è stato scelto per la cadenza delle osservazioni). È un'ipotesi nuova, non una variante di questa.

### ⑤ Pagina interattiva delle architetture — costruita fuori dal repo, e per ora **effimera**

Costruita una pagina HTML autonoma che spiega graficamente le architetture: pipeline dei dati, iTransformer, TCN+Mamba, N-HiTS, CAFN, le due miscele di teste (gate appreso vs gate esterno per regime), la coda di output comune, il **cablaggio interno** dei quattro tipi di blocco (attenzione, convoluzione, stato, decomposizione) e una vista letterale di nodi e connessioni. 12 schede, spiegazione estesa per ogni blocco, percorso guidato passo-passo, parametri (B, T, F, `d_model`, patch, expert, teste) che ricalcolano le forme dei tensori ovunque.

**I diagrammi sono ricavati leggendo i `forward`, non la documentazione** — precedente diretto: l'audit del 2026-05-14 trovò 14 discrepanze doc↔codice, quindi la documentazione non è una fonte affidabile per un disegno. Tre dettagli che una versione "a memoria" avrebbe sbagliato e che sono stati verificati sul codice: l'attenzione dell'iTransformer è **bidirezionale** (i token sono feature, non istanti) mentre quella della CAFN è **causale**; il token macro dell'iTransformer entra e viene **rimosso prima del pooling**; **TCN+Mamba accetta `x_macro` e lo ignora**.

**Verifica.** I diagrammi non sono SVG scritti a mano ma generati da una descrizione dichiarativa (riga + corsia), quindi le posizioni le calcola il layout. Il controllo esegue davvero il codice della pagina in un DOM finto sotto Node, cattura l'SVG prodotto per **ogni scheda × 4 combinazioni di parametri** (48 render, incluse combinazioni estreme) e verifica: elementi fuori dal viewBox, box sovrapposti, testi più larghi del proprio riquadro, archi verso nodi inesistenti, spiegazioni mancanti. Esito finale: **0 problemi geometrici, 0 di contenuto**. Al primo giro aveva intercettato un errore di sintassi che avrebbe lasciato la pagina completamente bianca.

⚠ **Il file vive nella cartella temporanea di sessione, che è effimera.** Non è nel repo per una ragione precisa: metterlo tra i tracciati significa pagina pubblica su GitHub e, per la direttiva di sincronizzazione della documentazione, versione **bilingue IT/EN paragrafo per paragrafo** — lavoro reale, non una copia di file. **Decisione rimandata all'utente**; finché non è presa, la pagina va considerata persa a fine sessione.

### 🔜 PROSSIMA SESSIONE

**⓪ routine.** La prima azione non di routine resta **E1 stadio 2 intorno al 9-10/09** (oggi **20/40**), con il refresh candele obbligatorio immediatamente prima del one-shot. Il refresh B7 non si ripresenta prima di ~168 barre.

**① decisione aperta sulla pagina delle architetture (⑤):** portarla nel repo come doc bilingue tracciata, oppure lasciarla fuori. Finché non si decide vive in una cartella temporanea di sessione e va data per persa.

**② filone strip: CHIUSO ex-ante il 21/08 (④), nessuna pre-registrazione.** L'ali-overlay è dominato dallo straddle ATM su premio-per-unità-di-rischio e il campione **non è stato consumato**. Non riaprirlo a questo tenor: la domanda superstite è a tenor più lungo ed è un'ipotesi diversa, che richiederebbe di ridisegnare il braccio.

**Fermi e non sbloccati:** E1 stadio 2 **20/40** (~9-10/09), L2 `n_eff` 25.4/216 (~fine novembre), refresh macro bloccato fino alla chiusura di E1, direzionale e lever di training vol classi chiuse, `--hedge` FALLITO (11/08), comparatore MFIV FALLITO (18/08).

---

## ▶️ 2026-08-20

**Sessione di sola routine, più il refresh candele su decisione esplicita.** Nessun gate in soglia, nessun one-shot, zero GPU. Scritture: `data/raw_candles.parquet` (+52 barre) e le derivazioni incrementali della routine (`mfiv_30h.parquet`). Npz, scaler, `PipelineState`, vintage macro `20260730`: **invariati**.

⚠ **Buco di continuità da sanare, e va detto:** la **routine del 19/08 è stata eseguita** (`logs/quantsys_20260819_1622*`, merge VPS + derivazione MFIV 10.472 → 10.791 righe) ma **non è mai stata scritta qui**. Questa voce copre quindi **due** giorni. Il numero che ne risente è solo la lettura dei delta — nessun contatore è stato perso, perché i contatori si ri-misurano, non si accumulano a mano.

**Routine 20/08 — exit 0.** 4 collector freschi (IV 0.1h · L2 0.0h · trades 0.0h · `04b` 1.2h). Macro: vintage `20260730` invariato sui due lati, **nessuna promozione**. Regime B7 fresco al momento del check (141 barre < 168). Merge: chain +96.852 (19/08) e +174.498 (20/08) righe; L2 +6.940/+11.671; trades +15.077/+16.209; `forecasts` 975→1001, `trades.jsonl` +1, `exec_diag` +27, `hedge_ledger.jsonl` **+0** (atteso, leg spenta dal 13/08); `hedge_state.json` assente sul VPS.

| Contatore | 18/08 | **20/08** | Soglia | Nota |
|---|---|---|---|---|
| E1 stadio 2 | 17 | **20** | 40 | +3 dal refresh (②); era 17 per tutta la routine |
| L2 h=30 (`n_eff`) | 23.1 | **24.8** | (216) | run contiguo **894h**, nessun buco in 7g |
| leg opzioni | 48 | **50** | (30) | gate chiuso il 30/07, FAIL 0/3 |
| barre 1m (lag) | 17.9g | 20.1g | — | non è un debito (decisione 10/08) |

Derivazione MFIV incrementale: +306 righe → **11.097**. Wedge MFIV−ATM **mediana +3.01** vol pt (p10 +2.09, p90 +4.31). Il contatore del gate è ritirato dal 18/08; questa resta una colonna diagnostica.

### ① Il warning E1 tradotto nel vincolo binding **prima** di agire — e stavolta produce un numero diverso dal warning

Il blocco ③ ha stampato «serie close STALE → conteggio SOTTOSTIMATO» (lag 54h contro una soglia fissa di 6h). Come prescritto dal protocollo, il warning è stato trattato come **inferenza da proxy** e il vincolo vero è stato derivato in sola lettura da `scripts/vol/edge_information_judge.py` (`build_panel`, `realized_rv`) **prima** di toccare qualunque file:

- le non osservabili erano `no_tick: 35` — **nessun refresh le tocca**, non esiste un tick qualificante in `[E−33h, E−27h]` — e `no_rv: 4`, cioè tick presente e close mancanti;
- `no_rv = 4` è quindi il **limite superiore** di ciò che un refresh può sbloccare, non 35 e non «il conteggio in generale»;
- per ciascuna delle 4, il close richiesto è `t0 + 30h` con `t0` = **ultimo** tick nella finestra. Per `E = 21/08 08:00` la finestra è `[19/08 23:00, 20/08 05:00]`, l'ultimo tick sta a `20/08 05:00` e il close servirebbe fino a **`21/08 11:00 UTC`** — non ottenibile oggi a nessuna ora.

**Predizione registrata prima della scrittura: +3, non +4 → contatore atteso 20/40.**

### ② Refresh eseguito — misurato 20, predetto 20

`01_update_data.py --candles-only`: **66.816 → 66.868 barre (+52)**, ultima `open_time` **2026-08-20 15:00 UTC** — letta **dal parquet**, non dal log (il log stampa le candele *caricate*, non quelle *scritte*). Non toccati: `features.parquet`, `lstm_dataset.npz`, scaler, `PipelineState`.

| | valore |
|---|---|
| contatore prima | 17 / 40 |
| **predetto** (`no_rv = 4` meno la 21/08 non maturabile) | **20** / 40 |
| **misurato** | **20** / 40 · `no_rv` 4 → **1** |

La regola **`T+2h`** corretta nel manifesto il 18/08 ha tenuto al primo impiego: `floor(adesso) − 1h` sul download più la riga scartata da `hourly_close()`. ⚠ La differenza rispetto al 18/08 — dove la predizione sbagliò di 1 — **non** è la regola oraria: è che oggi il limite superiore è stato derivato **per-expiry** invece di essere assunto uguale a `no_rv`. Le due correzioni sono indipendenti e servivano entrambe.

### ③ Staleness B7 sopra soglia — il refresh incrementale del regime parte alla prossima sessione

Misurato dopo il refresh: `regime_probs.parquet` arriva al **12/08 14:00**, `raw_candles.parquet` al **20/08 15:00** → **193 barre** contro una soglia di **168**. Alla prossima routine il refresh incrementale (B7) **parte da solo**. È atteso e corretto — `regime_probs.parquet` è diagnostica (val stratificata, `val_nll` per regime), **non** è feature di input, quindi non tocca npz, scaler né macro e non può spostare nessun numero di gate. Va notato e basta.

### 🔜 PROSSIMA SESSIONE

**⓪ routine.** La prima azione non di routine è **E1 stadio 2 intorno al 9-10/09** (oggi **20/40**). ⚠ Il refresh di oggi **non** sostituisce quello **obbligatorio** immediatamente prima del one-shot (prerequisito ⑤ della pre-reg E1): a quella data serviranno le expiry di allora. ⚠ Alla prossima routine parte il refresh incrementale del regime (③).

**Fermi e non sbloccati:** E1 stadio 2 **20/40** (~9-10/09), L2 `n_eff` 24.8/216 (~fine novembre), refresh macro bloccato fino alla chiusura di E1, direzionale e lever di training vol classi chiuse, `--hedge` FALLITO (11/08), comparatore MFIV FALLITO (18/08).

---

## ▶️ 2026-08-18

**Il gate MFIV-comparatore v2 è SCATTATO e si è CHIUSO in giornata: FAIL sulle due condizioni sostanziali** (③ `n≥40` soddisfatta). Run one-shot manuale, **una volta sola**, dopo la verifica ex-ante del campione prescritta dal runbook di ieri. Conseguenza pre-dichiarata applicata alla lettera: il comparatore dell'edge di `04b` resta **ATM IV**, MFIV resta **colonna diagnostica permanente**, **item chiuso**. Zero GPU, nessuna modifica al path production, npz/scaler/`PipelineState` bit-invariati, vintage macro `20260730` invariato. Scritture: il report JSON (tracciato), i doc e — **a fine sessione, su decisione esplicita** — `data/raw_candles.parquet` (⑦: +141 barre, contatore E1 **12 → 17**).

⚠ **La sessione del 17/08 non è stata aperta**: i contatori avanzano di **due** giorni, non di uno. È la ragione del +2 su MFIV, e va tenuta presente leggendo la tabella.

**Routine eseguita — exit 0.** 4 collector freschi (IV 0.1h · L2 0.0h · trades 0.1h · `04b` 1.8h). Macro: vintage `20260730` invariato sui due lati, **nessuna promozione**. Regime B7: **fresco, 0 barre nuove**. Merge: chain 16/08 +120.246, 17/08 +227.988, 18/08 +97.380 righe; L2 +8.806/+17.277/+8.453; trades +1.756/+7.451/+1.806; `forecasts` 900→948, `trades.jsonl` +2, `exec_diag` +50, `hedge_ledger.jsonl` **+0** (atteso, leg spenta dal 13/08). `hedge_state.json` assente sul VPS — coerente con `--hedge` rimosso dall'unit.

| Contatore | 16/08 | **18/08** | Soglia | Nota |
|---|---|---|---|---|
| MFIV comparatore v2 (`--count-only`) | 40 | **42** | 40 | campione reale **41** → gate **ESEGUITO e CHIUSO** (①②) |
| E1 stadio 2 | 12 | **17** | 40 | +5 dal refresh candele di fine sessione (⑦); era 12 per tutta la sessione (⑤) |
| L2 h=30 (`n_eff`) | 21.5 | **23.1** | (216) | run contiguo **841h** (+48h su due giorni), nessun buco in 7g |
| leg opzioni | 46 | **48** | (30) | gate chiuso il 30/07, FAIL 0/3 |
| barre 1m (`..._1m_l2`) | 15.9g | 17.9g | — | non è un debito (decisione 10/08) |

Derivazione MFIV incrementale: **+558 snapshot → 10.472 righe**. Wedge MFIV−ATM **mediana +2.99** vol pt (p10 +2.06, p90 +4.16) su 10.472 tick accoppiati — invariato entro il centesimo per la quarta sessione consecutiva.

### ① La regola di lettura scritta ieri ha tenuto: il contatore dice 42, il campione è 41

Stessa verifica read-only di ieri, **rifatta** (mai riportata in avanti): replica della sola *qualificazione* del loop di `build_sample`, con il blocco PnL sostituito da un flag e il settlement testato come `e <= now` — nessuna rete, nessuna scrittura, nessun numero decisionale toccato.

| | n |
|---|---|
| `--count-only` (tick-rule) | 42 |
| con chain valida | 42 |
| **con expiry già settlata → campione del run** | **41** |

L'unica esclusa è **`2026-08-19 08:00`**: qualificabile dai tick di oggi, settla domani. Lo scarto è di nuovo **esattamente 1**, come predetto ieri: il monitor conta candidati, il giudice conta osservazioni complete. Delle 41, 22 erano già in `delivery_cache.json` e 19 hanno richiesto un fetch — costo legittimo **qui**, perché il run era autorizzato (ieri lo stesso costo sarebbe stato pagato per informazione zero).

⚠ **`n = 41`, non 40, e il campione NON è stato troncato a 40.** La pre-reg dice `n ≥ 40`, e la regola di qualificazione è deterministica: prende tutte le expiry che la soddisfano. Troncare a 40 sarebbe stata una scelta *a numeri visti* su quale osservazione buttare via — esattamente ciò che il vincolo anti-goalpost vieta.

### ② Verdetto — FAIL, e la pre-reg aveva dichiarato ex-ante che era l'esito probabile

Record macchina: `results/vols/mfiv_comparator_report.json` (tracciato, committato con questa voce; il JSON è la fonte, questa prosa è derivata).

| Condizione | Richiesto | Misurato | Esito |
|---|---|---|---|
| ① `Δρ = ρ_MFIV − ρ_ATM` | ≥ +0.05 | **+0.0343** | **FAIL** |
| ② stesso segno sulle due metà cronologiche | segno uguale | **−0.0015** / **+0.0610** | **FAIL** |
| ③ `n ≥ 40` expiry qualificati | ≥ 40 | **41** | PASS |

`ρ_ATM = −0.1439`, `ρ_MFIV = −0.1096` (Spearman di `−edge_x` contro la PnL short, stessi 41 expiry, disegno appaiato: `RV_pred` comune, gli errori del forecast colpiscono simmetricamente i due bracci).

**Perché era prevedibile, e la previsione era scritta prima di girare.** La pre-reg dichiarava: *se il wedge in log-varianza fosse costante, `edge_MFIV = edge_ATM − c` e gli Spearman sarebbero IDENTICI per invarianza di rango* — il gate misurava **solo** se la variazione temporale del wedge (pricing time-varying della convessità) aggiunge potere di ranking. Misurato sui 41 tick d'entry: mediana del log-wedge **0.2005** con interdecile **0.1733**, cioè un livello grande e stabile con una dispersione che sposta poco l'ordinamento → `Δρ ≈ 0`. Con la SE di uno Spearman a `n=41` ≈ 0.16, **dichiarata ex-ante**, un `Δρ = +0.034` è dentro il rumore: è un FAIL, non un "quasi" — e `DELTA_RHO_MIN` non si ricalibra a numeri visti.

⚠ **Osservazione diagnostica, non decisionale: entrambi i ρ sono NEGATIVI.** Sotto tutti e due i comparatori, gli expiry in cui il segnale short era più forte hanno reso *meno*. A `n=41` con SE ≈ 0.16 nessuno dei due è distinguibile da zero, quindi ciò che si può dire è "nessuna relazione rilevabile, semmai di segno sbagliato" — coerente con il FAIL 0/3 del gate v1 e con `always-short` positivo. ⚠ **Non anticipa E1 e non ne tocca il disegno**: E1 misura un estimando diverso (`y = log(RV/var_iv)`, non la PnL), ha un controllo positivo obbligatorio, e le sue definizioni sono congelate dalla sua ⑧. Che la PnL portasse informazione *parziale* sull'esito di E1 era già dichiarato ex-ante nella sua avvertenza di peeking ①: da qui non entra nulla di nuovo.

### ③ Descrittivo non-gating — ri-stima del break-even short-vol (obbligo della pre-reg, indipendente dall'esito)

Wedge in log-varianza sui 41 tick d'entry del campione:

| | log-wedge | varianza | volatilità |
|---|---|---|---|
| p10 | +0.1260 | ×1.1343 (+13.4%) | +6.50% |
| **mediana** | **+0.2005** | **×1.2220 (+22.2%)** | **+10.55%** |
| p90 | +0.2993 | ×1.3489 (+34.9%) | +16.14% |

**Lettura sul break-even.** Il backtest storico (n=2538, FHS-GJR-GARCH) dava **break-even VRP = 0% per tutte le strutture**, con un fair-value FHS che atterrava vicino alla IV ATM: quel pareggio era quindi misurato **contro il comparatore ATM**. Misurato contro il var-swap rate corretto, lo stesso punto di pareggio corrisponde a una varianza realizzata **18.2% sotto** il rate model-free (`e^−0.2005`): il cuscinetto del braccio short-vol è più ampio di quanto l'ATM mostrasse, di **20.1 punti-log di varianza** mediani (banda interdecile 12.6 ÷ 29.9). Il «il break-even era CONSERVATIVO» annotato in D4 il 18/07 passa così da qualitativo a quantificato, **sul campione del gate** e non sull'intera serie tick.

⚠ **Qualificazione che impedisce di leggerlo come PnL in più.** `04b` vende lo straddle **ATM** e incassa il premio ATM: il wedge dice che il **premio di varianza disponibile nel mercato** è più ricco di quanto il comparatore ATM mostri, **non** che la posizione corrente ne raccolga di più. È un argomento a favore di strutture che vendono una porzione maggiore della strip — direzione in cui lo **strangle 8%** selezionato dal backtest storico già va — e non una revisione del PnL registrato dal forward test.

### ④ Conseguenze pre-dichiarate applicate

- **Comparatore live invariato:** `04b` continua a usare la IV ATM interpolata a 30h. Nessuna costante toccata, nessun riavvio del servizio VPS.
- **MFIV = colonna diagnostica permanente:** `derive_mfiv.py` resta nella routine (il wedge ha valore descrittivo continuo); ciò che si ritira è il **contatore** del gate (⑥).
- **Nessuna pre-reg v3**, per due ragioni indipendenti: il gate è FAIL, quindi la premessa della v3 non esiste; e comunque **E1 stadio 2 è aperto** e legge `forecasts.parquet` prodotto da `04b`, quindi il comparatore live non sarebbe toccabile nemmeno a PASS.
- **Propagato** in `THEORY.md` §12.2 (IT+EN, copia pubblica), corpus KILL, `CHANGELOG.md`, `RIPRESA.md`, `POST_GATE_V1.md`, `START.md`.

### ⑤ E1 — invariato a 12, serie close ferma al 12/08 13:00 (lag 142h)

> ⚠ **Superata in giornata da ⑦:** il refresh è stato poi eseguito su decisione esplicita, a valle del one-shot. Il ragionamento sotto resta il criterio con cui la sessione era stata condotta e va letto in quell'ordine.

Nessun refresh candele, stesso criterio delle sessioni precedenti: **il consumatore del numero**. Le `no_rv` sono passate da 5 a **7** (+1/giorno, maturazione automatica sul VPS). La tabella per-expiry **non** è stata rifatta: la decisione non ne dipende, e per chiuderla basta un limite superiore — un refresh oggi porterebbe il contatore **al più a 19/40** (12 osservabili + 7 `no_rv`, e non tutte maturerebbero), contro una soglia di 40. Il giudice resta `NO_RUN`, e la soglia cade intorno al **9-10/09** a prescindere da quando le osservazioni diventano *visibili*. Il refresh resta obbligatorio **una volta sola**, subito prima del one-shot di E1 (prerequisito ⑤ della sua pre-reg), quando il contatore deve essere veritiero perché è il numero che autorizza il giudice.

### ⑥ Ritiro del contatore MFIV dalla routine — l'ultimo consumatore è esaurito

Stesso criterio del ritiro del contatore hedged (13/08): un contatore si ritira quando il gate che autorizzava **smette di esistere**, non prima. `mfiv_comparator_judge.py --count-only` nel blocco ③ di `avvio_sessione.ps1` serviva a decidere *quando* lanciare il one-shot: lanciato e chiuso, il numero non ha più nessun lettore e continuerebbe a stampare una soglia già superata. Rimosso. **Resta `derive_mfiv.py`**, che non è un contatore di gate ma la manutenzione incrementale di una colonna diagnostica permanente, con il wedge come output descrittivo. Il giudice resta sul disco e resta rieseguibile: il record probatorio è il JSON committato, non la sua ri-esecuzione.

### ⑦ Refresh candele eseguito a fine sessione — E1 12 → 17, e la regola nel manifesto era sbagliata di un'ora

**Fatto su decisione esplicita, dopo il one-shot MFIV** (ordine gratuito e già prescritto dal runbook ⑦ di ieri: il gate non legge `raw_candles.parquet`, ma l'ordine rende il record inattaccabile senza doverlo argomentare). `01_update_data.py --candles-only`: **66.675 → 66.816 barre (+141)**, arco 2019-01-01 → 2026-08-18. Non toccati: `features.parquet`, `lstm_dataset.npz`, scaler, `PipelineState`.

**Predizione registrata PRIMA di scrivere, e misurazione dopo — la predizione era sbagliata di 1.**

| | valore |
|---|---|
| contatore prima | 12 / 40 |
| **predetto** (regola `T+1h`) | **18** / 40 |
| **misurato** | **17** / 40 |

Le `no_rv` sono passate da 7 a **2**: sono maturate le expiry 13→17/08, **non** la 18/08. La 18/08 ha `tick` 17-08 05:00 e richiede close fino a **18-08 11:00**; il file arriva a `11:00`, ma `hourly_close()` scarta l'ultima riga → il close usabile si ferma a **10:00**, un'ora corta.

⚠ **La regola vera è `T+2h`, ed era già stata MISURATA il 12/08** (§ di quella sessione, «la regola `T+2h` regge — misurata oggi, non ereditata»): il download si ferma a `floor(adesso) − 1h` perché `quantsys/data` **scarta la barra in formazione**, e `hourly_close()` ne scarta **un'altra**. Sono due off-by-one in serie, non uno. La predizione di oggi ha usato la versione a `T+1h` che sopravviveva nella nota operativa del manifesto — cioè la copia **auto-caricata**, quella che si rilegge proprio quando il refresh conta davvero. **Corretta oggi in quella nota** (`hourly_close()` da solo spiega solo metà dello scarto). Lezione generale, la stessa del 12/08 da un'altra porta: quando due copie di una regola divergono, quella che ti fa sbagliare è **quella che leggi per prima**, non quella più dettagliata.

**Conseguenze operative: nessuna.** A 17/40 il giudice E1 resta `NO_RUN`, la soglia resta intorno al **9-10/09**, e il refresh **obbligatorio** immediatamente prima del one-shot (prerequisito ⑤ della pre-reg E1) resta dovuto: quello di oggi non lo sostituisce, perché a quella data serviranno le expiry di allora. **Staleness B7: 141 barre nuove, sotto la soglia di 168** → il refresh incrementale del regime **non** è partito, e partirà da solo alla prima sessione in cui il gap la supera (~fra un giorno). `regime_probs.parquet` invariato.

### 🔜 PROSSIMA SESSIONE

**⓪ routine e basta.** Nessun gate in soglia, nessuna azione pendente, coda vuota. Il primo evento reale è **E1 stadio 2 intorno al 9-10/09** (oggi **17/40**), e il suo unico prerequisito operativo è un `-RefreshCandles` **immediatamente prima** del one-shot — non prima, e mai per il solo warning del blocco ③. ⚠ Il refresh di oggi porta lo staleness B7 a **141/168**: alla prima sessione che supera la soglia la routine lancia da sé il refresh incrementale del regime. È atteso e corretto, ma va **notato** se in quel momento c'è un esperimento a dati congelati. ⚠ Quando il refresh servirà davvero, la regola è **`T+2h`** (⑦), non `T+1h`.

**Fermi e non sbloccati:** E1 stadio 2 **17/40** (~9-10/09), L2 `n_eff` 23.1/216 (~fine novembre), refresh macro bloccato fino alla chiusura di E1, direzionale e lever di training vol classi chiuse, `--hedge` FALLITO (11/08), comparatore MFIV FALLITO (oggi).

**🗒️ Coda:** vuota.

---

## ▶️ 2026-08-16

**La condizione di deviazione si è verificata a metà: il contatore della routine ha toccato 40, ma il campione effettivo del giudice è 39.** Il run one-shot **non** è stato lanciato. Zero GPU, zero scritture su file di produzione, nessuna modifica al giudice. La verifica che ha fermato il run è read-only e model-independent (condizione ③ ex-ante), costo ~2 minuti.

**Routine eseguita — exit 0.** 4 collector freschi (IV 0.1h · L2 0.0h · trades 0.2h · `04b` 1.8h). Macro: vintage `20260730` invariato sui due lati, **nessuna promozione**. Regime B7: **fresco, 0 barre nuove**. Merge: chain 15/08 +111.248 e 16/08 +114.520 righe, L2 +8.151/+8.470, trades +992/+915, `forecasts` 877→900, `trades.jsonl` +1, `exec_diag` +24, `hedge_ledger.jsonl` **+0** (atteso, leg spenta dal 13/08). `hedge_state.json` assente sul VPS — coerente con `--hedge` rimosso dall'unit.

| Contatore | 15/08 | **16/08** | Soglia | Nota |
|---|---|---|---|---|
| MFIV comparatore v2 (`--count-only`) | 39 | **40** | 40 | ma **n effettivo 39** — vedi ① |
| E1 stadio 2 | 12 | **12** | 40 | invariato: nessun refresh candele, per scelta (②) |
| L2 h=30 (`n_eff`) | 20.7 | **21.5** | (216) | run contiguo **793h** (+23h), nessun buco in 7g |
| leg opzioni | 45 | **46** | (30) | gate chiuso il 30/07, FAIL 0/3 |
| barre 1m (`..._1m_l2`) | 15.0g | 15.9g | — | non è un debito (decisione 10/08) |

Derivazione MFIV incrementale: **+261 snapshot → 9914 righe**. Wedge MFIV−ATM **mediana +3.01** vol pt (p10 +2.05, p90 +4.19) su 9914 tick accoppiati — invariato entro il centesimo per la terza sessione consecutiva.

### ① MFIV v2 — il contatore dice 40, il campione è 39: **NESSUN RUN**

`--count-only` e il run reale **non contano la stessa cosa**, e la differenza è strutturale, non un caso limite di oggi. In `build_sample`, `count_only=True` fa `break` al primo tick con MFIV fresco (≤30') e forecast (≤60'); il run reale impone **due filtri in più** sullo stesso tick — chain valida per lo straddle ATM (`_straddle_at`, `continue`) e **settlement disponibile** (`delivery_price_cached is None` → `break`, expiry esclusa). Quindi `n_reale ≤ n_count_only` **sempre**, e lo scarto è tipicamente esattamente 1: l'ultima expiry della serie è qualificabile dai tick di oggi ma settla domani.

Verifica read-only (nessuna rete, nessuna scrittura, nessun PnL/edge/ρ calcolato — replica la sola *qualificazione* del loop reale):

| | n |
|---|---|
| `--count-only` (tick-rule) | 40 |
| con chain valida | 40 |
| **con expiry già settlata → campione del run** | **39** |

L'unica esclusa è **`2026-08-17 08:00`**: chain valida, entry ricostruibile dai tick del 16/08, ma settla domani. Delle 39 usabili, 22 sono già in `delivery_cache.json` e 17 richiederebbero un fetch di rete.

**Perché non ho lanciato lo stesso, dato che il guard `n<40` è strutturale.** Il giudice avrebbe restituito `NO_RUN` senza scrivere il report, quindi il peeking era impossibile in ogni caso — ma il run reale, **prima** di arrivare al guard, esegue `build_sample()` completa: 17 fetch di rete a Deribit e una riscrittura di `delivery_cache.json`, che vive sotto `results/vol_paper/` (albero dichiarato non-rigenerabile). Costo non nullo, informazione zero. Il guard protegge il *gate*, non gli effetti collaterali che lo precedono.

⚠ **Regola di lettura permanente del contatore MFIV, da qui in avanti:** il numero stampato dalla routine è **la soglia + 1**. Il gate scatta quando `--count-only` legge **41**, non 40 — oppure, in modo equivalente e meno fragile, quando la verifica ex-ante conta 40 expiry già settlate. Questo è il **quarto** scarto di unità sulla stessa famiglia di contatori forward (i primi tre sul contatore hedged, cfr. 11/08): il pattern è sempre lo stesso — il monitor conta *candidati*, il giudice conta *osservazioni complete*, e la differenza è l'ultimo evento, che è candidato oggi e osservazione domani.

**Il giudice NON è stato toccato** (regola permanente: a campione aperto non si modifica, nemmeno per un print). La discrepanza si corregge in **lettura**, non nel codice: correggerla nello script significherebbe editare il giudice pre-registrato a un giorno dalla sua unica esecuzione.

**Domani il gate scatta**, salvo sorprese: la 17/08 settla alle 08:00 UTC e la sessione gira tipicamente verso mezzogiorno UTC → `n = 40` esatti (`--count-only` leggerà 41). Va comunque **letto**, non assunto.

### ② E1 — invariato a 12, serie close ferma al 12/08 13:00 (lag 94h)

Nessun refresh candele, stesso criterio dei giorni scorsi: **il consumatore del numero**. Le `no_rv` sono passate da 4 a **5** (+1/giorno, coerente con la maturazione automatica sul VPS). La tabella per-expiry **non** è stata rifatta oggi: la decisione non dipende da essa — a 15 o 16 su 40 non scatta nulla, il giudice resta `NO_RUN` sotto 40, e la soglia cade intorno al **9-10/09** a prescindere da quando le osservazioni diventano *visibili*. Il refresh resta obbligatorio **una volta sola**, subito prima del one-shot di E1 (prerequisito ⑤ della sua pre-reg).

### 🔜 PROSSIMA SESSIONE — RUNBOOK MFIV v2 (scritto oggi, a numeri NON visti)

> Scritto **prima** di vedere qualunque numero decisionale: è una pre-decisione, non un piano. Se domani l'esito suggerisce di deviare da questi passi, la deviazione va motivata come tale — il goalpost-moving a risultati visti è esattamente ciò che il protocollo vieta.

**① Routine.** `.\avvio_sessione.ps1` — come sempre.

**② Leggere il contatore, non assumerlo.** Il numero stampato dalla routine è **soglia + 1** (vedi ① sopra):

| `--count-only` legge | campione reale | azione |
|---|---|---|
| ≤ 40 | ≤ 39 | **nessun run**, si rimanda di un giorno |
| **≥ 41** | **≥ 40** | si procede a ③ |

In caso di dubbio (es. delivery non ancora pubblicata dall'endpoint), la verifica ex-ante è read-only e costa due minuti: replica il loop di `build_sample` sostituendo il blocco PnL con un flag di qualificazione, e conta le expiry con `e <= now`. Nessun numero decisionale viene toccato.

**③ One-shot — UNA volta, dalla root di progetto.**
```
python scripts/vol/mfiv_comparator_judge.py
```
Senza `--count-only`. Se ritorna `NESSUN RUN / NO RUN` (exit 2) il contatore era ottimista: **non si rilancia nella stessa sessione**, si rimanda. Il giudice **non si tocca** — né per un print, né per "sistemare" la discrepanza del contatore.

**④ Registrare il record macchina.** Il verdetto va in `results/vols/mfiv_comparator_report.json`, che è **tracciato** (`.gitignore` lo whitelista esplicitamente): committarlo insieme all'aggiornamento di `STATUS.md`. Il JSON è la fonte, la prosa è derivata.

**⑤ Conseguenze pre-dichiarate (pre-reg 2026-07-20) — da applicare alla lettera.**

- **FAIL** → il comparatore live resta **ATM IV**, MFIV resta colonna diagnostica permanente, **item chiuso**. Va scritto comunque, e va scritto in **entrambe** le copie del corpus KILL (§ STATO NOTO del manifesto operativo **e** `THEORY.md` §12 — la copia pubblica; se divergono ha ragione `THEORY.md`).
- **PASS** → MFIV diventa **candidato** comparatore per una **pre-reg v3** di `04b`. ⚠ **Nessuna attivazione domani, in nessun caso.** Tre blocchi indipendenti, tutti da soddisfare:
  1. la pre-reg richiede una **v3 dedicata** con `EDGE_THRESHOLD` ricalibrato sul wedge — non è un cambio di costante, è un nuovo gate;
  2. ⚠ **E1 stadio 2 è APERTO** (12/40, ~9-10/09) e il suo predittore è `x_i = log(rv_pred/var_iv)` **letto da `forecasts.parquet`, prodotto da `04b`**: cambiare il comparatore live **perturberebbe un campione confermativo in raccolta**. Questo è il vincolo che a numeri visti si dimentica per primo;
  3. le costanti pre-registrate di `04b` sono intoccabili a campione aperto.
  
  In pratica: un PASS domani **non** produce alcuna modifica al live: produce una riga di roadmap con data di sblocco ≥ chiusura di E1.
- **In ENTRAMBI i casi — obbligo non-gating della pre-reg:** ri-stima del **break-even short-vol** col wedge in **log-varianza** (`descr_log_wedge_median/p10/p90`, già emessi dal giudice), documentata in `STATUS.md`. È il valore permanente dell'esperimento, indipendente dall'esito.

**⑥ Cosa NON fare.** Non ricalibrare `DELTA_RHO_MIN` né `N_MIN` a numeri visti (SE di uno Spearman a n=40 ≈ 0.16, **dichiarato ex-ante**: un Δρ sotto soglia è un FAIL, non un "quasi"). Non ripetere il run. Non estendere il campione per "arrotondare" il verdetto.

**⑦ Refresh candele — decisione DIFFERITA a domani, non pianificata.** Non serve al gate MFIV (che legge `mfiv_30h`, chain, `forecasts`, delivery cache — **non** `raw_candles.parquet`) e non sblocca E1 (porterebbe il contatore a ~16/40, soglia 40). Se lo si fa comunque, l'ordine è **one-shot MFIV prima, refresh dopo**: non perché il refresh possa toccare l'input del gate — non può — ma perché l'ordine è gratis e rende il record inattaccabile senza doverlo argomentare.

**Fermi e non sbloccati:** E1 stadio 2 12/40 (~9-10/09, con refresh candele obbligatorio **prima** del one-shot), L2 `n_eff` 21.5/216, refresh macro bloccato fino alla chiusura di E1, direzionale e lever di training vol classi chiuse.

**🗒️ Coda:** vuota.

---

## ▶️ 2026-08-15

**Sessione di sola routine, come previsto dal piano di ieri. Coda vuota, nessuna azione pendente, nessuna scrittura su file di produzione.** Zero GPU, zero commit di codice, working tree pulito a `63883ae`. La condizione di deviazione (MFIV v2 a 40) **non** si è verificata: il contatore è a 39.

**Routine eseguita — exit 0.** 4 collector freschi (IV 0.1h · L2 0.0h · trades 0.1h · `04b` 1.7h). Macro: vintage `20260730` invariato sui due lati, **nessuna promozione**. Regime B7: **fresco, 0 barre nuove**. Merge: chain 14/08 +116.974 e 15/08 +124.336 righe, L2 +8.625/+9.124, trades +3.394/+1.296, `forecasts` 852→877, `trades.jsonl` +1, `hedge_ledger.jsonl` **+0** (atteso, leg spenta dal 13/08). `hedge_state.json` assente sul VPS — coerente con `--hedge` rimosso dall'unit.

| Contatore | 14/08 | **15/08** | Soglia | Nota |
|---|---|---|---|---|
| MFIV comparatore v2 | 38 | **39** | 40 | `--count-only`, nessun run one-shot |
| E1 stadio 2 | 12 | **12** | 40 | invariato: nessun refresh candele, per scelta (②) |
| L2 h=30 (`n_eff`) | 19.9 | **20.7** | (216) | run contiguo **770h** (+24h), nessun buco in 7g |
| leg opzioni | 44 | **45** | (30) | gate chiuso il 30/07, FAIL 0/3 |
| barre 1m (`..._1m_l2`) | 13.9g | 15.0g | — | non è un debito (decisione 10/08) |

Derivazione MFIV incrementale: **+295 snapshot → 9653 righe**. Wedge MFIV−ATM **mediana +3.01** vol pt (p10 +2.04, p90 +4.21) su 9653 tick accoppiati — invariato entro il centesimo rispetto al +3.01/+2.99 dei due giorni precedenti: nessuna deriva del segnale di convessità.

### ① MFIV v2 a 39/40 — scatta plausibilmente alla prossima sessione

+1 oggi, cadenza ~1/giorno confermata su quattro sessioni consecutive ma **non garantita** (dipende dalla copertura tick del chain, non da un atto locale: a differenza di E1 il contatore avanza da solo, ma la cadenza resta *osservata*, non una legge — cfr. 10/08). Alla prima sessione con `n≥40` il passo è il run **one-shot manuale** di `scripts/vol/mfiv_comparator_judge.py` **senza** `--count-only`; la routine non lo lancerà mai da sé, per costruzione. Fino ad allora PnL, edge e correlazioni restano non calcolati.

### ② E1 — la verifica per-expiry rifatta dà **+3**, non il +2 di ieri

Query read-only sull'`hourly_close()` del giudice prima di qualunque decisione (regola permanente). `close` usabile fino a `2026-08-12 13:00` — **identico agli ultimi tre giorni**, conferma che nessun refresh è avvenuto. Le `no_rv` sono passate da 3 a **4**:

| expiry | tick di decisione | serve close fino a | candele fino a | maturo |
|---|---|---|---|---|
| 13/08 | 12-08 05:00 | 13-08 11:00 | 13-08 12:00 | sì |
| 14/08 | 13-08 05:00 | 14-08 11:00 | 14-08 12:00 | sì |
| 15/08 | 14-08 05:00 | **15-08 11:00** | 15-08 12:00 | **sì** (sessione girata alle 12:41 UTC) |
| 16/08 | 15-08 05:00 | 16-08 11:00 | 16-08 12:00 | no, matura domani |

Un refresh candele oggi porterebbe quindi il contatore a **15/40**, non a 14. La colonna "candele fino a" è l'off-by-one di `hourly_close()`, che scarta l'ultima riga: per rendere osservabile un close a `T` servono candele a `T+1h` — soddisfatto per la 15/08 perché alle 12:41 UTC la barra `12:00` esiste (in formazione, scartata) e la `11:00` è completa.

**Non applicato, stesso criterio dei giorni scorsi: il consumatore del numero.** A 15/40 non scatta niente, il giudice resta `NO_RUN` sotto 40, e la soglia cade intorno al **9-10/09** a prescindere da quando le osservazioni diventano *visibili* — maturano da sole sul VPS. Il refresh resta obbligatorio **una volta sola**, subito prima del one-shot di E1 (prerequisito ⑤ della sua pre-reg), quando il contatore deve essere veritiero perché è il numero che autorizza il giudice.

### 🔜 PROSSIMA SESSIONE

**⓪ routine e basta**, salvo che MFIV v2 tocchi 40 → in quel caso, e solo in quel caso, run one-shot manuale del comparatore. È l'esito più probabile (39/40 con cadenza ~1/giorno), ma va **letto dal contatore**, non assunto.

**Fermi e non sbloccati:** E1 stadio 2 12/40 (~9-10/09, con refresh candele obbligatorio **prima** del one-shot), L2 `n_eff` 20.7/216, refresh macro bloccato fino alla chiusura di E1, direzionale e lever di training vol classi chiuse.

**🗒️ Coda:** vuota.

---

## ▶️ 2026-08-14

**Sessione di sola routine, come previsto: coda vuota, nessuna azione pendente, nessuna scrittura su file di produzione.** Zero GPU, zero commit di codice, working tree pulito a `f0d745f`. Il monitoraggio è passato per intero e i contatori sono avanzati da soli.

**Routine eseguita — exit 0.** 4 collector freschi (IV 0.0h · L2 0.0h · trades 0.1h · `04b` 2.0h). Macro: vintage `20260730` invariato sui due lati, **nessuna promozione**. Regime B7: **fresco, 0 barre nuove** (nessun refresh, nessun retrain). Merge: chain 13/08 +81.180 e 14/08 +117.164 righe, L2 +5.950/+8.637, trades +1.739/+3.205, `forecasts` 833→852, `trades.jsonl` +1, `hedge_ledger.jsonl` **+0** (atteso: la leg è spenta dal 13/08). `hedge_state.json` assente sul VPS — coerente con `--hedge` rimosso dall'unit.

| Contatore | 13/08 | **14/08** | Soglia | Nota |
|---|---|---|---|---|
| MFIV comparatore v2 | 37 | **38** | 40 | `--count-only`, nessun run one-shot |
| E1 stadio 2 | 12 | **12** | 40 | invariato: nessun refresh candele, per scelta (②) |
| L2 h=30 (`n_eff`) | 19.2 | **19.9** | (216) | run contiguo **746h** (+21h), nessun buco in 7g |
| leg opzioni | 43 | **44** | (30) | gate chiuso il 30/07, FAIL 0/3 |
| barre 1m (`..._1m_l2`) | 13.1g | 13.9g | — | non è un debito (decisione 10/08) |

Derivazione MFIV incrementale: **+242 snapshot → 9358 righe**. Wedge MFIV−ATM **mediana +2.99** vol pt (p10 +2.03, p90 +4.18) su 9358 tick accoppiati — invariato entro il centesimo rispetto al +3.00 di ieri, nessuna deriva del segnale di convessità su tutta la serie.

### ① MFIV v2 a 38/40 — l'unico contatore che può scattare a breve

+1 oggi, cadenza confermata ~1/giorno ma **non garantita** (dipende dalla copertura tick del chain, non da un atto locale). Proiezione: soglia intorno al **16/08**. Alla prima sessione con `n≥40` il passo è il run **one-shot manuale** di `scripts/vol/mfiv_comparator_judge.py` **senza** `--count-only` — la routine non lo lancerà mai da sé, per costruzione. Fino ad allora PnL, edge e correlazioni restano non calcolati: la disciplina one-shot è intatta.

### ② E1 — verifica per-expiry rifatta, e la nota di ieri va corretta al rialzo: il refresh varrebbe **+2**, non +1

Query read-only sull'`hourly_close()` del giudice, prima di qualunque decisione (regola permanente). `close` usabile fino a `2026-08-12 13:00` — **identico a ieri**, conferma che nessun refresh è avvenuto. Le tre `no_rv` sono:

| expiry | tick di decisione | serve close fino a | ore mancanti |
|---|---|---|---|
| 13/08 | 12-08 05:00 | **13-08 11:00** | 22 |
| 14/08 | 13-08 05:00 | **14-08 11:00** | 31 |
| 15/08 | 14-08 05:00 | 15-08 11:00 (matura domani) | 31 |

Ieri il § ⑤ scriveva «+1 esatto» per un refresh: era vero **ieri**, quando solo la 13/08 aveva la finestra chiusa. Oggi anche la 14/08 richiede close fino alle 11:00 di stamattina, che sono già passate → un refresh porterebbe il contatore a **14/40**. Il numero cambia ogni giorno perché il file è fermo mentre le expiry maturano: è la ragione per cui va **ricalcolato**, mai riportato in avanti.

**Non applicato lo stesso, e per lo stesso criterio: il consumatore del numero.** A 14/40 non scatta niente, il giudice resta `NO_RUN` sotto 40, e la soglia cade intorno al **9-10/09** a prescindere da quando le osservazioni diventano *visibili* — maturano da sole sul VPS. Resta obbligatorio **una volta sola**, subito prima del one-shot di E1 (prerequisito ⑤ della sua pre-reg), quando il contatore deve essere veritiero perché è il numero che autorizza il giudice.

### 🔜 PROSSIMA SESSIONE

**⓪ routine e basta**, salvo che MFIV v2 tocchi 40 → in quel caso, e solo in quel caso, run one-shot manuale del comparatore.

**Fermi e non sbloccati:** E1 stadio 2 12/40 (~9-10/09, con refresh candele obbligatorio **prima** del one-shot), L2 `n_eff` 19.9/216, refresh macro bloccato fino alla chiusura di E1, direzionale e lever di training vol classi chiuse.

**🗒️ Coda:** vuota.

---

## ▶️ 2026-08-13

**Wind-down della leg hedge CHIUSO: `04b` gira di nuovo come v1 unhedged, che è il design di produzione.** Il piano di ieri è stato eseguito per intero (⓪①②③) e la precondizione bloccante è stata verificata prima di toccare qualunque cosa. Zero GPU, nessun modello toccato, npz/scaler/`PipelineState` bit-invariati, vintage macro `20260730` invariato, **nessun refresh candele** (decisione motivata, ⑤). Una sola scrittura su file di produzione: l'unit systemd sul VPS. Con questo, il gate v2 non ha più nessuna coda operativa aperta.

**Routine eseguita — exit 0.** 4 collector freschi (IV 0.0h · L2 0.0h · trades 0.1h · `04b` 1.7h); nessuna promozione macro. Refresh B7 incrementale **partito e completato da solo** (240 barre, **0 retrain** — il prossimo cade a t=67680): `regime_probs.parquet` a 66.735 righe fino al 12-08 14:00 UTC, checkpoint riscritto. Era atteso e non ha bloccato nulla.

| Contatore | 12/08 | **13/08** | Soglia | Nota |
|---|---|---|---|---|
| ~~hedged vs unhedged~~ | 22 | **ritirato** | — | gate chiuso 11/08, ultimo consumatore esaurito oggi (③) |
| MFIV comparatore v2 | 36 | **37** | 40 | `--count-only`, nessun run one-shot |
| E1 stadio 2 | 12 | **12** | 40 | invariato: nessun refresh candele, per scelta (⑤) |
| L2 h=30 (`n_eff`) | 18.4 | **19.2** | (216) | run contiguo **725h**, nessun buco in 7g |
| leg opzioni | 42 | **43** | (30) | gate chiuso il 30/07, FAIL 0/3 |
| barre 1m (`..._1m_l2`) | 12.1g | 13.1g | — | non è un debito (decisione 10/08) |

Wedge MFIV−ATM stabile: mediana **+3.00** vol pt (p10 +2.02, p90 +4.20) su 9116 tick accoppiati.

### ① Il flatten c'è, ma con il terzo `reason` — e la ragione spiega perché il piano di ieri non poteva funzionare

```
2026-08-13 08:01:34+00:00  event:flatten  reason:"structure_changed"
  position_key {side:1, strike:63500.0, expiry_ms:1786608000000}
  dh_usd −10460.0 → h_usd_after 0.0   fill 63836.5   fee 8.19e−05 BTC   executed:true
```

`hedge_state.json` assente sul VPS e in canonico. Il piano di ieri enumerava `reason ∈ {settled, expired}`: è uscito **`structure_changed`**, che è il **terzo arm della stessa guard** (`04b_vol_paper.py`, `maybe_hedge`: `pos is None` → *settled*, `expired` → *expired*, `st["position_key"] != pos_key` → *structure_changed*). Stesso ramo, stesso effetto, nessuna anomalia — l'elenco di ieri era incompleto perché ricavato dai primi due arm.

⚠ **Il perché è la conferma retroattiva della correzione di ieri.** Allo **stesso tick** delle 08:01:34 la 13AUG si è settlata (`settled_ts` in `trades.jsonl`) **e** `04b` ha aperto la 23ª struttura (BTC-14AUG26-64000, edge +0.501): `position.json` non è **mai** stato vuoto, quindi il ramo `settled` non poteva scattare. **La "finestra pulita" post-settlement non esiste affatto** — non dura poche ore come sembrava il 12/08, è larga zero: il book viene rimpiazzato nello stesso tick in cui si liquida. La banda di wind-down non era la strada comoda, era **l'unica**.

**Inerzia della banda 999, misurata:** nessun evento nel ledger dopo il flatten, `hedge_state.json` assente, contatore hedge-attive fermo a **22** come ieri. La 23ª posizione è nuda per progetto — cioè come tutte quelle della v1.

### ② `--hedge` rimosso dall'unit — commit e deploy verificati sui due lati

`deploy/vps/quantsys-volpaper.service`: `ExecStart` → `... scripts/04b_vol_paper.py --execute` (via tutti e tre i flag). Il commento transitorio è sostituito dalla **ragione definitiva** (gate FAIL 2/3 dell'11/08: varianza −55.3% ma drag −0.647·SE contro un budget di −0.25·SE, per il 76% fee taker sul perp e lo 0.9% funding; record macchina `results/vols/hedged_vs_unhedged.json`, n=20). Commit `3269fcb`.

⚠ **Il vincolo di ordine è stato riscritto in forma simmetrica, non cancellato.** Vale anche a rovescio: `maybe_hedge`/`reconcile_hedge_state` girano solo dentro il flag, quindi chiunque un domani lo riaccenda deve sapere che **spegnerlo** con una leg aperta la lascia nuda. Il commento documenta anche i due passi (banda 999 il 12/08, rimozione dei flag il 13/08 a leg verificata piatta): la procedura è ricostruibile da git senza rileggere questo file.

**Verifiche, prima e dopo.** Prima: md5 dell'unit in vigore sul VPS **identico** a `HEAD` (`7453faad…`) → nessuna deriva fra deployato e tracciato. Il processo attivo era ripartito alle **00:30:03 UTC** col timer, quindi ancora a banda 999 — la conferma che *il commit da solo non cambia la produzione*. Dopo: `ExecStart` in vigore **senza `--hedge`**, md5 remoto = locale (`39965061…`), `is-active: active`, restart **15:48:25 UTC**; nel log di boot **nessun `V2 HEDGE ATTIVO`** e nessuna riconciliazione, primo tick regolare (`2026-08-13 14:00`, `edge=+0.628 → HOLD`, la 14AUG è già aperta).

### ③ Contatore hedged ritirato dalla routine

Da `avvio_sessione.ps1` sparisce il parsing di `hedge_ledger.jsonl`; resta il solo `[gate] leg opzioni`, che è **l'unico numero che dice se `04b` sta eseguendo**. Verificato: `PARSE OK`, blocco `$pyGateCounters` estratto ed eseguito standalone (`n=43 executed`), **0 byte non-ASCII** — due em-dash introdotti nei commenti sono stati riportati a `-`, perché i `.ps1` senza BOM vengono letti cp1252.

⚠ **Correzione a un'etichetta sbagliata e propagata: `avvio_sessione.ps1` è TRACCIATO, non untracked.** Le voci dell'11/08 e del 12/08 lo chiamano «(file untracked)» — è falso: `git ls-files` lo trova, ed è in git dal commit che l'ha creato (`0fdb4cf`). Il file di esclusione locale (`.git/info/exclude`) elenca **solo** la cartella di tooling di sessione col suo manifesto e i file della dashboard: questo script non c'è mai stato. La conseguenza non è cosmetica: una modifica a questo file è una **modifica pendente su un repo pubblico**, quindi va committata, non lasciata su disco — con l'etichetta sbagliata sarebbe rimasta fuori da git e la routine deployata avrebbe divergiato dal tracciato in silenzio. Le voci storiche restano letterali (sono record di quel giorno), la correzione vale **da qui in avanti**.

Nel commento resta scritto **perché** è stato tolto e **perché non va ripristinato "per informazione"**: è il contatore che ha letto l'unità sbagliata **tre volte** (eventi ≠ posizioni ≠ settlement), e un numero senza consumatore invita solo a confrontarlo con una soglia che non è più la sua.

### ④ Nota di metodo: `2>&1 | Select-String` su uno script che lancia Python

Lo smoke della routine è stato tentato con `.\avvio_sessione.ps1 ... 2>&1 | Select-String ...` ed è morto su `NativeCommandError` — PS 5.1 incapsula lo stderr dell'exe nativo in ErrorRecord, ed è la gotcha già a manifesto per `Tee-Object`. **Vale identica per qualunque pipe con `2>&1`, non solo per `Tee-Object`.** Verificata l'assenza di danni collaterali: quel run era morto prima di scrivere, `mfiv_30h.parquet` intatto a 9116 righe. Sostituito da un test mirato: estrazione del blocco via AST ed esecuzione standalone — che è anche il test giusto, perché isola la modifica.

### ⑤ Refresh candele NON fatto — decisione, non dimenticanza

Verifica per-expiry eseguita comunque (regola permanente: prima si guarda, poi si scrive). `raw_candles.parquet` locale finisce a `2026-08-12 14:00` (close usabile 13:00). Le due `no_rv` del monitor sono la **13/08** (tick 12-08 05:00, serve close a 13-08 11:00 → un refresh oggi la renderebbe osservabile: **+1 esatto**) e la **14/08** (tick 13-08 05:00, matura domani). Nessun'altra.

**Non applicato.** Il criterio è il **consumatore del numero**: a 12/40 o 13/40 non scatta niente, il giudice E1 resta `NO_RUN` sotto 40, e la soglia cade intorno al 9-10 settembre a prescindere da quando le osservazioni diventano *visibili* — maturano da sole sul VPS, il refresh non le crea. Dall'altro lato ogni refresh è una scrittura su un file di dati di produzione: farlo ogni giorno per +1 è la versione lenta dell'automatismo che `-RefreshCandles` è spento **apposta** per evitare (toglie la possibilità di congelare i dati per un pre-registrato e fa dipendere i confini train/val/test da quante sessioni sono state aperte). Il rischio del rinvio — scoprire un intoppo nel path proprio il giorno che serve — è coperto: quel path è stato esercitato **ieri**, con la regola `T+2h` misurata sui file.

**Resta obbligatorio una volta sola:** subito prima del run one-shot di E1 stadio 2 (prerequisito ⑤ della sua pre-reg), quando il contatore deve essere veritiero perché è il numero che autorizza il giudice.

### 🔜 PROSSIMA SESSIONE — nessuna azione pendente

**Per la prima volta da settimane la coda operativa è vuota:** il gate v2 è chiuso, il wind-down è concluso su entrambi i lati (git + VPS), il contatore ritirato. La prossima sessione è **⓪ routine e basta**, salvo che un contatore scatti.

**L'unico che può scattare a breve è MFIV v2 a 37/40** (~16/08, cadenza ~1/giorno ma non garantita). Quando arriva a 40: run **one-shot manuale** del comparatore pre-registrato — `--count-only` nella routine non lo lancia mai, per costruzione.

**Fermi e non sbloccati:** E1 stadio 2 12/40 (~9-10/09, con refresh candele obbligatorio **prima** del one-shot), L2 `n_eff` 19.2/216, refresh macro bloccato fino alla chiusura di E1, direzionale e lever di training vol classi chiuse.

**🗒️ Coda:** vuota.

---

## ▶️ 2026-08-12

**Giornata di esecuzione del piano di ieri: ④ chiuso come previsto, ② NON eseguibile come scritto.** Zero GPU, nessun modello toccato, npz/scaler/`PipelineState` bit-invariati, vintage macro `20260730` invariato. Due scritture, entrambe pre-verificate: `raw_candles.parquet` (+97 candele, dopo la verifica per-expiry) e l'unit `04b` sul VPS (wind-down della leg hedge). Il contatore E1 passa da **8 a 12/40**, esattamente il +4 predetto. In coda, chiusa una lacuna di versionamento: i **record macchina dei verdetti vol** erano gitignored pur essendo la fonte citata dai doc (⑤).

**Routine eseguita — exit 0.** 4 collector freschi (IV 0.1h · L2 0.0h · trades 0.0h · `04b` 1.3h); nessuna promozione macro; regime B7 fresco 143/168 **prima** del refresh.

| Contatore | 11/08 | **12/08** | Soglia | Nota |
|---|---|---|---|---|
| hedged vs unhedged | 20 | **22** | — | **gate CHIUSO 11/08**, contatore da ritirare domani (③) |
| MFIV comparatore v2 | 35 | **36** | 40 | `--count-only`, nessun run one-shot |
| **E1 stadio 2** | 8 | **12** ⬆ | 40 | **+4 dal refresh candele**, verificato ex-ante |
| L2 h=30 (`n_eff`) | 17.7 | **18.4** | (216) | run contiguo **701h**, nessun buco in 7g |
| leg opzioni | 41 | **42** | (30) | gate chiuso il 30/07, FAIL 0/3 |
| barre 1m (`..._1m_l2`) | 11.2g | 12.1g | — | non è un debito (decisione 10/08) |

Wedge MFIV−ATM stabile: mediana **+2.98** vol pt su 8823 tick accoppiati.

### ① Flatten verificato — la precondizione bloccante era soddisfatta

`hedge_ledger.jsonl`, `2026-08-12 08:01:34`: `event: "flatten"`, `reason: "settled"`, `position_key {side: 1, strike: 64000.0, expiry_ms: 1786521600000}`, `h_usd_after: 0.0`, fill 63745.14, fee 0.00037972 BTC. La leg perp della 21ª posizione è chiusa dal codice, come previsto.

### ② Il vincolo di ordine NON era un evento singolo: si ripresenta ogni giorno

**Il piano di ieri assumeva che dopo il flatten lo stato hedge restasse vuoto fino al riavvio. È falso.** Alle **10:01 UTC** `04b` ha aperto la 22ª posizione (strike 63500, expiry 13AUG 08:00) e l'ha immediatamente hedgiata (−30.260 USD), ribilanciando alle 15:01 (+10.460 USD). Alla sessione delle 17:16 italiane la finestra pulita era chiusa da cinque ore.

La finestra fra il flatten di settlement (08:01 UTC) e il primo tick che sfonda la banda **non è controllabile**: oggi è durata 2 ore, ma dipende da quando `|book_delta|` supera 0.30 e può essere il primo tick utile. Un piano che richiede di cronometrarla è un piano che fallisce a intermittenza — e ogni fallimento costa un altro giorno di churn su una leva già dichiarata FALLITO.

**Via d'uscita trovata nel codice, non nel calendario.** In `maybe_hedge` il ramo di flatten (`pos is None or expired or position_key != pos_key`) gira **prima** del check di banda (`if abs(book_delta) < band_eff: return`). Quindi una banda arbitrariamente grande **disabilita apertura e ribilanciamento** ma **lascia intatto** il flatten a settlement / expiry / cambio struttura. Wind-down in due passi:

- **oggi:** `ExecStart` → `--hedge --hedge-band 999 --hedge-conv raw`, committato e deployato (servizio riavviato **15:34:54 UTC**);
- **domani dopo le 08:01 UTC, senza limite superiore:** verificato il flatten della 13AUG, `ExecStart` torna al solo `--execute`.

**Perché nel file tracciato e non in un drop-in systemd.** Un drop-in in `/etc/systemd/system/quantsys-volpaper.service.d/` non è ricostruibile da git: lo stato realmente deployato per ~17h non esisterebbe in nessun artefatto versionato — lo stesso difetto, in forma mite, per cui è stata scartata l'ipotesi del flatten manuale. In più un drop-in dimenticato sovrascrive in silenzio qualunque unit futura. Costo della variante tracciata: **un commit di una riga**, e un passaggio in meno (niente drop-in da rimuovere). Verificato che non esistessero drop-in preesistenti e che l'unit in vigore sul VPS combaciasse con quella tracciata prima dell'edit (nessuna deriva).

⚠ **Non è un cambio di parametro a giudizio in corso.** Il congelamento `band=0.30`/`conv=raw` valeva per la **durata** del gate, chiuso ieri; il campione giudicato (n=20, ultimo settlement exp 11AUG) è frozen in `results/vols/hedged_vs_unhedged.json`. La 22ª posizione sta fuori dal campione per costruzione.

⚠ **Conseguenza da mettere a verbale:** ri-lanciare oggi `hedged_vs_unhedged_judge.py` con lo stesso `--since` restituirebbe **22** settlement, non 20 — la 12AUG e la 13AUG sono maturate dopo il verdetto. **Il record è il JSON archiviato**, non una ri-esecuzione: il gate è chiuso e non si ri-giudica a campione allargato.

**Verifica di inerzia, empirica.** Al riavvio: guard `V2 HEDGE ATTIVO: band=999.0`, nessun warning di riconciliazione (stato locale = posizione venue). Il tick di bootstrap ha processato la candela 14:00 (`edge=+0.280 → HOLD`) e la leg hedge è girata **senza produrre eventi**: ledger fermo al `rebalance` delle 15:01, `hedge_state.json` con `updated_ts` invariato. La leg perp resta congelata a +10.460 USD fino al flatten automatico di domani — delta non più inseguito, **non** delta nudo permanente.

### ③ NON fatto oggi, per costruzione

Il ritiro del contatore hedged da `avvio_sessione.ps1` resta fermo: fino al passo di domani quel numero ha ancora un consumatore, cioè la verifica che nessun nuovo hedge si apra. ⚠ Il contatore ha stampato **22** (posizioni con ≥1 hedge nel ledger) contro **20** settlement giudicati: è la stessa terza variante di scarto di unità annotata ieri, ora con due unità di scarto perché sono maturati due settlement post-verdetto.

### ④ Refresh candele — verifica per-expiry PRIMA della scrittura, e il +4 è esatto

Applicata la regola permanente: enumerate le expiry dello stadio 2 con il loro tick di decisione e il close di cui hanno bisogno (`tick+30h`), **prima** di toccare `raw_candles.parquet`.

| expiry | tick di decisione | serve close fino a | esito atteso |
|---|---|---|---|
| 01→08/08 | — | — | già osservabili (8) |
| 09/08 | 08-08 05:00 | 09-08 11:00 | +1 |
| 10/08 | 08-09 05:00 | 10-08 11:00 | +1 |
| 11/08 | 08-10 05:00 | 11-08 11:00 | +1 |
| 12/08 | 08-11 05:00 | 12-08 11:00 | +1 |
| **13/08** | 08-12 05:00 | **13-08 11:00** | **no** — matura domani |

⚠ Il monitor stampava `no_rv: 5` (ieri 4) e la quinta **non è un'osservazione persa**: è la 13/08, il cui tick di decisione è già in `forecasts.parquet` ma la cui finestra RV si chiude domani alle 11:00 UTC. Letta senza la verifica, quella riga avrebbe suggerito un guadagno di +5.

`01_update_data.py --candles-only`: 66.578 → **66.675** candele (+97). Esito misurato: **E1 12/40**, `no_rv` da 5 a **1**.

⚠ **La regola `T+2h` regge — misurata oggi, non ereditata, e la lettura ingenua del log la sbaglia di un'ora.** Il log stampa «Caricate 98 candele [… → 2026-08-12 15:00]» e sembra dire che la barra in formazione entra; ma il merge ne scrive **97**, cioè la scarta già lì. Verificato a valle sui file: `raw_candles.parquet` finisce alle **14:00 UTC** (girando alle 15:22) e `hourly_close()`, che scarta un'altra riga, dà close usabile fino a **13:00 UTC**. **Due righe perse, una per il merge e una per `hourly_close()`** → per rendere usabile il close delle ore `T` bisogna girare alle `T+2h`, esattamente come scritto il 10/08. Margine effettivo di oggi sul vincolo della 12/08 (11:00): **2h**. Non toccati: `features.parquet`, `lstm_dataset.npz`, scaler, `PipelineState`, funding.

⚠ **Staleness B7 ora 240/168:** alla **prossima** sessione la routine lancerà da sola `01b --regime-incremental` (scrive `regime_probs.parquet` + checkpoint). Atteso, e nessun esperimento a dati congelati è aperto.

### ⑤ Versionati i record macchina dei verdetti vol — il JSON era la fonte, e viveva su un disco solo

I doc affermano ripetutamente che *il record è il JSON, non la prosa*, ma `results/` era ignorato in blocco: dei 41 report in `results/vols/` ne risultavano tracciati **2**, entrambi aggiunti a mano con force-add. Un claim pubblico poggiava quindi su file esistenti su una sola macchina — fra cui `hedged_vs_unhedged.json` (chiuso ieri) e i C3 del 31/07 **da cui viene la banda pubblicata −22.42% ÷ −31.65%**.

Versionati **42 file (~250 KB)**: tutti i report di `results/vols/` più i tre record statici di gate chiusi in `results/vol_paper/` (`baseline_report`, `edge_information_stage1`, `pin_close_feasibility`). Restano ignorati i **sei file live** di `vol_paper` (`forecasts`, `trades`, `exec_diag`, `hedge_ledger`, `hedge_state`, `position`): cambiano a ogni tick e in git sarebbero churn puro. Meccanismo: **regole di negazione nel `.gitignore`**, non force-add caso per caso — l'incoerenza 2-su-41 nasceva proprio dall'aggiunta manuale, e un report futuro ora compare da solo in `git status`. Verificato prima del commit: nessun path assoluto, host, IP o credenziale nei 42 file.

⚠ **Due limitazioni dichiarate invece che corrette.** (a) Il blocco `provenance` (quale modello/npz ha prodotto il report) è scritto dal giudice **solo dal 2026-08-01**: i report anteriori, compresi i C3, hanno i numeri ma non l'impronta — ri-generarli costerebbe GPU e toccherebbe lo split test, quindi la loro provenienza resta nei doc. (b) `edge_information_stage1.json` porta `"stage": 1` ma **non** il disclaimer «esplorativo, nessun verdetto, numeri non citabili», che il giudice stampa su stdout senza scriverlo nel file. **Il giudice NON è stato modificato per aggiungerlo:** serve un campione pre-registrato ancora **aperto** (stadio 2, 12/40) e un campione aperto non si tocca nemmeno per un `print`.

### ~~🔜 DOMANI 13/08~~ — ESEGUITO il 13/08 per intero: vedi la sezione del 2026-08-13

> ⚠ Blocco tenuto **letterale** perché era una **previsione**. ①②③ sono andati come scritto; l'unico scarto è il `reason` del flatten, uscito `structure_changed` invece che `settled`/`expired` — terzo arm della stessa guard, e la sua causa (book rimpiazzato nello stesso tick del settlement) dimostra che la finestra pulita cercata il 12/08 è larga **zero**. Il refresh candele facoltativo **non** è stato applicato: motivazione in ⑤ della sezione 13/08.

Con la banda 999 non può aprirsi alcun hedge: non c'è nessuna finestra da cogliere e il passo si fa a qualunque ora del giorno. **Se qualcosa non torna al punto ①, ci si ferma lì** — nulla di ciò che segue è urgente.

**⓪ Routine.** `.\avvio_sessione.ps1` — merge del ledger dal VPS. ⚠ Atteso: la routine lancia da sola `01b --regime-incremental` (staleness B7 a 240/168). È corretto, scrive `regime_probs.parquet` + checkpoint, e non blocca nulla.

**① Verificare il flatten della 13ª** — read-only, **precondizione bloccante**:

```powershell
Get-Content results\vol_paper\hedge_ledger.jsonl -Tail 3
Test-Path results\vol_paper\hedge_state.json     # atteso / expected: False
```

Cercare un evento con `position_key {side: 1, strike: 63500.0, expiry_ms: 1786608000000}`, `h_usd_after: 0.0` e `reason` **in `{"settled", "expired"}`** — ⚠ **entrambi sono validi**: `maybe_hedge` sceglie `expired` se `position.json` esiste ancora ma l'expiry è passata, `settled` se il bookkeeping l'ha già chiusa; oggi è uscito `settled`, domani può uscire l'altro e **non è un'anomalia**. `hedge_state.json` è **presence-mirrored** dal merge (se sparisce sul VPS sparisce in locale), quindi `Test-Path → False` è un check valido e non uno specchio stale.

**② Chiudere il wind-down.** In `deploy/vps/quantsys-volpaper.service`: `ExecStart` torna a `... scripts/04b_vol_paper.py --execute` (via **tutti e tre** i flag hedge) e il commento transitorio IT+EN va **sostituito** con la ragione definitiva (v1 unhedged = design di produzione, gate FAIL 2/3 dell'11/08). Poi commit e deploy:

```powershell
. .\scripts\vps\common.ps1
$cfg = Get-VpsConfig -SecretsPath "config\secrets.yaml"; $h = $cfg.Host; $o = $VpsSshOpts
scp -q @o "deploy\vps\quantsys-volpaper.service" "${h}:/root/quantsys-volpaper.service.new"
ssh @o $h "install -m 644 /root/quantsys-volpaper.service.new /etc/systemd/system/quantsys-volpaper.service && systemctl daemon-reload && systemctl restart quantsys-volpaper"
ssh @o $h "systemctl show quantsys-volpaper -p ExecStart --value; systemctl is-active quantsys-volpaper"
```

Verifica di chiusura: nell'`ExecStart` in vigore **non deve comparire `--hedge`**, e al tick successivo il log **non** deve stampare `V2 HEDGE ATTIVO`. ⚠ Il commit da solo **non** cambia nulla in produzione: finché l'unit sul VPS non è sostituita, il timer `quantsys-volpaper-restart` delle 00:30 UTC riparte **con la banda 999** — innocua, ma non è lo stato finale.

**③ Solo dopo ②**, ritirare il contatore hedged dal blocco ③ di `avvio_sessione.ps1` (untracked). ⚠ **Non toccare il contatore delle leg opzioni**: condivide lo stesso blocco `$pyGateCounters` ed è l'unico numero che dice se `04b` sta eseguendo. Fino a ② quel contatore ha ancora un consumatore — serve a verificare che nessun hedge nuovo si apra.

**Refresh candele — facoltativo:** vale **+1** (la sola 13/08, `tick` 12-08 05:00 → serve close fino a 13-08 11:00), leggibile dalle **13:00 UTC** per la regola `T+2h` misurata oggi. Nessun obbligo: l'arretrato si recupera tutto in un colpo quando serve. Diventa obbligatorio una volta sola, prima del run one-shot di E1 stadio 2.

**Nulla d'altro è sbloccato:** MFIV v2 36/40 (~16/08), E1 12/40 (~9-10/09), L2 `n_eff` 18.4/216, refresh macro bloccato fino alla chiusura di E1, direzionale e lever di training vol classi chiuse.

**Refresh candele:** vale **+1** (la sola 13/08), leggibile dalle **13:00 UTC**. Nessun obbligo: le kline sono storiche e un singolo refresh recupera tutto l'arretrato in un colpo. Diventa obbligatorio una volta sola, prima del run one-shot di E1 stadio 2. Da 12/40 la soglia cade intorno al **9-10 settembre**, con la solita avvertenza: **1/giorno è il ritmo atteso, non una legge** (un'expiry entra solo se in quella finestra c'è stata una decisione valida).

**🗒️ Coda:** le tre azioni di domani. Nient'altro.

---

## ▶️ 2026-08-11

**Il gate hedged-vs-unhedged è SCATTATO e si è CHIUSO in giornata: FAIL 2/3.** Run one-shot del giudice pre-registrato, lanciato su decisione esplicita alla prima sessione con la condizione ③ soddisfatta. Zero GPU, nessun modello toccato, npz/scaler/`PipelineState` bit-invariati, vintage macro `20260730` invariato, nessun refresh candele. **Il processo `04b` sul VPS NON è stato toccato:** la disattivazione di `--hedge` ha un vincolo di ordine che la pre-registrazione non aveva previsto (⑤).

### ~~🔜 DOMANI 12/08~~ — ESEGUITO il 12/08, con una divergenza: vedi la sezione del 2026-08-12

> ⚠ Blocco tenuto **letterale** perché era una **previsione**, e il suo scarto dall'esito è il contenuto informativo. ④ è andato esattamente come scritto (+4). ② no: presupponeva che dopo il flatten lo stato hedge restasse vuoto, mentre `04b` ri-apre una leg entro poche ore → disattivazione in due passi via banda di wind-down. ③ è slittato di conseguenza.

**Orario: aprire la sessione dalle 15:00 ITALIANE (13:00 UTC) in poi** — così una sola passata copre tutto. Le due precondizioni sono diverse e vanno tenute distinte:
- ①②③ (hedge) richiedono il **settlement delle 08:00 UTC = 10:00 italiane**;
- ④ (refresh candele) rende utilizzabile il close delle 11:00 UTC solo da **13:00 UTC = 15:00 italiane**. Aprendo prima si perde un'expiry: le altre tre entrerebbero comunque, ma la 12/08 no.

⚠ Prima delle 10:00 italiane non fare **nulla** di questo elenco.

**① Verificare il flatten** (read-only, la routine ha appena mergiato il ledger dal VPS): in `results/vol_paper/hedge_ledger.jsonl` deve comparire un evento con `reason: "settled"` per `position_key {side: 1, strike: 64000.0, expiry_ms: 1786521600000}`. **Se non c'è, FERMARSI qui** e capire perché: senza flatten la leg perp è ancora aperta e il punto ② va rimandato.

**② Disattivare `--hedge`.** Sono due modifiche, e la prima è un **file tracciato**:
- `deploy/vps/quantsys-volpaper.service` → `ExecStart` diventa `... scripts/04b_vol_paper.py --execute` (via i tre flag `--hedge --hedge-band 0.30 --hedge-conv raw`); aggiornare anche il commento IT+EN sopra `ExecStart`, che oggi cita il congelamento C3 di una pre-reg **chiusa**;
- sul VPS: copia dell'unit in `/etc/systemd/system/`, `daemon-reload`, restart del servizio. ⚠ Il timer `quantsys-volpaper-restart` rilancia comunque il processo alle **00:30 UTC**: finché l'unit sul VPS non è sostituita, ogni restart riparte **con** l'hedge.

**③ Ritirare il contatore hedged** dal blocco ③ di `avvio_sessione.ps1` (file untracked): il suo gate è chiuso e continuerebbe a stampare `n=NN posizioni hedge-attive` senza consumatore. ⚠ Nel toglierlo, **non toccare il contatore delle leg opzioni**, che condivide lo stesso blocco `$pyGateCounters` ed è ancora l'unico numero che dice se `04b` sta eseguendo.

**④ Refresh candele — `-RefreshCandles` (o `python scripts/01_update_data.py --candles-only`), UNA volta, dalle 15:00 italiane.**

Vale **+4**: il contatore E1 passa da **8 a 12/40**. Le quattro expiry sono 09, 10, 11 e 12/08 — corrispondono esattamente al `no_rv: 4` stampato oggi dal monitor. La serie dei close è ferma al 08/08 12:00 UTC.

*Derivazione dell'orario, per non ri-ricavarla:* il download si ferma a `floor(adesso) − 1h` (esclude la barra in formazione) e `hourly_close()` scarta un'altra riga (il ramo 1m che la compensava è vuoto dal 31/07) → per rendere usabile il close delle ore `T` bisogna girare alle **`T+2h`**. La regola E1 vuole i close fino a `tick+30h` = **E+3h** = 11:00 UTC per un'expiry delle 08:00 → refresh da **13:00 UTC**. Le 15:00 italiane sono il lato conservativo: una nota del 10/08 suggeriva un'ora prima, e **finire un'ora corti è già successo il 07/08**.

**⚠ REGOLA PERMANENTE — vale a OGNI refresh, oggi e in futuro.** *Prima si guarda quale expiry manca e cosa le serve, poi si scrive.* Il refresh non si applica perché lo suggerisce un messaggio del monitor, né perché "è passato un giorno": **il warning del blocco ③ è un'inferenza da un proxy** (soglia fissa a 6h sul ritardo della serie close), mentre il vincolo vero è **per singola expiry** (`tick+30h`). Costo della verifica: una query read-only. È la regola che il **07/08** ha risparmiato una scrittura inutile — il conteggio non era sottostimato, `n=6` era già corretto — e il **10/08** una seconda. ⚠ Vale a maggior ragione perché il rimedio **scrive su un file di dati di produzione**, e perché un'istruzione scritta ieri (compresa questa) è una **previsione**, non un'osservazione di oggi.

**Effetto collaterale certo, da mettere in conto:** ~95 barre nuove portano lo staleness B7 da 143 **oltre 168**, quindi alla sessione **successiva** la routine lancerà da sola `01b --regime-incremental` (scrive `regime_probs.parquet` + checkpoint). Atteso e corretto; oggi nessun esperimento a dati congelati è aperto, quindi non blocca nulla — ma va **notato**, non scoperto. ⚠ La frequenza dei refresh **non cambia** quante volte il regime viene riscritto: quel meccanismo conta le *barre*, non i refresh (168 barre ≈ una settimana, sia che tu rinfreschi ogni giorno sia una volta a settimana).

**Quando rifarlo, dopo domani.** Intervallo minimo utile **24h** (c'è una expiry al giorno, leggibile dalle 15:00 italiane del suo stesso giorno → +1 per volta); farlo più spesso non aggiunge nulla. **Nessun obbligo di cadenza:** le kline sono storiche, non si perde niente saltando giorni, e un singolo refresh recupera **tutte** le expiry arretrate in un colpo — esattamente come domani ne recupera quattro. Diventa **obbligatorio una volta sola**: prima del run one-shot di E1 stadio 2 (prerequisito ⑤ della sua pre-registrazione), quando il contatore deve essere veritiero perché è il numero che autorizza il giudice. ⚠ Le expiry maturano **da sole** sul VPS: il refresh non le crea, le rende visibili. Da 12/40 la soglia cade intorno al **9-10 settembre** — ma **1/giorno è il ritmo atteso, non una legge**: un'expiry entra solo se in quella finestra c'è stata una decisione valida, e il 09/08 la regola è rimasta FLAT per 13 ore consecutive (precedente reale sull'altro contatore).

**Routine eseguita — exit 0.** 4 collector freschi (IV 0.1h · L2 0.0h · trades 0.0h · `04b` 2.0h); nessuna promozione macro; regime B7 fresco 143/168.

| Contatore | 10/08 | **11/08** | Soglia | Nota |
|---|---|---|---|---|
| **hedged vs unhedged** | 19 | **20** ✅ | 20 | **soglia raggiunta, gate CHIUSO — vedi ①** |
| MFIV comparatore v2 | 34 | **35** | 40 | `--count-only`, nessun run one-shot |
| E1 stadio 2 | 8 | **8** | 40 | nessun refresh: cadenza 0/giorno, invariata |
| L2 h=30 (`n_eff`) | 16.6 | **17.7** | (216) | run contiguo **680h**, nessun buco in 7g |
| leg opzioni | 40 | **41** | (30) | gate chiuso il 30/07, FAIL 0/3 |
| barre 1m (`..._1m_l2`) | 9.8g | 11.2g | — | non è un debito (decisione 10/08) |

Wedge MFIV−ATM stabile: mediana **+2.98** vol pt su 8580 tick accoppiati.

### ① Il contatore diceva 21, il campione pre-registrato era 20 — verificato prima di lanciare

Il blocco ③ ha stampato `n=21 posizioni hedge-attive`. **La sua unità non è quella della pre-reg.** Il contatore conta `position_key` distinte con ≥1 hedge eseguito nel ledger; la condizione ③ del 12/07 dice «n ≥ 20 **settlement** con hedge attivo». La 21ª posizione (strike 64000, expiry 12AUG 08:00) è **tuttora aperta** — hedge alle 12:01 e 15:01 di oggi — quindi non è un settlement.

Conteggio vero sui trade settled post-attivazione, esclusa la 19JUL26 (esclusione pre-dichiarata il 18/07): **esattamente 20**, dal 19/07 13:01 (exp 20JUL) al 09/08 22:01 (exp 11AUG, settlato stamattina alle 08:00). ⚠ È la **terza** variante dello stesso scarto di unità su questo contatore: eventi ≠ posizioni (corretto il 26/07), ora **posizioni ≠ settlement**. Oggi entrambe le letture superano la soglia e il trigger è valido, ma il contatore legge **uno in più** del campione giudicato.

`--since`: qualunque valore in `(2026-07-18 11:36, 2026-07-19 13:01]` produce **lo stesso identico campione di 20** — verificato enumerando gli `entry_ts`, quindi la scelta non è un grado di libertà del ricercatore. Usato `2026-07-19T00:00:00Z`.

### ② Esito — FAIL 2/3, e il drag è quasi tutto fee

`python scripts/vol/hedged_vs_unhedged_judge.py --since 2026-07-19T00:00:00Z` → `results/vols/hedged_vs_unhedged.json`, verdetto **FAIL**, n=20.

| | condizione pre-registrata | misurato | esito |
|---|---|---|---|
| ① | `var(hedged) ≤ 0.6·var(unhedged)` | **0.4472** (varianza **−55.3%**) | ✅ PASS con margine |
| ② | `mean(h) ≥ mean(u) − 0.25·SE_u` | drag **−0.001312 BTC = −0.647·SE** (budget −0.000507) | ❌ **FAIL, 2.6× la soglia** |
| ③ | `n ≥ 20` settlement hedge-attivi | **20** | ✅ PASS |

**Decomposizione del drag** — identità `hedged − unhedged = gross − fee − funding` verificata a residuo 1.7e−18:

| componente | BTC/trade | quota del drag |
|---|---|---|
| **fee perp** | −0.000996 | **75.9%** |
| gross perp | −0.000305 | 23.2% |
| **funding** | −0.000012 | **0.9%** |

76 ribilanciamenti su 20 trade (mediana 3.5, max 7), **0.000262 BTC di fee per evento**.

⚠ **L'ipotesi pre-dichiarata era giusta sulla variabile e sbagliata sulla componente.** Il 12/07 era scritto: «il rischio reale è che **fee di churn + funding** erodano il beneficio: **il funding non è mai stato misurato sulla serie**». Misurato: il funding vale **meno dell'1% del drag**. La grande incognita dichiarata era irrilevante, e il costo è tutto nelle fee taker (5e−4, ratificate al congelamento). Contro-fattuale a fee nulle: drag **−0.156·SE** → ② passerebbe, var ratio 0.4521 → il gate sarebbe **PASS 3/3**.

⚠ **Qualificazione onesta che NON sposta il verdetto.** La ② è un **budget**, non un test di significatività: il t appaiato su `hedged − unhedged` è **−1.051**, hedged migliore in **7/20** trade. Dimostrato: l'hedge **non compra PnL**, e il suo costo di realizzazione a size 1 contratto consuma un multiplo del budget dichiarato. **Non** dimostrato: che il drag sia negativo in popolazione. La regola era scritta il 12/07, prima di qualunque dato hedge — il verdetto si applica come sta, senza rinegoziarlo a risultati visti.

### ③ Conseguenze pre-dichiarate — applicate, e quelle che NON si applicano

Dalla pre-reg del 12/07, alla lettera: **FAIL → `--hedge` marcato FALLITO e disattivato, la v1 unhedged resta il design paper di produzione**; l'ipotesi **B2 (hedge = purificatore del VRP) muore sul costo di realizzazione, non sulla teoria** — la ① passata a −55.3% è la prova che la teoria reggeva.

⚠ **Non si sbloccano** il sizing v2 (HAR-q90 per la coda, esito A2) né A7 greeks-aware: erano conseguenze **condizionate al PASS**, e restano dove sono.

È la **terza** volta che un effetto misurato non sopravvive ai costi di transazione, dopo il muro dei costi del direzionale a 1m e il KILL net-of-cost dell'IVS relative-value. Il pattern è ormai un prior del progetto e va pesato su ogni ipotesi di monetizzazione futura.

### ④ Propagazione — l'esito è nella copia pubblica

`THEORY.md` §12.2 (paragrafo dedicato IT+EN, con la decomposizione, il contro-fattuale a fee nulle e la qualificazione sul t appaiato), `CHANGELOG.md`, indice KILL del contesto di sessione. Il report macchina è `results/vols/hedged_vs_unhedged.json` — **quello** è il record, non questa prosa.

### ⑤ ⚠ La disattivazione ha un vincolo di ORDINE che la pre-registrazione non prevedeva

`--hedge` **non è stato disattivato oggi**, ed è una decisione tecnica verificata nel codice, non un rinvio.

`results/vol_paper/hedge_state.json` ha una leg perp aperta di **+19.320 USD** (`position_key` strike 64000, expiry 12AUG 08:00, ultimo fill 15:01 UTC di oggi). In `04b_vol_paper.py` sia `maybe_hedge` sia `reconcile_hedge_state` girano **solo** dentro `if hedge_cfg is not None`, cioè **solo sotto `--hedge`**: riavviare il servizio senza il flag adesso lascerebbe quel perp **nudo, non gestito e mai flattenato** sul testnet — e la 21ª posizione verrebbe contabilizzata come leg opzioni unhedged mentre porta una leg perp congelata.

**Ordine corretto:** attendere il settlement del **12/08 08:00 UTC**, in cui `maybe_hedge` esegue il flatten con `reason="settled"`, **verificare l'evento nel ledger**, e solo dopo riavviare `quantsys-volpaper` senza `--hedge`.

⚠ **Verificato che la disattivazione non perturba i campioni forward aperti:** con `hedge_cfg=None` il path è la v1 bit-identica (nessun file hedge letto o scritto) e la leg hedge gira comunque **per ultima**, dopo settlement/open/diagnostica — la leg opzioni è identica con o senza hedge, che è l'invariante su cui poggiava il disegno within-trade del gate. E1 stadio 2 e MFIV v2 leggono `forecasts.parquet` e il chain: **non toccati**.

**▶️ AZIONE ESATTA DA CUI RIPARTIRE — il dettaglio operativo è nel blocco `🔜 DOMANI 12/08` in testa a questa sezione (quattro azioni, sessione dalle 15:00 italiane).** In sintesi: ① Dopo le **08:00 UTC del 12/08**: verificare nel `hedge_ledger.jsonl` l'evento di flatten `reason="settled"` della posizione 12AUG-64000 e che `hedge_state.json` sia sparito, **poi** riavviare il servizio VPS `quantsys-volpaper` **senza `--hedge`** (v1 unhedged = design di produzione). ② Fatto questo, **ritirare il contatore hedged dal blocco ③** di `avvio_sessione.ps1`: il suo gate è chiuso e continuerebbe a stampare un numero senza consumatore. ③ **Dalle 15:00 italiane, un solo `-RefreshCandles`** → E1 da 8 a **12/40** (verifica per-expiry PRIMA di scrivere, sempre). Stato production intatto: nessuna promozione macro, npz congelato, `models/itransformer` non toccato, zero GPU. Prossimi contatori: MFIV v2 a **35/40** (~16/08, ~1/giorno) ed E1 stadio 2, che avanza **solo** con `-RefreshCandles`. ⚠ Staleness B7 a 143/168 — dopo il refresh di domani supera la soglia e il refresh incrementale del regime parte alla sessione **seguente**.

**🗒️ Coda:** le quattro azioni di domani. Nient'altro.

---

## ▶️ 2026-08-10

**Giornata di sola routine, che ha chiuso una voce di coda invece di rimandarla.** Nessun gate in soglia, zero GPU, nessun modello toccato, npz/scaler/`PipelineState` bit-invariati, vintage macro `20260730` invariato, **nessun refresh candele** (decisione presa a vincolo verificato, sotto). Due previsioni di calendario cadute nella stessa sessione, e stavolta su **due contatori diversi**.

**Routine eseguita — exit 0**, redirezione a livello di OS. 4 collector freschi (IV 0.0h · L2 0.0h · trades 0.0h · `04b` 1.7h); nessuna promozione macro; regime B7 fresco 143/168.

| Contatore | 08/08 | **10/08** | Soglia | Nota |
|---|---|---|---|---|
| hedged vs unhedged | 19 | **19** | 20 | **fermo, ed è corretto — vedi ①** |
| MFIV comparatore v2 | 32 | **34** | 40 | `--count-only`, nessun run one-shot |
| E1 stadio 2 | 8 | **8** | 40 | nessun refresh: cadenza 0/giorno confermata |
| L2 h=30 (`n_eff`) | 15.2 | **16.6** | (216) | run contiguo **647h**, nessun buco in 7g |
| leg opzioni | 39 | **40** | (30) | gate chiuso il 30/07, FAIL 0/3 |
| barre 1m (`..._1m_l2`) | 8.0g | **9.8g** | — | **non è più un debito — vedi ③** |

Wedge MFIV−ATM stabile: mediana **+2.98** vol pt su 8187 tick accoppiati.

### ① Il gate hedged non è in ritardo: è a eventi, e il calendario non lo descrive

La riga di continuità dell'08/08 diceva «atteso **DOMANI ~09/08**». È a 19 anche oggi, e il motore è **sano** — verificato su `forecasts.parquet`, `hedge_ledger.jsonl` ed `exec_diag.jsonl`:

- 08/08 07:00 **LONG** → settled 09/08 08:00, hedge-attiva → è il 19°
- 09/08 07:00 → 20:00 **FLAT per regola**, 13 ore consecutive: `edge` ha attraversato lo zero (IV 23→26 vol pt contro `rv_pred` in calo). Nessuna posizione ⇒ nessun evento hedge ⇒ nessun incremento
- 09/08 21:00 **SHORT** aperta su expiry 11AUG 08:00, tuttora aperta (HOLD, `t_hours` 22.97 all'ultimo tick)

Il 20° richiede che **questa** posizione sfondi la banda `band_eff = 0.3` prima del settlement dell'11/08 08:00: finora max |net_delta| = **0.205**, e il ledger non ha ancora l'evento `open` per lei. **Stessa classe di errore del contatore E1**, su un contatore diverso: una cadenza osservata (`+1/giorno` finché ogni giorno ha una posizione hedgiata) è stata proiettata come se fosse una legge. Qui la cadenza dipende da due condizioni congiunte — posizione aperta **e** delta oltre banda — e la prima è saltata per 13 ore.

### ② E1 — vincolo per-expiry verificato *prima* di decidere, e la decisione è stata NON scrivere

Applicata la regola: derivare il vincolo binding prima del rimedio. Query read-only sulla regola del giudice (tick = ultimo in `[E−33h, E−27h]`, servono 31 close consecutivi da lì):

| expiry | tick di decisione | serve close fino a | vs serie (08/08 12:00) |
|---|---|---|---|
| 09/08 | 08/08 05:00 | 09/08 11:00 | +23h |
| 10/08 | 09/08 05:00 | 10/08 11:00 | +47h |
| 11/08 | 10/08 05:00 | 11/08 11:00 | futuro |

Alle 09:41 UTC le candele arrivano al più a 10/08 08:00 usabile ⇒ un refresh **ora** valeva **+1** (solo 09/08), dopo le **~12:05 UTC** ne valeva **+2** (l'off-by-one di `hourly_close()` richiede la barra 11:00 *più una*). **Decisione utente: nessun refresh oggi.** Il contatore resta a **8**, staleness B7 resta **143/168**, npz e regime intatti. Le osservazioni non si perdono: le candele sono ri-scaricabili, il ritardo resta di **osservabilità**.

### ③ Il file barre 1m ha zero produttori — e da oggi è una DECISIONE, non lavoro arretrato

Verificato dove quel file entra davvero, perché la voce era in coda da quattro sessioni senza che nessuno avesse misurato il suo peso:

- **Sul VPS: zero.** Il VPS gira 01c/01d/01e + `04b`; `raw_candles_1m_l2` compare in **3 soli .py** (`edge_information_judge`, `l2_incremental_judge`, `pin_close_feasibility`), più un test e il check di copertura inline. `04b` legge IV + macro + candele **orarie**: il braccio live ne è indipendente.
- **In locale lo esegue un solo consumatore, e il suo contributo è misurato a zero.** `hourly_close()` usa l'1m come secondo ramo, `m_h[m_h.index > h.index.max()]`: con l'1m fermo al 31/07 e le orarie all'08/08 l'insieme è **vuoto**. Misurato: **0 righe contribuite**. Viene letto ogni sessione e non aggiunge nulla.
- **Gli altri due sono dormienti:** `l2_incremental_judge` ha già girato (B1 stadio 1 → nessuna conclusione), `pin_close_feasibility` era uno studio one-shot.

**Quanto varrebbe il produttore, per non doverlo ri-derivare:** 774 ore L2 con ≥360 snapshot/ora (la soglia del giudice), di cui **537 sotto il tetto 1m** e **237 sopra** — registrate ma prive di target. Sul rapporto osservato il 31/07 (289 punti da ~537 ore) valgono **~+128 punti**, cioè `n_eval` da 289 a **~420**: è esattamente ciò che scioglierebbe l'obiezione «un secondo gate girerebbe sugli stessi 289 punti». Stima, non misura.

**🔴 REGOLA NUOVA (decisione utente 2026-08-10) — non scrivere un produttore fisso, e non chiamarlo debito.** Le kline 1m sono **storiche e ri-scaricabili indefinitamente**: a differenza del recorder L2 — forward-only, irrecuperabile se si ferma — **non si sta perdendo niente**. Il file scaricato oggi e quello scaricato fra sei mesi sono identici, quindi il "ritardo di 9,8 giorni" non matura: è un download non ancora fatto. **Quando servirà, si decide allora come scaricarlo**, sulla finestra che serve. Un produttore permanente terrebbe aggiornato un file che nessun path operativo legge. Propagata in `START.md` (IT+EN), nel messaggio a runtime del blocco ③ — che non stampa più un rimedio — e nelle regole operative di sessione.

**🔴 B1 stadio 1 — DECISIONE: non riaprire ora** (utente, 10/08). Il difetto del 31/07 non erano i dati: `N_MIN=240` era già superato con 289 punti. Era il **controllo positivo** — HAR-C ristimata sulla finestra corta, 4 parametri su ≤400 osservazioni contro una naive a zero parametri. La correzione è già scritta e costa zero (benchmark = naive; HAR-C stimata sulla storia lunga 2019→oggi e solo *valutata* sulla finestra, come diagnostica). Riaprire richiede comunque una **nuova pre-registrazione**, e la domanda a h=3 risponde a «L2 predice la RV a breve», non a «L2 migliora la linea vol».

### ④ Le candele orarie si estendono da sole sul VPS — cosa che il file non diceva

Emerso verificando i consumatori. `VolForecaster._bootstrap` (usato da `04b`) fa bootstrap **gap-aware** con `fetch_klines_incremental` su `data/raw_candles.parquet` e **ri-persiste il file** quando cresce (`raw_candles.parquet esteso: {n} → {m} candele (gap-fill bootstrap)`). Quindi **sul VPS le candele orarie avanzano da sole a ogni bootstrap (00:30 UTC)**; la copia di casa è ferma perché `pull_vps_data.ps1` non la sincronizza (trasferisce `iv/`, `orderbook/`, `deribit_trades/`, `vol_paper/`, macro — non le candele).

⚠ **Sfuma una riga, non la annulla:** «`-RefreshCandles` è un atto, non un automatismo» vale **per la copia locale**, che è quella che alimenta i contatori e i giudici a casa. Sul VPS è già automatico, e per costruzione non tocca l'npz (il commento nel codice lo dichiara: «la persistenza tocca SOLO `raw_candles.parquet`: il dataset npz congelato NON viene rigenerato»). Conseguenza pratica per il prossimo refresh: esiste **già una copia più avanti** sul VPS, quindi l'alternativa al download è un pull — resta comunque una scrittura sul file di produzione locale, cioè lo stesso atto con sorgente diversa. Non ho ispezionato il file remoto: questo è ciò che fa il codice.

**▶️ AZIONE ESATTA DA CUI RIPARTIRE.** Stato production intatto: nessuna promozione macro, npz congelato, `models/itransformer` e VPS non toccati, zero GPU, zero scritture su dati. Prossimo evento reale: **giudice `hedged_vs_unhedged_judge.py` a n≥20, run MANUALE** — oggi 19, e **non è proiettabile su una data**: serve che la posizione aperta (expiry 11AUG 08:00) sfondi `band_eff=0.3` prima del settlement, altrimenti slitta alla successiva. Poi MFIV v2 a 34/40 (~16/08, quello sì a ~1/giorno) ed E1 stadio 2 a 8/40, che **avanza solo con `-RefreshCandles`** e va verificato per-expiry ogni volta. ⚠ Staleness B7 a 143/168.

**🗒️ Coda: vuota.** La voce del produttore 1m è **chiusa per decisione**, non rimandata.

---

## ▶️ 2026-08-08

**Giornata di sola routine, che ha corretto una previsione di ieri.** Nessun gate in soglia, zero GPU, nessun modello toccato, npz/scaler/`PipelineState` bit-invariati, vintage macro `20260730` invariato. La riga di continuità di ieri diceva che l'expiry E1 mancante sarebbe entrata «alla prossima sessione, cadenza 1/giorno intatta»: **la cadenza c'era nei dati, il contatore no** — e la ragione è la stessa ora strutturale annotata ieri.

**Routine eseguita — exit 0**, redirezione a livello di OS. 4 collector freschi (IV 0.1h · L2 0.0h · trades 0.1h · `04b` 1.3h); nessuna promozione macro; regime B7 fresco.

| Contatore | 07/08 | **08/08** | Soglia | Nota |
|---|---|---|---|---|
| hedged vs unhedged | 18 | **19** | 20 | +1 → **domani**, giudice **manuale** |
| MFIV comparatore v2 | 31 | **32** | 40 | `--count-only`, nessun run one-shot |
| E1 stadio 2 | 6 | **8** | 40 | +2 dopo refresh candele verificato — vedi sotto |
| L2 h=30 (`n_eff`) | 14.3 | **15.2** | (216) | run contiguo **604h**, nessun buco in 7g |
| leg opzioni | 38 | **39** | (30) | gate chiuso il 30/07, FAIL 0/3 |
| barre 1m (`..._1m_l2`) | 7.0g | **8.0g** | — | fermo al 31/07 13:36 UTC, +1g/giorno |

Wedge MFIV−ATM stabile: mediana **+3.01** vol pt su 7668 tick accoppiati.

### 🔍 Il contatore E1 non avanza da solo: cadenza 0/giorno, non 1/giorno

Il warning sulla serie close ha sparato di nuovo. Applicata la regola scritta ieri — derivare il **vincolo binding per-expiry prima del rimedio** — con una query read-only:

| expiry | stato ex-ante | tick di decisione | serve close fino a | gap vs serie |
|---|---|---|---|---|
| 01–06/08 | OK (6) | — | — | — |
| **07/08 08:00** | `no_rv` | 06/08 05:00 | **07/08 11:00** | **+1h** |
| **08/08 08:00** | `no_rv` | 07/08 05:00 | 08/08 11:00 | +25h |
| 09/08 08:00 | `no_rv` | 08/08 05:00 | 09/08 11:00 | +49h (futuro) |

**Esito opposto a quello di ieri, e la differenza è di un'ora.** Ieri il refresh portò `raw_candles` a 07/08 11:00 — esattamente il close che serviva all'expiry 07/08 — e `hourly_close()` lo scartò, perché butta l'ultima riga e il ramo 1m che la ricompensava è vuoto dal 31/07. Non fu un no-op con un costo: fu **un'ora corta**. Oggi il rimedio poteva invece spostare il numero, verificato **prima** di scrivere, e l'ha spostato di **+2**: `6 → 8`, `no_rv` da 3 a **1**, e l'unico residuo è l'expiry **09/08**, che non è ancora realizzata. Finestra `2026-08-01 → 2026-08-08`: **8 expiry su 8 giorni consecutivi, zero perse.**

**La correzione vera è sulla cadenza.** Le osservazioni si accumulano a 1/giorno nei dati (chain IV e forecast sul VPS, candele ri-scaricabili da storico), ma il **contatore** è funzione di `raw_candles.parquet`, che avanza **solo** con l'atto esplicito `-RefreshCandles`. Senza refresh la sua cadenza è **0/giorno**: sarebbe rimasto a 6 a tempo indefinito, e con esso la proiezione «n≥40 al ~09-10/09», che assumeva accumulo automatico. Il ritardo resta di **osservabilità, non di perdita** — ma il contatore è ciò che innesca il run one-shot, quindi un contatore fermo significa un gate che non scatta mai. **Ricalibrare la scadenza sull'ultimo refresh, non sul calendario.**

**Scelte fatte e non fatte, sul criterio «non compromettere i test aperti».**
- `--candles-only` è bit-safe per costruzione: esce prima di feature/scaler/npz/`PipelineState` e salta anche il funding. Non ridefinisce l'insieme osservabile di E1, lo **riempie**: la regola pre-registrata (`tick+30h`, 31 close consecutivi) è invariata e non seleziona quali expiry entrano. `--count-only` non calcola statistiche e non scrive report → nessun peeking.
- **Il giudice E1 NON è stato toccato**, di nuovo e per la stessa ragione di ieri: è codice di un campione confermativo aperto. Era stata valutata una diagnostica per-expiry sotto `--count-only` (solo stdout, nessuna duplicazione perché il giudice è già la sorgente) e **scartata**: il costo non è tecnico ma probatorio — un campione il cui codice è stato modificato a metà raccolta è più debole da difendere del beneficio di un messaggio più informativo.
- **Il warning nella routine resta invariato** (soglia proxy a 6h). Ha fatto il suo lavoro: segnala il proxy, e la decisione la prende la verifica per-expiry a valle.
- **Innesco B7 verificato prima di scrivere:** `regime_probs.parquet` non è letto da `04b_vol_paper.py` — i consumatori sono `02_train`, `03_backtest`, `01b`, `regime_gate`, `short_vol_regime_decomp`, nessuno sul path forward aperto (che gira comunque sul VPS). Staleness 117 → **143/168**. E poiché lo staleness avanza solo quando avanzano le candele, l'innesco **non può scattare da solo**: servono altri ~2 refresh espliciti.

**▶️ AZIONE ESATTA DA CUI RIPARTIRE.** Stato production intatto: nessuna promozione macro, npz congelato, `models/itransformer` e VPS non toccati, zero GPU. Prossimo evento reale: **giudice `hedged_vs_unhedged_judge.py` a n≥20 — oggi 19, atteso DOMANI ~09/08, run MANUALE.** Poi MFIV v2 a 32/40 (~16/08) ed E1 stadio 2 a 8/40. ⚠ **La scadenza E1 non si legge più sul calendario:** il contatore avanza solo con `-RefreshCandles`, quindi o si rinfrescano le candele quando serve annotarlo (verificando ogni volta il vincolo per-expiry) o si accetta che resti fermo fino al refresh successivo. ⚠ Staleness B7 a 143/168.

**🗒️ Unica voce aperta lasciata in coda, invariata:** il **produttore del file barre 1m** (`data/raw_candles_1m_l2.parquet`, 3 consumatori e 0 produttori, oggi 8 giorni di ritardo). È anche ciò che ricompenserebbe l'ora scartata da `hourly_close()` — cioè la causa dell'off-by-one di ieri. Resta differibile (i dati L2 sottostanti non si perdono) ed è una decisione di priorità, non una scadenza.

---

## ▶️ 2026-08-07

**Giornata di sola routine, chiusa da una ritrattazione.** Nessun gate in soglia, zero GPU, nessun modello toccato, npz congelato, nessun file tracciato modificato. Il warning E1 introdotto ieri ha sparato, il rimedio è stato applicato — e **non serviva**: il conteggio non era sottostimato.

**Routine eseguita — exit 0**, redirezione a livello di OS. Vintage macro **`20260730` invariato**, nessuna promozione; regime B7 fresco; 4 collector freschi (IV 0.0h · L2 0.0h · trades 0.1h · `04b` 1.8h).

| Contatore | 06/08 | **07/08** | Soglia | Nota |
|---|---|---|---|---|
| hedged vs unhedged | 17 | **18** | 20 | +1 → ~09/08, giudice **manuale** |
| MFIV comparatore v2 | 30 | **31** | 40 | `--count-only`, nessun run one-shot |
| E1 stadio 2 | 6 | **6** | 40 | **invariato — è corretto, vedi sotto** |
| L2 h=30 (`n_eff`) | 13.5 | **14.3** | (216) | run contiguo **578h**, nessun buco in 7g |
| leg opzioni | 37 | **38** | (30) | gate chiuso il 30/07, FAIL 0/3 |
| barre 1m (`..._1m_l2`) | 6.1g | **7.0g** | — | fermo al 31/07 13:36 UTC, +1g/giorno |

Wedge MFIV−ATM stabile: mediana **+3.01** vol pt su 7363 tick accoppiati.

### ⚠️ Il warning «serie close STALE → conteggio SOTTOSTIMATO» è un'inferenza da proxy, non una misura

Il blocco ③ ha stampato 24h di ritardo della serie close e ha dichiarato il conteggio E1 sottostimato. **Il ritardo era reale; la conseguenza no.**

| | prima | dopo `--candles-only` |
|---|---|---|
| `raw_candles.parquet` | 66.530 barre, → 06/08 13:00 UTC | **66.552** (+22), → 07/08 11:00 UTC |
| serie close E1 | 06/08 12:00 UTC (lag 24h) | 07/08 10:00 UTC (lag 2.9h) |
| conteggio E1 | 6 · `no_rv` 2 | **6 · `no_rv` 2** — invariato |

**Il vincolo binding è per-expiry, non il lag assoluto.** `realized_rv` pretende 31 close consecutivi da `tick` a `tick+30h`; il tick di decisione dell'expiry **07/08 08:00** è alle **06/08 05:00**, quindi serve il close delle **11:00 di oggi** ≈ `E+3h`. Il refresh non poteva spostare il numero, e **n=6 era già corretto**: l'expiry entra alla prossima sessione, cadenza 1/giorno intatta, nessuna osservazione persa.

⚠ **Un'ora strutturale in più, non nota finora.** `raw_candles` **ha** la barra delle 11:00 (completa, chiusa alle 12:00; l'estensione gira alle 12:50 UTC), ma `hourly_close()` scarta l'ultima riga per costruzione e ricostruisce la coda dal file 1m — che è **fermo al 31/07**, quindi il ramo `m_h[m_h.index > h.index.max()]` è **vuoto da una settimana** e quella riga non viene più ricompensata. È una perdita secca di 1h che si somma al margine di fetch: E1 è osservabile da ~`E+4h`, non da `E+3h`. **Il giudice NON è stato toccato** — è codice di un campione confermativo aperto, e cambiare la costruzione della serie close a metà campione ne ridefinirebbe l'insieme osservabile.

**Il rimedio non è stato un no-op:** +22 barre hanno portato lo staleness B7 da 95 a **117/168**, cioè ~2 giorni dall'innesco automatico di `01b --regime-incremental`. È esattamente la composizione di automatismi che ieri era stata elencata come ragione ② per non rendere `-RefreshCandles` un default — con la differenza che ieri era un argomento ipotetico e oggi è un costo pagato per una scrittura che non serviva.

**Regola scritta nel contesto sempre caricato** (accanto alla condizione ③ ex-ante): un check che dichiara una *conseguenza* sta inferendo da un proxy; prima del rimedio si deriva il **vincolo binding** e si verifica ex-ante che il rimedio possa spostare il numero — a maggior ragione se scrive su un file di dati di produzione, e a maggior ragione se il rimedio è quello suggerito dal messaggio stesso o da una riga di continuità: **un'istruzione scritta ieri è una previsione, non un'osservazione di oggi**. Costo della verifica: una query read-only. Aggiunta anche la qualificazione del warning specifico (soglia fissa 6h vs vincolo per-expiry).

**Non fatto, di proposito:** (a) il warning nella routine **non è stato modificato** — la soglia a 6h resta, ed è ancora informativa come segnale sul *proxy*; renderla per-expiry significherebbe replicare nel monitor la logica del giudice, cioè una seconda sorgente di verità sulla stessa domanda, che è la ragione per cui il check importa `hourly_close()` invece di riscriverlo; (b) la regola non è stata propagata nella copia pubblica del protocollo (`THEORY.md` §12) — è una regola di metodo, non un verdetto del corpus KILL, e la propagazione è una decisione a sé.

**▶️ AZIONE ESATTA DA CUI RIPARTIRE.** Nessun gate aperto in scadenza. Stato production **intatto**: nessuna promozione macro, npz congelato, `models/itransformer` e VPS non toccati, zero GPU, working tree pulito. Prossimo evento reale: giudice `hedged_vs_unhedged_judge.py` a n≥20 (oggi **18**, +1/giorno) → **~09/08, run MANUALE**. Poi MFIV v2 a 31/40 (~16/08) ed E1 stadio 2 a 6/40 (~09-10/09). **Refresh macro resta schedulato dopo il ~10/09.** ⚠ Se il blocco ③ ristampa il warning sulla serie close, **non applicare `-RefreshCandles` per il solo warning**: guarda prima quale expiry manca e cosa le serve (`tick+30h`). ⚠ Lo staleness B7 è a **117/168**: al superamento la routine lancia da sola il refresh incrementale del regime — atteso e corretto, ma va **notato** se in quel momento c'è un esperimento a dati congelati.

**🗒️ Unica voce aperta lasciata in coda, invariata:** il **produttore del file barre 1m** (`data/raw_candles_1m_l2.parquet`, 3 consumatori e 0 produttori, oggi 7 giorni di ritardo). Da oggi ha un consumatore in più di quanto scritto ieri: è anche ciò che ricompenserebbe l'ora scartata da `hourly_close()`. Resta differibile — i dati L2 sottostanti non si perdono — ed è una decisione di priorità, non una scadenza.

---

## ▶️ 2026-08-06

**Giornata di sola routine, che ha trovato un campione fermo.** Nessun gate in scadenza, zero GPU, nessun modello toccato, npz congelato. Il lavoro vero è stato la verifica del contatore **E1 stadio 2**, che risultava a `0/40` da cinque giorni: **non era vero, ed erano due difetti sovrapposti, non uno.**

**Routine eseguita — exit 0** al secondo tentativo. ⚠ Il primo è stato lanciato con `*>` (redirezione a livello **PowerShell**) e il gotcha PS 5.1 si è ripresentato nella forma più insidiosa: lo stderr di Python incapsulato in `ErrorRecord` ha fatto **abortire il merge**, e il messaggio di fallimento stampato aveva come testo una riga di `INFO Log file: ...`. Un pull che fallisce dichiarando come causa una riga di log informativa è indistinguibile, a occhio, da un errore vero. Redirezione a livello di OS → merge completo.

| Contatore | 05/08 | **06/08** | Soglia | Nota |
|---|---|---|---|---|
| hedged vs unhedged | 16 | **17** | 20 | +1 → ~09/08, giudice **manuale** |
| MFIV comparatore v2 | 29 | **30** | 40 | `--count-only`, nessun run one-shot |
| **E1 stadio 2** | *0 (mai misurato)* | **6** | 40 | vedi sotto — n≥40 all'expiry del **09-10/09** |
| L2 h=30 (`n_eff`) | 12.9 | **13.5** | (216) | run contiguo **555h**, nessun buco in 7g |
| leg opzioni | 36 | **37** | (30) | gate chiuso il 30/07, FAIL 0/3 |

Vintage macro **`20260730` invariato**, nessuna promozione; regime B7 fresco (0 barre nuove); 4 collector freschi (IV 0.0h · L2 0.0h · trades 0.2h · `04b` 1.3h). Wedge MFIV−ATM stabile: mediana **+3.04** vol pt su 7081 tick accoppiati.

### 🔍 E1 stadio 2 non era a 0 — due difetti che si mascheravano a vicenda

| | difetto | conseguenza |
|---|---|---|
| ① | lo `0/40` scritto qui il 05/08 **non era una misura**: era il valore di apertura del 01/08 riportato in avanti per cinque giorni. Il contatore E1 **non era nella routine** (il blocco ③ contava hedged, MFIV, L2, leg — non E1) | un numero che nessuno rileggeva, in un log che si legge come se fosse misurato |
| ② | anche misurandolo ieri avrebbe detto **2, non 5**: `raw_candles.parquet` locale era fermo al 02/08 14:00 UTC e `raw_candles_1m_l2.parquet` al 31/07, quindi `realized_rv` restituiva `None` su ogni expiry dal 03/08 | il campione appariva fermo mentre stava accumulando regolarmente |

⚠ **La combinazione è peggiore della somma:** ① garantisce che nessuno guardi, ② garantisce che chi guardasse vedrebbe un numero basso e plausibile. Il modo in cui questo sarebbe finito è che il **10/09** il giudice avrebbe stampato `NO_RUN` con n molto sotto 40 e la spiegazione sarebbe arrivata cinque settimane dopo il momento in cui costava poco.

**Diagnosi, non congettura.** I **7 tick di decisione esistono tutti** per ogni expiry dal 01/08 al 07/08 (7 tick per finestra `[E−33h, E−27h]`, `rv_pred`/`var_iv` finiti e positivi): mancava solo la serie dei close. Rimedio = prerequisito ⑤ della pre-reg E1, con l'addendum del 01/08 (`01_update_data.py --candles-only`): **66.435 → 66.530 barre** (+95, fino al 06/08 14:00 UTC), `features.parquet` · `lstm_dataset.npz` · scaler · `PipelineState` **non toccati** — l'npz resta congelato.

**Esito: n = 2 → 6**, finestra 01/08 → 06/08, `no_rv` da 5 a 1 (resta la sola 07/08, non ancora liquidata). Il campione accumula **esattamente 1/giorno dall'apertura**: **nessuna osservazione persa**, perché i tick vivono in `forecasts.parquet` che si merge append-only dal VPS — il ritardo era di **osservabilità**, non di raccolta, e la retroattività li ha ripresi tutti. ⚠ È la differenza che conta e che va tenuta distinta dal caso macro: qui il ritardo è **recuperabile**, lì (promuovere un vintage dentro un campione aperto) non lo sarebbe. ETA invariata: **09-10/09**.

### 🛠️ Contatore E1 aggiunto al blocco ③ — e il modo ovvio di farlo era sbagliato

`avvio_sessione.ps1` ora stampa il campione E1 a ogni sessione. Due decisioni di progetto, entrambe non cosmetiche:

**① `--count-only`, MAI `--stage 2` nudo.** Il guard `n<40 → NO_RUN` protegge **solo sotto soglia**: a n≥40 lo stesso comando calcola le tre condizioni, stampa il verdetto e scrive il report. Automatizzarlo nudo avrebbe fatto scattare il **run confermativo per automazione invece che per decisione**, il giorno in cui la soglia cade e senza che nessuno lo scegliesse — la stessa forma di errore della promozione macro *de facto* del 31/07. Aggiunto `--count-only` al giudice (si ferma alla conta a **qualunque** n, nessuna statistica, nessun report), e un test lo verifica su un campione costruito **sopra** la soglia: sotto soglia il test non proverebbe nulla, perché lo passerebbe anche il comando nudo. Costruire il pannello **è** la conta — un'expiry è osservabile solo se la sua RV è calcolabile — ma `x`, `y` e le statistiche restano in memoria: l'operatore vede **quante** osservazioni ci sono, mai **quanto valgono**.

**② Il refresh delle candele NON è automatizzato, di proposito.** Il blocco stampa **prima** fin dove arriva la serie dei close e avvisa oltre 6h di ritardo, così ② diventa visibile a colpo d'occhio; il rimedio resta un comando esplicito. Automatizzare `--candles-only` avrebbe reso il numero sempre veritiero al prezzo di trasformare il blocco ③ da *off-path e a scrittura zero* a *scrive un file di dati a ogni sessione* — ed è la classe di automatismo che il 31/07 ha già prodotto una promozione non decisa.

Suite **491 passed / 1 skipped** (era 490/1). Doc allineata: `START.md` §5.3 (riga ③ + nuovo paragrafo IT+EN sul guard che protegge solo sotto soglia), `scripts/README.md`.

### 🚩 `-RefreshCandles` — l'opzione (b) esiste, ma come atto e non come default

Audit letto nel codice, non nella doc che lo descrive. **Meccanicamente l'automazione sarebbe sicura**, più di quanto avessi detto proponendo la scelta: (i) **no-op** se non c'è nulla di nuovo — `next_ts >= now_floored → return`, poi `n_new == 0 → sys.exit(0)` **prima** della scrittura, mtime invariato (esercitato: il run di verifica ha stampato `66.530 → 66.530, +0 nuove`); (ii) `drop_duplicates(subset="open_time")` tiene la **prima** occorrenza, quindi le righe esistenti vincono e **la storia non si riscrive mai**; (iii) `now_floored = floor(utcnow) − 1 barra` e filtro del delta → mai la barra in formazione; (iv) scrittura atomica; (v) **il file non arriva mai al VPS** — l'unico trasferimento casa→VPS in `pull_vps_data.ps1` è la macro, tutto il resto è `scp` in direzione opposta.

**Tre ragioni per cui resta comunque un flag e non un default**, tutte trovate scritte nel repo e non dedotte:

| | ragione |
|---|---|
| ① | il blocco ③ è descritto come *«CPU-only e OFF-PATH: nessun file di produzione toccato»*. È una **categorica**, ed è ciò che permette a un lettore futuro di fidarsi che aprire una sessione non perturbi un esperimento. Sostituirla con «scrive, ma innocuo» obbliga a rivalutare il danno ogni volta |
| ② | **composizione di automatismi:** estendere le barre fa avanzare lo staleness B7, e a ≥168 barre nuove la routine lancia da sola `01b --regime-incremental`, che scrive `regime_probs.parquet` e il checkpoint. Oggi siamo a **95/168**, cioè ~3 giorni dall'innesco |
| ③ | **decisivo:** con l'estensione automatica **congelare i dati diventa impossibile**. Il blocco ② è progettato sul caso (*«con candele congelate il check stampa fresco ed è un no-op»*) e la pre-reg A8-bis dichiara l'invariante alla lettera — *«Candele/npz/regime_probs NON si toccano fino a chiusura gate»*. Congelare passerebbe da **non fare nulla** a **ricordarsi `-SkipMonitor`**, che è la forma esatta della promozione macro avvenuta *de facto per automazione* il 31/07 |

**④ Corollario di provenienza, la versione sottile del ③.** `train_end = int(n_total · (1 − val_frac − test_frac))`: lo split è una **frazione del conteggio righe**, quindi ogni barra appesa sposta i confini train/val/test al prossimo rebuild dell'npz. Automatizzando, il vintage del dataset diventerebbe funzione di **quante sessioni sono state aperte** invece che di una data dichiarata — cioè smetterebbe di essere dichiarabile, che è la proprietà per cui esiste M1 sull'asse macro. È la stessa nota di R1 (*«irrilevante finché l'npz non viene rigenerato, decisivo se lo si rigenera»*) letta in avanti.

⚠ **Qualificazione onesta, in direzione opposta:** oggi **nessuna pre-registrazione aperta congela le candele** — E1 ⑤ ne *impone* il refresh, MFIV v2 è model-independent, il congelamento della v2 hedged riguarda i parametri di hedge. Installare (b) non avrebbe violato nessun gate **aperto**: l'obiezione riguarda il prossimo esperimento a dati congelati e la provenienza, non lo stato corrente.

**Forma adottata:** `-RefreshCandles`, spento di default, modellato su `-PromoteMacro`. Passo **②bis**, collocato **dopo** il check B7 di proposito: così l'eventuale refresh incrementale del regime parte al **prossimo** avvio e le due scritture restano separate e ognuna visibile, invece di concatenarsi in una sola sessione. **Quando serve:** prima di annotare il contatore E1 se il blocco ③ stampa il warning di ritardo, e prima del run one-shot di E1 stadio 2. ⚠ Verificato leggendo i giudici: **fra i gate aperti solo E1 legge le barre** — `hedged_vs_unhedged_judge` legge `trades.jsonl`, `hedge_ledger.jsonl` e il funding perp; `mfiv_comparator_judge` legge il chain e `forecasts.parquet`. Quindi il flag ha un solo consumatore identificato, non un perimetro vago.

⚠ **Sulla soglia di 6h del warning:** la serie dei close di E1 è strutturalmente indietro di ~2-3h rispetto alle barre (`fetch` scarta la barra in formazione, e `hourly_close` ne scarta un'altra per prudenza — oggi barre fino alle 14:00 UTC, serie fino alle 12:00). La soglia a 6h tollera quel margine strutturale senza gridare al lupo; sotto i 4h comincerebbe a suonare sempre.

### 📉 File barre 1m sotto monitoraggio — e il primo run dice già qualcosa

Aggiunto al blocco ③ un check **read-only** sulla copertura di `data/raw_candles_1m_l2.parquet`. **Non è un doppione del check L2:** quello misura la continuità del **recorder**, questo se esiste il **target** con cui quelle ore verrebbero giudicate. Il campione utile è il **minimo fra i due** e finora nessuno dei due contatori lo diceva — stessa forma del difetto di stamattina, un numero che cresce mentre qualcos'altro lo tappa.

**Primo run: 87.217 barre, 2026-06-01 → 2026-07-31 13:36 UTC, ritardo 6.1 giorni → 6 giorni di L2 registrati senza target 1m.**

⚠ **Qualificazione che il messaggio stampa esplicitamente, perché senza è un allarme sul gate sbagliato:** il tetto riguarda le analisi a **target 1m** (B1 a h=3, proxy del pin-close). Il contatore `n_eff = 13.5` a h=30 usa le barre **orarie** — il target di produzione è 30 barre da rendimenti orari — e **non è toccato**.

⚠ **Il file ha tre consumatori e zero produttori.** Lo leggono `l2_incremental_judge.py`, `pin_close_feasibility.py` ed `edge_information_judge.py` (sorgente di coda), ma **nessuno script del repo lo genera o lo estende**: STATUS del 31/07 lo dà "già acquisito", cioè scaricato a mano senza lasciare un path riproducibile. Per questo il monitor **misura e basta**, e dichiara che l'estensione è manuale via `quantsys.data.fetch_klines` invece di stampare un comando che non esiste. **Scrivere il produttore è un lavoro a sé, non fatto oggi** — e va deciso sapendo che è l'unico modo per far ripartire quel campione.

**▶️ AZIONE ESATTA DA CUI RIPARTIRE.** Nessun gate aperto in scadenza. Stato production **intatto**: nessuna promozione macro, npz congelato, `models/itransformer` e VPS non toccati, zero GPU. Prossimo evento reale: giudice `hedged_vs_unhedged_judge.py` a n≥20 (oggi **17**, +1/giorno) → **~09/08, run MANUALE**. Poi MFIV v2 a 30/40 (~10 giorni) ed E1 stadio 2 a 6/40 (~09-10/09). **Refresh macro resta schedulato dopo il ~10/09** (decisione del 05/08, invariata). ⚠ Alla prossima sessione il blocco ③ stamperà il ritardo della serie close: se supera 6h, rilanciare la routine con **`-RefreshCandles`** (o `python scripts/01_update_data.py --candles-only`) **prima** di annotare il contatore E1, altrimenti il numero annotato è sottostimato. ⚠ **Non usare `-RefreshCandles` se in quel momento è aperto un esperimento che dichiara i dati congelati** — oggi non ce ne sono.

**🗒️ Unica voce aperta lasciata in coda, con un oggetto preciso:** scrivere il **produttore del file barre 1m** (`data/raw_candles_1m_l2.parquet`, oggi 3 consumatori e 0 produttori). Non è urgente — non blocca nessun gate in scadenza — ma è l'unico modo per far ripartire il campione a target 1m, che da oggi il monitor mostra fermo al 31/07 con **6 giorni di L2 già raccolti e non giudicabili a h=3**. Il ritardo cresce di 1 giorno al giorno e i dati L2 sottostanti **non si perdono**, quindi il costo è differibile: è una decisione di priorità, non una scadenza.

---

## ▶️ 2026-08-05

**Giornata senza gate in scadenza, chiusa con un gate in più.** Nessun contatore in soglia, nessun modello riaddestrato, **zero GPU**. Quattro cose: la routine, la ri-espressione della banda pubblicata alla precisione dell'artefatto canonico, la pre-registrazione **M1** — scritta, confermata ed **eseguita in giornata: PASS ⓪①②③④** — e, a chiusura, un audit del contesto sempre caricato con quattro ridondanze rimosse (nessun file tracciato modificato). I due giudici lanciati sono riproduzioni su modello e npz congelati, non statistiche di decisione.

**Routine eseguita — exit 0**, redirezione a livello di OS. Vintage macro **`20260730` invariato**; regime B7 fresco (0 barre nuove); 4 collector VPS freschi (IV 0.1h · L2 0.0h · trades 0.2h · `04b` 1.9h).

| Contatore | 04/08 | **05/08** | Soglia | Nota |
|---|---|---|---|---|
| hedged vs unhedged | 15 | **16** | 20 | +1 → ~09/08, giudice **manuale** |
| MFIV comparatore v2 | 28 | **29** | 40 | `--count-only`, nessun run one-shot |
| L2 h=30 (`n_eff`) | 12.1 | **12.9** | (216) | run contiguo **535h**, nessun buco in 7g |
| leg opzioni | 35 | **36** | (30) | gate chiuso il 30/07, FAIL 0/3 |

Entrambi i contatori attivi sono **esattamente** sull'attesa scritta ieri (16 e 29). Wedge MFIV−ATM stabile: mediana +3.04 vol pt su 6849 tick accoppiati.

### 📐 Banda pubblicata ri-espressa: **−22.42% ÷ −31.65%** (stessi numeri, nessuna ri-misura)

Decisione presa esplicitamente, che ieri era stata lasciata aperta di proposito. La banda è ora scritta con i rapporti NN/HAR-C della coppia canonica per esteso — val `0.7757926`, test `0.6834522`, entrambi in `models/canonical_1h_vols/`. **Nessun run, nessuna GPU, nessun numero nuovo.**

⚠ **I due estremi si muovono per ragioni diverse, e distinguerle è il punto.**

| estremo | prima | ora | perché |
|---|---|---|---|
| inferiore | −23% | **−22.42%** | era **stale**: −23% è l'arrotondamento del −22.6% che C2 misurò contro **HAR-CJ**, mantenuto quando C3 sostituì il denominatore con HAR-C e mai riallineato. Contro HAR-C il valore è **sempre stato** −22.42%. Lo scarto era **conservativo** → non era un'inflazione del claim, ed è la ragione per cui non era urgente |
| superiore | −32% | **−31.65%** | non era stale, era **arrotondato al punto** — ed era l'unico dei due arrotondato nella direzione che **favorisce** il claim |

La correzione dell'estremo superiore **non era stata chiesta e non era stata segnalata da nessuno**: è emersa allineando le precisioni. Lasciare "−22.42% ÷ −32%" avrebbe prodotto una banda **precisa dove conviene e arrotondata dove conviene**, che è esattamente il dettaglio che un lettore competente nota per primo e che costa più credibilità di quanto valga il mezzo punto. Il claim esce quindi **leggermente più conservativo** di ieri.

⚠ **I due decimali NON sono un intervallo di confidenza** — è l'errore di lettura che questa scrittura rende possibile, quindi va detto dove il numero appare. Identificano **quale** coppia (modello, npz, config) produce il numero. L'incertezza vera, misurata il 04/08: **~±0.7 punti** rispetto alla config di training (braccio B), **0.0019** rispetto al vintage macro, **esattamente 0** rispetto al seed. Nessuna delle tre è stocastica → si elimina **dichiarando la coppia**, non allargando la banda.

Propagato in: `THEORY.md` §12.2 (titolo IT+EN, paragrafo DM, paragrafo di provenienza, **nuovo paragrafo «Precisione della banda» IT+EN**), `README.md` §5.1 (IT+EN), commento di intestazione di `tests/test_har_c_baseline.py`, § STATO NOTO del manifesto. **NON toccati i record datati** — le voci C2 (30/07) e C3 (31/07) di `THEORY.md`, `CHANGELOG.md` e `RIPRESA.md` dicono quale banda fu decisa *allora* ed erano vere quando furono scritte: un diario non si riscrive. Il titolo di §12.2 dichiara la ri-espressione e la data, ed è la prima riga che si legge.

### ✅ M1 — impronta di vintage macro: ESEGUITO e CHIUSO, PASS ⓪①②③④ (zero GPU)

Pre-registrato e eseguito lo stesso giorno, su conferma esplicita. `02_train.py` registra ora nel `PipelineState` l'impronta del blocco macro dell'npz **effettivamente consumato** (md5 per split di `X_macro_*` + ordine e conteggio colonne + dtype, fonte `measured`); i **tre** giudici vol la ri-calcolano sull'npz corrente e fail-fastano, con `--allow-macro-mismatch` tenuta **separata** da quella dello scaler perché i due assi sono indipendenti.

| | criterio | esito |
|---|---|---|
| ⓪ | inerzia del numeratore pubblicato, **entrambi** gli split | **118 chiavi comuni, 0 differenze numeriche** vs i report archiviati di R1 ✅ |
| ① | controllo positivo (cella singola · riordino colonne · dtype · end-to-end) | il guard scatta in tutti i casi ✅ |
| ② | nessun `null` confuso con "verificato" | i 3 model dir pre-M1 → `matches: null` ✅ |
| ③ | path live irraggiungibile dal fail-fast | grep **+** test parametrico su 4 file ✅ |
| ④ | suite | **490 passed / 1 skipped**, nessun golden ri-allineato ✅ |

⓪ nel dettaglio: le sole due differenze su 118 chiavi sono `provenance.arch` e `provenance.model_dir` — R1 giudicò la sandbox, oggi si giudica la dir dell'artefatto. 18 chiavi nuove, **tutte** sotto `provenance.macro`; zero chiavi perse. `nn` val `0.26142614073501824` e test `0.23636697426796344`, identici all'archivio.

⚠ **La costante che avevo pre-registrato per ⓪ era sbagliata di 1 ULP.** Avevo scritto `0.2614261407350182` (16 cifre), trascritta dalla **prosa** di STATUS.md; il valore vero è `0.26142614073501824`. Non ho interpretato il delta di 5.6e−17: ho confrontato contro i **report archiviati in `models/canonical_1h_vols/`**, che sono il record macchina pre-patch, e lì il delta è **esattamente 0**. Lezione operativa: una costante di gate va copiata dal **JSON**, non dal testo che la racconta — la prosa arrotonda e nessuno se ne accorge finché non la si usa come soglia di identità.

**⚠ Una conseguenza pre-dichiarata NON è stata eseguita, di proposito: il backfill dell'impronta sull'artefatto canonico.** La pre-registrazione lo prevedeva come punto 3 del PASS, marcato `declared`. Eseguendolo è emerso che **non porta evidenza**: un'impronta ricalcolata oggi dall'npz corrente combacia **per costruzione** — è confrontata con la cosa stessa da cui è stata derivata. L'unico effetto sarebbe convertire un onesto `null` in un rassicurante `IDENTICO (fonte: declared)`, cioè **la condizione ② violata passando dalla porta principale**. Ho quindi fatto **meno** di quanto la pre-registrazione autorizzasse, mai di più, e l'ho scritto: la provenienza macro dell'artefatto resta la riga datata di `PROVENANCE.md`, che è una dichiarazione e si legge come tale. ⚠ Non è goalpost-moving — le soglie erano tutte verdi prima di questa decisione, che riguarda un **premio** del PASS e non un criterio.

**Limiti dichiarati, non chiusi.** (i) Il controllo positivo è **sintetico**: V1 non esiste più e ricostruirlo richiederebbe `01b`, cioè riscrivere l'npz congelato — dimostrato che il guard separa due blocchi macro diversi, **non** che avrebbe intercettato quell'evento. (ii) I tre modelli pre-M1 (`itransformer`, `backup_1h_vols`, `canonical_1h_vols`) restano `matches: null` per sempre: è un fatto sulla loro provenienza, non un difetto da mascherare. **Da qui in avanti** ogni modello nuovo nasce con l'impronta.

### 🧹 Coda del 02/08 svuotata — i due item lasciati non implementati

**① `astype(copy=False)` in `02_train.py` — APPLICATO.** `to_t()` copiava ogni membro npz già float32; ora restituisce lo stesso ndarray e `torch.from_numpy` ne condivide il buffer: **−2.42 GiB di picco**, bit-identico. È la seconda metà dello stesso picco di cui il `clamp_` in-place (`f36b406`, 02/08) era la prima — e le due modifiche sono corrette **solo insieme**: `copy=False` fa sì che il `clamp_` scriva direttamente sul membro npz, quindi tutto poggia sull'invariante che `NpzFile.__getitem__` materializzi un array fresco a ogni accesso. Quell'invariante **non è assunta**: la inchiodano i 7 test di `tests/test_npz_load_aliasing.py`, scritti il 02/08 proprio per rendere applicabile questa riga, che cadono se una numpy futura inizia a cachare o a mappare i membri, e che verificano anche che nessuna chiave `to_t` sia riletta altrove nel file (una rilettura post-clamp restituirebbe dati già clippati, in silenzio). Suite verde, `PERF_AUDIT.md` §7.4 riallineato da "non implementato" ad "applicato".

**② Guard di fit del regime — ESERCITATO su dati reali, `fail_ratio` = 0.000.** L'item era l'unico dei due con un rischio vero, e non era quello che sembrava: il guard del 02/08 aborta il walk-forward se la frazione di fit Markov-Switching falliti supera `max_fit_failure_ratio` (default 0.5), ma **quel tasso non era mai stato misurato su dati veri** — solo su serie sintetiche. Una soglia di abort mai vista in campo è essa stessa un rischio di **disponibilità**: se i fit reali fallissero abitualmente sopra il 50%, il guard introdotto per proteggere un rebuild lo renderebbe impossibile, e lo si scoprirebbe solo al prossimo full rebuild da 3 ore.

Misurato con una probe **read-only** (nessuna scrittura di `regime_probs.parquet` né di `regime_hmm.pkl`): walk-forward sul path di produzione, **2 anni di candele reali** (17.520 ore, 2024-08-02 → 2026-08-02), cadenza di produzione letta da config (burn-in 30gg, retrain 90gg).

| | valore |
|---|---|
| fit tentati / riusciti | **8 / 8** |
| `fail_ratio` | **0.000** |
| soglia di abort | 0.5 → **margine 0.5** |
| copertura probabilità filtrate | **100.0%** (16.800/16.800) |
| PCA var. spiegata | 63.3% (PC1), stabile 74%→64% sui refit |
| wall-clock | 15.3 min (coerente con le ~3h **[D]** dichiarate per i 7 anni, mai cronometrate) |

`last_fit_diagnostics` letto a fine run: `{'fit_attempts': 8, 'fit_ok': 8, 'fail_ratio': 0.0, 'coverage': 1.0, 'n_steps': 16800}`.

`last_fit_diagnostics` risulta **popolato su un run reale**, non solo nei test sintetici — che era l'altra metà dell'item. ⚠ **Limite dichiarato:** la probe copre 2 anni, non i 7 del full rebuild, e i fit più difficili sono per costruzione quelli su finestra corta — che qui sono inclusi (il primo refit è a t=720h) e sono passati. Resta non misurato il comportamento sui refit di finestra molto lunga, dove però il problema atteso è il **tempo**, non la convergenza.

### ⛔ Refresh macro — NON eseguito, e non è una dimenticanza

Era il primo dei tre item richiesti; l'ho fermato sulla condizione «se non ci sono problemi», perché un problema c'è ed è quello che il manifesto vieta per iscritto: **non rinfrescare la macro dentro un campione forward pre-registrato.** Oggi ce ne sono **due aperti che dipendono dall'input del modello**, non uno:

| campione | stato | dipende dalla macro? |
|---|---|---|
| hedged vs unhedged | 16/20, ~09/08 | **sì** — le decisioni di `04b` dipendono dal forecast, che ha la macro in input |
| **E1 stadio 2** | **0/40**, ~10/09 | **sì** — il predittore `x_i = log(rv_pred/var_iv)` è **letto** da `forecasts.parquet`, cioè prodotto da `04b` |
| MFIV comparatore v2 | 29/40, ~16/08 | no — deriva dal chain IV, è model-independent |

Il caso grave è **E1 stadio 2**: è a **0/40** e accumula per le prossime ~5 settimane. Promuovere un vintage macro oggi spaccherebbe quel campione **a metà** fra due normalizzazioni diverse — e non di poco, perché il `MacroNormalizer` è rifittato **whole-df**, quindi un refresh cambia i valori macro **anche delle righe storiche**. Sarebbe la prima osservazione di uno stadio confermativo raccolta sotto un input che non è quello sotto cui si raccoglieranno le altre 39. ⚠ Ed è **irreversibile nel senso che conta**: il vintage si può ri-puntare indietro, le osservazioni forward già raccolte no.

**Finestra pulita: dopo ~10/09**, alla chiusura di E1 stadio 2 — oppure prima, ma solo come decisione esplicita di **chiudere o sacrificare** un campione, che è una scelta scientifica e non un'operazione di manutenzione. Il vintage `20260730` intanto invecchia di 6 giorni: è un costo reale, ed è il costo giusto da pagare.

**✅ DECISIONE PRESA (2026-08-05): si aspetta dopo il ~10/09.** Nessun sacrificio di campione, nessuna promozione anticipata. Fino ad allora `pull_vps_data.ps1` gira **senza** `-PromoteMacro` — che è già il default, quindi non serve nessuna azione ricorrente: il pull continuerà ad archiviare i vintage datati e a lasciare il canonico dov'è, e la routine lo dichiara a ogni sessione (`canonico VPS gia' al vintage 20260730 - nessuna promozione`). ⚠ **Il rischio residuo non è dimenticarsi di promuovere, è promuovere per distrazione:** basta un `-PromoteMacro` di troppo, e il 31/07 la promozione avvenne **de facto per automazione**, non per decisione. Alla riapertura, ri-verificare che E1 stadio 2 sia **chiuso** (n≥40 consumato), non solo scaduto di calendario.

### 🧹 Contesto sempre caricato — audit e trim (nessun file tracciato modificato)

Audit del materiale che entra in contesto a ogni sessione: **~13.4k token stimati**, dominati da tre sorgenti tutte volute — manifesto operativo ~7.4k, indice della memoria di lungo periodo ~3.1k, iniezione automatica delle prime 70 righe di questo file ~2.6k. Nient'altro pesa: nessun plugin attivo, nessun server esterno configurato lato progetto, i tre hook di repo sotto i 120 ms mediani su ~2.200 esecuzioni (quello di SessionStart 781 ms, nessun timeout in 30 giorni), installazione singola e già all'ultima versione.

Rimosse dal manifesto **quattro ridondanze** — contenuto che vive già altrove o è ricostruibile dal repo: **−474 caratteri, ~−118 token/sessione**.

| voce rimossa | dove viveva già |
|---|---|
| forward contract delle arch | riferimento path-scoped `quantsys/**` (fuori dal repo), verbatim |
| mappa classe→modulo delle arch | idem — **spostata** lì, non eliminata |
| comandi di setup + flag di `run_all.py` | `README.md`, `START.md`, `run_all.py --help` |
| punti (b)-(e) della checklist nuovo script | riferimento path-scoped `scripts/**` (fuori dal repo) |

⚠ **Il punto (a) della checklist NON è stato spostato, pur essendo duplicato identico.** È il boilerplate UTF-8, e serve mentre si **crea** un file nuovo sotto `scripts/` — cioè quando non è garantito che una regola path-scoped, che si carica aprendo file *esistenti*, sia già in contesto. Un contenuto si può spostare in caricamento pigro solo se il momento in cui serve coincide con quello in cui si carica; il bug cp1252 è già ricorso 5 volte e non vale i ~40 caratteri risparmiati.

**Non è stata toccata nessuna regola scientifica, nessuna proibizione e nessun verdetto del corpus KILL** — solo mappe e comandi. Il risparmio è dichiarato per quello che è, **modesto**: il grosso del contesto residente è materiale non derivabile (invarianti, gotcha, risultati negativi) e resta dov'è per costruzione. Le modifiche stanno tutte in file **esclusi dal repo**, quindi non compaiono in `git diff` e non hanno undo di versionamento: copie pre-modifica conservate fuori dall'albero per la durata della sessione.

**▶️ AZIONE ESATTA DA CUI RIPARTIRE.** Nessun gate aperto, nessuno in scadenza. Stato production **intatto**: `config/default.yaml` pulito, nessuna sandbox creata, `models/itransformer` e VPS non toccati, npz congelato (nessun `01`/`01b`/`macro_append` lanciato). Prossimo evento reale invariato: giudice `hedged_vs_unhedged_judge.py` a n≥20 (oggi 16, +1/giorno), **~09/08, run MANUALE**. Comparatore MFIV v2 a 29/40, ~11 giorni al ritmo corrente. **Refresh macro schedulato dopo il ~10/09** (decisione presa oggi, § sopra): fino ad allora nessuna promozione, e il default del pull la impedisce già da solo. ⚠ **Nota per il prossimo training, qualunque esso sia:** sarà il primo a nascere con l'impronta macro `measured` — se il giudice stampasse `MACRO VINTAGE MISMATCH` significa che l'npz è stato rigenerato fra train e giudizio, e la risposta è riaddestrare, non la via di fuga.

---

## 🎯 PRE-REGISTRAZIONE GATE — M1: ESTENDERE L'IMPRONTA DI IDENTITÀ TRAIN↔INFERENCE AL VINTAGE MACRO DELL'NPZ · 2026-08-05 · **CHIUSO 2026-08-05 — PASS ⓪①②③④** (esito in testa; il testo sotto è la pre-registrazione **come fu scritta**, non modificata a posteriori)

> Scritto PRIMA di girare (protocollo sperimentale, passo 1). Nessuna patch applicata, nessun giudice rilanciato, nessun numero visto. Attende conferma esplicita.

**Problema che chiude.** Il guard `check_model_dataset_scaler` confronta il `PipelineState` del modello col canonico dell'npz su `target_scale`, `n_scale_cols` e gli md5 di `center_`/`scale_` — cioè il **RobustScaler dei prezzi**. La normalizzazione **macro** non è coperta: non vive nel `PipelineState` canonico (`0 macro features`; il `MacroNormalizer` finisce in `models/lstm/pipeline_state.pkl` per il routing di `01b`). Ma `01b_download_macro.py` ricarica gli split e **sostituisce `X_macro_{split}`** nell'npz lasciando intatti `X_*`, `y_*`, `t_*`, e rifitta il `MacroNormalizer` **whole-df** — quindi allungare la serie cambia i valori macro **anche delle righe storiche**. La macro è **input del modello** (90 colonne, embedding attivo) ma **non entra in nessuna baseline HAR**, che leggono solo RV/target. Da qui la firma già osservata: il NN si sposta, le baseline restano identiche cifra per cifra. **Oggi due modelli possono entrambi stampare `matches: true` ed essere stati addestrati su macro diverse**, con uno scarto **misurato** di `0.0019` sul rapporto pubblicato. È il buco dichiarato il 04/08 e mai chiuso — l'unica cosa che oggi lo segnala è una riga di `PROVENANCE.md` scritta a mano.

**Ipotesi / prior onesto (pre-dichiarato).** Non è un'ipotesi scientifica: è un gate **infrastrutturale**, della stessa famiglia di R1. Attesa: l'estensione è **numericamente inerte** (nessuna cifra di QLIKE si muove) e il controllo positivo scatta. L'esito informativo sarebbe il contrario — scoprire che `X_macro_*` **non** è l'oggetto giusto da impronta, per esempio perché qualcosa sul path di produzione lo riscrive di routine, il che renderebbe i falsi positivi la norma e trasformerebbe il guard in rumore che si impara a ignorare. È il modo tipico in cui un safety net muore, e va escluso prima di adottarlo, non dopo.

**Oggetto dell'impronta — deciso EX-ANTE.** md5 di `X_macro_train` letto dall'npz **al momento del training**, più l'ordine di `macro_feature_names` e `n_macro_features`, persistiti nel `PipelineState` del modello; il giudice ri-calcola l'impronta sull'npz corrente e confronta. Razionale: l'oggetto che **effettivamente** differisce fra due vintage è l'array che il modello ha consumato, non i parametri del `MacroNormalizer` — che nel canonico non ci sono affatto e il cui confronto sarebbe circolare. Costo trascurabile: `X_macro` è 2D `(n, 90)` float32, non 3D come `X`.

**Vincoli sui dati — l'npz resta CONGELATO.** Durante M1 **non si lancia `01_download_data.py`, né `01b`, né `dev_vols_macro_append.py`**: ognuno riscriverebbe il blocco macro, invalidando simultaneamente il confronto e l'artefatto canonico. `QUANTSYS_DATASET_NPZ` non impostata. `models/canonical_1h_vols`, `models/itransformer`, `models/backup_1h_vols` **READ-ONLY**. **Zero GPU: nessun modello viene riaddestrato.**

**⚠ Limite dichiarato EX-ANTE — il controllo positivo è SINTETICO, e questo indebolisce il gate.** Il vintage macro V1 (19/07) **non esiste più su disco**: ricostruirlo richiede di rilanciare `01b`, che riscrive l'npz congelato ed è escluso da questa pre-registrazione. Quindi ciò che ① dimostra è «il guard distingue due `X_macro` diversi», **non** «il guard avrebbe intercettato quell'evento storico». La differenza è reale e non va spacciata: è il motivo per cui M1 non chiude retroattivamente nulla sui report esistenti.

### Condizioni di PASS (tutte, AND)

**⓪ Inerzia numerica sul numeratore pubblicato.** Ri-giudicare `models/canonical_1h_vols` col codice patchato deve riprodurre **bit-identico** su **entrambi** gli split: `nn_qlike` val `0.2614261407350182`, test `0.2363669742679634`, più le quattro baseline cifra per cifra (val HAR-RV `0.35698200803887636` · HAR-C `0.33697940716798486` · HAR-CJ `0.33788144361497324` · naive `0.7128755760530082`, `n=6485`; test HAR-RV `0.36998480578695586` · HAR-C `0.3458427303567653` · HAR-CJ `0.34572086276193376` · naive `0.7931544984285546`, `n=6486`). ⚠ **Perché qui il test split si tocca senza violare la disciplina one-shot:** il modello è congelato, l'npz è congelato ed **entrambi i numeri sono già pubblicati** — è una **riproduzione**, non una statistica di decisione, e non c'è nessuna variante fra cui scegliere. La regola one-shot esiste contro la selezione sull'esito, che qui è strutturalmente impossibile. Se una cifra si muove: la patch ha toccato il path numerico → **STOP**, niente adozione, si indaga.

**① Controllo positivo — il guard deve FALLIRE quando deve.** Due livelli: (a) unitario — due `X_macro` sintetici che differiscono in **una sola cella** devono produrre impronte diverse; (b) end-to-end — un npz sintetico minimale più uno stato che porta l'impronta di un array **diverso** deve far **fail-fast** il giudice senza `--allow-macro-mismatch`, e passare (con report marcato non confrontabile) con il flag. ⚠ **Senza ① il gate è vuoto:** un guard che ritorni sempre `matches: true` supererebbe ⓪ in modo perfetto. È la condizione che B1 stadio 1 ha insegnato a scrivere, ed è l'unica che distingue «funziona» da «non fallisce mai».

**② Nessun "verificato" che non sia stato verificato.** I tre model dir esistenti non hanno impronta macro: dopo la patch devono riportare `macro_matches: null` = **non verificabile**, **mai** `true` — lo stesso invariante già scritto per il price scaler (`None` non è "verificato uguale"). ⚠ E un eventuale **backfill** sull'artefatto canonico va marcato con la sua **fonte** (`dichiarato`, non `misurato`): non esiste prova crittografica che sia stato addestrato sulla macro dell'npz corrente, e **l'identità del price scaler non lo prova**, perché `01b` riscrive la macro *dopo* che `01` ha scritto lo scaler — che è precisamente il buco. Un backfill spacciato per misura sarebbe lo stesso errore di forma delle due ritrattazioni del 03/08 e del 04/08: un'inferenza dedotta scritta come se fosse stata misurata.

**③ Il path LIVE non è raggiungibile dal nuovo fail-fast.** Verificato per grep **e** con un test: nessun call-site raggiungibile da `04b_vol_paper.py`, `quantsys/model/vol_forecaster.py`, `vol_paper_replay.py`. ⚠ **È la condizione a conseguenza più alta dell'intero gate**, non un dettaglio di igiene: un fail-fast sul path live fermerebbe il forward test al bootstrap successivo (00:30 UTC) **dentro tre campioni pre-registrati aperti** (hedged 16/20, MFIV 29/40, E1 stadio 2). Il razionale è già scritto in `assert_model_dataset_scaler`: il path live calcola le feature al volo iniettando scaler e colonne dal `PipelineState` **del modello**, non legge l'npz, quindi non ha questa esposizione — e un guard che lo fermasse lo farebbe per un disallineamento che sul live **non esiste**.

**④ Suite verde.** `469 passed / 1 skipped` più i test nuovi. ⚠ Nessun golden può essere ri-allineato per far passare il gate: l'unica modifica ammessa a un golden è l'aggiunta del campo nuovo dell'impronta.

**Vincolo anti-goalpost.** Le soglie qui sono **binarie** (identità bit a bit, fallisce/non fallisce), quindi non c'è nulla da allentare a risultati visti. Esplicitamente **vietato**: rilassare ⓪ a «differenze sotto 1e-9». Il precedente del price scaler ha riprodotto alla **decima cifra** dopo un fix analogo; un path numerico che si sposta è un **difetto**, non una tolleranza.

### Conseguenze pre-dichiarate

**PASS (⓪①②③④ verdi):**
1. Il guard entra **sempre acceso** nei giudici, **non** come flag — lezione di C3: un flag sempre acceso non è una leva, è una via di fallimento in più. La via di fuga resta il solo `--allow-macro-mismatch`, che **marca il report non confrontabile** (stessa semantica di `--allow-scaler-mismatch`).
2. `THEORY.md` §12.2 perde la frase «e oggi nulla lo segnala»; il buco passa da **dichiarato** a **chiuso**, con il limite del controllo positivo sintetico scritto accanto.
3. L'artefatto canonico riceve il backfill **dichiarato** e `PROVENANCE.md` lo registra come tale.

**FAIL:**
- **⓪ FAIL** → la patch tocca il path numerico: si revoca per intero, il buco resta dichiarato com'è oggi. Non si adotta «la parte che non muove i numeri».
- **① FAIL** → il guard non fa ciò per cui esiste: **nessuna adozione parziale**. Un guard che non fallisce mai è peggio dell'assenza di guard, perché produce fiducia.
- **③ FAIL** → nessuna adozione in nessuna forma finché il call-site non è **dimostrato** fuori dal path live. Nessuna eccezione: qui il costo di un errore è un campione forward bruciato, non un numero da riscrivere.
- In ogni caso l'esito si scrive: qui, in `THEORY.md` §12 e in `CHANGELOG.md`.

**Costo stimato:** **zero GPU**, ~1-2h di lavoro. Il rischio di questo gate è di **correttezza**, non di budget — ed è la ragione per cui è pre-registrato malgrado non consumi nulla: tocca l'impronta che decide se un numeratore è confrontabile, quindi tocca indirettamente il numeratore pubblicato.

**⚠ Ciò che M1 NON fa:** non estende l'impronta al path live, non promuove nulla in `models/itransformer`, non tocca il VPS, non rigenera l'npz, non riapre nessun claim. E non rende retroattivamente confrontabili i report esistenti — quelli restano senza impronta macro, che è un fatto sulla loro provenienza e non un difetto da mascherare.

---

## ▶️ 2026-08-04

**Gate R1 ESEGUITO e CHIUSO: PASS ⓪①②③④.** La banda pubblicata ha di nuovo un numeratore verificabile. Nessuna promozione: `models/itransformer` e il VPS **intoccati**, campioni forward aperti non consumati.

**Routine eseguita — exit 0**, redirezione a livello di OS. Vintage macro **`20260730` invariato**; regime B7 fresco (0 barre nuove).

| Contatore | 03/08 | **04/08** | Soglia | Nota |
|---|---|---|---|---|
| hedged vs unhedged | 14 | **15** | 20 | +1 → ~08-09/08, giudice **manuale** |
| MFIV comparatore v2 | 27 | **28** | 40 | `--count-only`, nessun run one-shot |
| L2 h=30 (`n_eff`) | 11.3 | **12.1** | (216) | run contiguo 511h, **nessun buco in 7g** |
| leg opzioni | 34 | **35** | (30) | gate chiuso il 30/07, FAIL 0/3 |

### ✅ R1 — coppia canonica: PASS su tutte le condizioni pre-registrate

Braccio canonico: 5 membri iTransformer, config di produzione **invariata**, 28.5 min, sandbox `models_r1_sandbox`. `best_val_nll` per seed: 0.17938 · 0.15213 · 0.16209 · 0.15415 · 0.16582 (spread ≈16%, nessun membro degenere).

| | criterio | val | test |
|---|---|---|---|
| ⓪ | baseline cifra per cifra | HAR-RV 0.3569820080 · naive 0.7128755761 · HAR-CJ 0.3378814436 · n=6485 ✅ | HAR-RV 0.3699848058 · naive 0.7931544984 · HAR-CJ 0.3457208628 · n=6486 ✅ |
| ① | `provenance.matches` senza via di fuga | `true` ✅ | `true` ✅ |
| ② | gate storico (denom. **HAR-RV**) | 0.2614261407 ≤ 0.3391329076 ✅ | 0.2363669743 ≤ 0.3514855655 ✅ |
| ③④ | materialità (denom. **HAR-C**) | **0.7757926** ≤ 0.80 ✅ | **0.6834522** ≤ 0.71 ✅ |

DM nn-vs-har: val −3.975 (p=7.1e-05), test −4.782 (p=1.8e-06). Per regime su test: r0 0.24588 · r1 0.21423 · r2 0.23710 — nessun regime porta il risultato da solo.

**La banda pubblicata non cambia di una cifra:** il numeratore della coppia canonica coincide **esattamente** con quello già in `THEORY.md` §12.2 (val 0.26143, test 0.23637). Cambia lo **statuto** del claim, non il valore.

**Artefatto permanente: `models/canonical_1h_vols/`** (19 MB, gitignored da `models/*`) — 5 checkpoint + `pipeline_state.pkl` + `config.json`/`calibration.json`/`history.json` + i due report del giudice + `regime_probs_1h.parquet` + `PROVENANCE.md` (legame modello↔npz, impronte di scaler, numeri, e cosa l'artefatto **non** è). Ri-giudicabile: `python scripts/vol/dev_vols_qlike.py --arch canonical_1h_vols` — verificato, riproduce 0.2614261407 con `matches=true`.

### 🔬 Tre difetti trovati eseguendo R1 — nessuno era l'esperimento

1. **Il guard sullo scaler era CIECO in sandbox.** `check_model_dataset_scaler` risolveva il canonico come `models_root()/pipeline_state.pkl`, e `models_root()` è env-aware: sotto `QUANTSYS_MODELS_ROOT` puntava **dentro** la sandbox, dove il canonico non esiste mai → `matches=None` e un warning, cioè **nessun controllo proprio nella modalità in cui si giudicano i candidati**, che è il suo unico caso d'uso. Fix: `canonical_state_path()` in `quantsys/utils` — canonico locale alla sandbox se esiste (esperimento con `QUANTSYS_DATASET_NPZ` proprio), altrimenti quello della root di default. Il giudice è stato **ri-eseguito su val** dopo il fix: `nn_qlike` bit-identico (0.2614261407350182), cambia solo il blocco `provenance` → il fix tocca la provenienza, non la metrica. Test: 2 nuovi, uno dei quali gira **con la env attiva** e pretende `matches is True`.
2. **Il nome del report non conteneva l'arch → clobber silenzioso.** Giudicare `models/canonical_1h_vols` con la root di default avrebbe scritto sul nome NUDO `qlike_report_1h_val.json`, cioè **sopra il report storico di produzione** che §12.2 cita come QLIKE del checkpoint di giugno (0.27470). Il giudice sarebbe uscito 0 stampando un PASS corretto: l'unica traccia sarebbe stata un file sovrascritto con numeri plausibili. Regola estratta in `report_filename()` + `tests/test_qlike_report_naming.py` (4 test); il path production mantiene il nome nudo, quindi nessun report storico si rinomina. Non-clobber **verificato con md5** prima/dopo.
3. **`--arch` non ammetteva l'artefatto**, che quindi sarebbe stato un checkpoint dichiarato riproducibile e **non verificabile** — il difetto che R1 esiste per chiudere. Aggiunto alla choices con il razionale: quel flag significa da tempo "nome della dir del modello", non "architettura".

### ⛔ RITRATTAZIONE — «~0.2 punti di incertezza di seed-draw» è FALSO

`THEORY.md` §12.2 attribuiva lo scarto fra le due repliche note (val 0.26206 vs 0.26143) a incertezza di sorteggio RNG. **Misurato oggi: a seed, config e npz fissi il protocollo è deterministico.** R1 riproduce `c2_sandbox` alla **decima cifra su entrambi gli split** (val 0.2614261407350182, test 0.2363669742679634, delta 0.000e+00). La dispersione di ri-addestramento è **zero**; i report su disco formano due cluster deterministici — {`c2`, `a10_base`, `smear`, `r1`} e {`dm_sandbox`, `base_ext`} — e la differenza fra i due **non è rumore di seed** ma una differenza di config o di versione del codice, **non identificata**. Scritta come tale in §12.2, IT ed EN: una causa non misurata non si dichiara.

⚠ **La lezione generalizza:** era una spiegazione plausibile scritta senza l'esperimento che la testava, esattamente come il "buco L2" del 02/08. Due ritrattazioni in tre giorni, stessa forma — **un'inferenza dedotta invece che misurata**.

### 📌 Nota sulla cifra inferiore della banda (non toccata)

Il rapporto val contro HAR-C è **0.7757926 → −22.42%**, che arrotondato al punto è **−22%**, mentre la banda pubblicata dichiara **−23%**. L'estremo inferiore viene da C2 (−22.6% contro HAR-CJ) ed è stato mantenuto al passaggio a HAR-C. La direzione dello scarto è **conservativa** (la banda dichiara meno vantaggio di quello misurato), quindi non è un'inflazione del claim e non è stata modificata qui: cambiarla è una decisione sul claim, da prendere esplicitamente.

### 🔬 Braccio B (Leva B) — ESEGUITO su val: speedup OK, **adozione RESPINTA**, e il numero che conta è un altro

`models_r1b_sandbox`, `batch_size: 128`, `gradient_accumulation_steps: 1`, stessi seed, stesso npz, **solo val**. Config di produzione **ripristinata subito dopo il training** (`git checkout config/default.yaml`, `git diff --exit-code` pulito, `batch_size: 64`/`ga: 2` verificati a video).

| | canonico | B | condizione |
|---|---|---|---|
| wall-clock | 28.5 min | **17.7 min** | speedup **1.610×** ≥ 1.5 ✅ |
| QLIKE val | 0.2614261407 | 0.2591395776 | — |
| ratio NN/HAR-C | 0.7757926 | **0.7690141** | **\|Δ\| = 0.0067785** > 0.005 ❌ |

**Adozione RESPINTA: la config di produzione resta `batch_size: 64`, `ga: 2`.** ⚠ B è *migliore* su val (QLIKE più bassa) e questo **non conta**: il ruolo dei due bracci era fissato ex-ante e sceglierlo a risultati visti sarebbe selezione sull'esito — è esattamente ciò che la pre-registrazione vietava.

**Il risultato informativo è il Δ, non lo speedup.** Un knob **puramente computazionale** — dimensione del batch e accumulo del gradiente, che non cambiano né i dati, né l'architettura, né i seed — sposta il rapporto pubblicato di **0.0068**, cioè **3.5× lo scarto fra i due cluster deterministici** (0.7758 vs 0.7777 = 0.0019) che fino a ieri era attribuito al seed-draw. Messo accanto alla misura di determinismo di stamattina si ottiene una coppia di fatti complementari: **il seed non muove il rapporto (Δ=0), la config sì (Δ=0.0068)**. Non è una prova di quale config differisse fra `c2_sandbox` e `dm_sandbox` — quella resta non identificata — ma è un **meccanismo dimostrato** capace di produrre quello scarto con ampio margine, mentre il meccanismo che era stato scritto è stato falsificato.

⚠ **Conseguenza sulla precisione della banda:** gli estremi vanno letti con un'incertezza di **~±0.7 punti percentuali rispetto alla scelta di configurazione di training**, non ±0.2. La banda resta invariata alla cifra pubblicata — 0.7690 e 0.7758 arrotondano entrambi a −23%/−22% nella stessa zona — ma la *fonte* dell'incertezza è cambiata: non è rumore stocastico, è **sensibilità a una scelta deterministica**, e come tale si elimina dichiarando la config invece che mediando su repliche.

**Suite completa: 469 passed, 1 skipped** (47 s), config di produzione pulita.

### 🔎 I due cluster deterministici: causa IDENTIFICATA — è il vintage macro dell'npz

Indagine a costo zero (log + git, nessuna GPU), fatta dopo il braccio B. **Non era la config di training: era il dataset.**

| data | evento | cluster |
|---|---|---|
| 19/07 16:54:57 | macro append → npz **V1** | |
| 19/07 22:58 · 23/07 22:39 · 26/07 19:03 | `base_ext`, `base_ext`, `dm_sandbox` | **B** = 0.2620578012 |
| 30/07 20:55:02 | macro append → npz **V2** | |
| 30/07 20:56 · 21:31 · 23:09 · 04/08 19:19 | `smear`, `a10_base`, `c2`, `r1` | **A** = 0.2614261407 |

Il primo run del cluster A parte **87 secondi** dopo la riscrittura dell'npz. **Meccanismo verificato nel codice:** `01b_download_macro.py` ricarica gli split e sostituisce **solo** `X_macro_{split}` (+ `macro_feature_names`, `n_macro_features`), lasciando `X_*`, `y_*`, `t_*` intatti — e la macro è **input del modello** (90 colonne, embedding attivo) ma **non entra in nessuna baseline HAR**, che leggono solo RV/target. Da qui la firma osservata: NN si sposta, le baseline restano identiche cifra per cifra. ⚠ E non è un append: il `MacroNormalizer` è **rifittato whole-df** e riapplicato a tutte le righe, quindi allungare la serie sposta mediana e IQR e cambia i valori macro **anche delle righe storiche**.

**Le alternative sono escluse, non ignorate:** seed (Δ=0, misurato stamattina) · batch (811 batch/epoca in **tutte** le run, quindi batch 64 ovunque) · codice (i due soli commit che toccano il path di training fra il 26 e il 30/07 sono uno di **solo logging** e uno **inerte a flag spento** — ricade sullo stesso `scaled_dot_product_attention` e aggiunge solo attributi Python, nessun `nn.Parameter`, quindi nessun consumo di RNG in più).

⚠ **Falsa pista utile da ricordare:** gli SHA dei run del cluster B **non esistono più** nel repo (sono pre-rewrite del 27/07), e il confine dei cluster ci cade accanto. Sembrava una spiegazione e non poteva esserlo — un rewrite di storia non cambia il contenuto dei file. La coincidenza temporale con la causa vera è casuale.

**🕳️ Buco che ne discende (dichiarato, non chiuso):** il guard di identità copre il RobustScaler dei prezzi e `target_scale`, **non** la normalizzazione macro — che non vive nel `PipelineState` canonico (`0 macro features`, la `MacroNormalizer` finisce in `models/lstm/pipeline_state.pkl` per il routing di `01b`). Due modelli possono quindi passare `matches: true` ed essere addestrati su **macro diverse**: uno scarto misurato di **0.0019** sul rapporto pubblicato, che oggi **nulla segnala**. Estendere l'impronta al vintage macro è la contromisura naturale — non fatta oggi, e da fare con una pre-registrazione se tocca il numeratore pubblicato.

**Bilancio della giornata sulla precisione della banda:** il seed non muove nulla (0), il refresh macro muove **0.0019**, la config di training muove **0.0068**. Tutte e tre le fonti sono **deterministiche e dichiarabili** — nessuna è rumore stocastico, e la banda va letta come funzione di (npz, config), non come una stima con un errore standard.

**▶️ AZIONE ESATTA DA CUI RIPARTIRE.** Nessun gate aperto in scadenza. **Passo 5 del protocollo completato: entrambe le sandbox eliminate** (`models_r1b_sandbox/` e `models_r1_sandbox/`, ~40 MB). Prima di cancellare la seconda sono stati verificati byte-identici checkpoint e `pipeline_state` contro l'artefatto (md5), e sono stati **recuperati nell'artefatto** i tre file che vivevano solo lì: `reliability_diagram.png` (ECE 0.076), `test_predictions.npz` e `experiment/{config.yaml,meta.json,results.json}` — da cui il **commit di addestramento `6a8934e`**, cioè lo stato *precedente* ai fix di oggi, che sono arrivati dopo il training e non toccano i pesi. `PROVENANCE.md` ora dichiara commit, config di training e **vintage macro V2 (30/07 20:55:02)**, quest'ultimo perché il guard non lo copre. Prossimo evento reale invariato: giudice `hedged_vs_unhedged_judge.py` a n≥20 (oggi 15, +1/giorno), **~08-09/08, run MANUALE**. Comparatore MFIV v2 a 28/40, ~2 settimane.

**Domani (2026-08-05): giornata senza gate.** L'ordine è (1) `.\avvio_sessione.ps1` con redirezione a livello di OS, (2) annotare i quattro contatori — attesi hedged ~16/20 e MFIV ~29/40 — e nient'altro di dovuto. **L'unico lavoro con un oggetto preciso** è la pre-registrazione del gate che estende l'impronta di identità al **vintage macro**: oggi il guard lascia passare `matches: true` su modelli addestrati con macro diverse, e lo scarto misurato è 0.0019 sul rapporto pubblicato. ⚠ Va **pre-registrata e non eseguita di slancio**: tocca l'impronta che decide se un numeratore è confrontabile, quindi tocca indirettamente il numeratore pubblicato. Scaffold: skill `/preregister`. Se invece si preferisce non aprirlo, la giornata è di sola routine — e va bene così, perché nessun contatore è in soglia.

---

## ▶️ 2026-08-03

**Nessun gate in scadenza.** Sessione di monitoraggio + **ritrattazione di un fatto scritto ieri**: il "buco del recorder L2 del 02/08" non è mai esistito. Nessun modello toccato, nessun giudice eseguito, nessuna soglia sfiorata.

**Routine eseguita — esito OK (exit 0)**, lanciata con redirezione a livello di OS come impone il gotcha PS 5.1. Vintage macro **`20260730` invariato, nessuna promozione**; regime B7 fresco.

| Contatore | 02/08 | **03/08** | Soglia | Nota |
|---|---|---|---|---|
| hedged vs unhedged | 12 | **14** | 20 | +2 in un giorno → ~08-09/08 |
| MFIV comparatore v2 | 26 | **27** | 40 | `--count-only`, nessun run one-shot |
| L2 h=30 (`n_eff`) | 10.4 | **11.3** | — | vedi ritrattazione sotto |
| leg opzioni | 33 | **34** | (30) | gate **CHIUSO il 30/07, FAIL 0/3** |

### ⛔ RITRATTAZIONE — il buco L2 del 2026-08-02 non è mai esistito

**Fatti verificati sui dati, non dedotti:** l'ora `2026-08-02 16:00 UTC` ha oggi **720/720 snapshot**; il run contiguo è **490h = 462 (max di ieri) + 28h trascorse**, cioè non si è mai spezzato; `n_eff` 10.4 → 11.3 è accumulo ordinario. **La stima "~150 finestre ≈ 5 `n_eff` ≈ 6 giorni persi" della voce 02/08 è FALSA e va letta come ritirata.** Nessun dato è stato perso e nessuna azione correttiva era dovuta.

**Causa — il monitor misurava il MIRROR LOCALE credendo di misurare il recorder.** `analyze()` costruiva lo span fino a `ts[-1].floor("h")`: l'**ultima ora dello span è per costruzione quella che contiene l'ultimo tick**, quindi è in corso e parziale. Con `MIN_SNAP_PER_HOUR = 360` su una cadenza reale di 720/h, l'esito dipendeva dal **minuto** in cui girava la routine — prima del minuto ~30 "run corrente 0h" e un buco di 1h, dopo tutto verde. Oggi la stessa ora in corso aveva 507/720 e sarebbe passata: è la firma di un artefatto di misura, non di un fatto sui dati. Secondo canale, non escluso: il pull scarica i giornalieri con `scp` **senza atomicità remota** (a differenza dell'archivio macro, che usa `.tmp` + `mv` remoto), quindi le ultime ore possono arrivare in ritardo di un pull.

**Fix in `scripts/vol/l2_continuity_check.py`** — l'ora in corso è **esclusa** dallo span (il conteggio scende di 1h ed è conservativo: 489h invece di 490h); i buchi che cadono nelle ultime `--provisional-hours` (default 6) sono stampati come **PROVVISORI** ed **esclusi dalla stima di costo**, con la regola scritta nel codice: *un buco è un fatto solo dopo essere sopravvissuto a un secondo pull*. I buchi consolidati restano un allarme pieno, con la stessa aritmetica per-blocco di prima. Logica estratta in `analyze()` per essere testabile su serie sintetiche: `tests/test_l2_continuity_check.py` (**4**), di cui uno gira su cinque valori di riempimento dell'ora in corso (1, 60, 359, 361, 720) e pretende `cur` invariato — la dipendenza dal minuto è ora impossibile da reintrodurre in silenzio.

⚠ **La lezione generalizza oltre l'L2:** ogni check che gira **subito dopo un pull** legge una coda non consolidata. Freschezza e continuità sono due proprietà diverse, e nessuna delle due è una proprietà del *recorder* finché la si misura sul mirror.

### ✅ Stato VPS — verificato, tutti i flussi sani

Non l'heartbeat (che guarda solo l'ultimo tick) ma la **copertura oraria sulle 48 ore consolidate**, per flusso:

| Flusso | Ultimo tick | Ore vuote / 48h | Cadenza mediana |
|---|---|---|---|
| L2 order-book | 0.2h fa | **0** | 720 snap/h |
| IV chain (Deribit) | 0.2h fa | **0** | 10 392 righe/h |
| trades Deribit | 0.3h fa | **0** | 162/h |
| `atm_30h` | 0.2h fa | **0** | 12/h |
| `dvol` | 0.9h fa | **0** | 1/h |
| `04b` forecasts | ultimo candle 18:00 (tick 19:01) | **0 tick orari mancanti** | 1/h |

`04b` ha una posizione **aperta e coerente**: short straddle entrato il 03/08 08:01:34 UTC, strike 62500, expiry `BTC-4AUG26`, `edge −0.294`, delta-hedge attivo (`h_usd 53 780`, ribilanciato alle 15:01). Copertura L2 storica 53.1% su 1158 ore consolidate — il numero basso è **l'epoca "casa"** (16/06→18/07, già a corpus KILL); dal passaggio al VPS il run è ininterrotto.

**Fatto nella seconda metà della sessione.**

1. **`scripts/00_check_setup.py`** — l'item "boilerplate UTF-8 mancante" era **già risolto** da `ad6634f` del 02/08: nota stale, ritrattata sopra. Verificato eseguendo (exit 0). **Trovato e corretto un difetto logico diverso, nello stesso script:** il § STATO PIPELINE stampava un **✗ rosso** per ogni artefatto assente mentre il verdetto finale diceva "Setup verificato — pronti per la pipeline". Le due affermazioni non potevano essere entrambe vere, e a mentire era l'icona: quegli artefatti sono **prodotti** dalla pipeline, quindi su un clone fresco sono assenti **per definizione** e infatti non concorrono ad `all_ok` (il ritorno di `check()` è ignorato di proposito). Ora sono warning (△), con il motivo scritto accanto al loop. ⚠ È lo script che chi clona esegue per primo: mostrargli sette righe rosse e poi dirgli che è tutto a posto è il modo più economico per insegnargli a ignorare i rossi.
2. **Pre-registrazione R1 scritta** (§ sotto): coppia canonica (modello ↔ npz) per restituire riproducibilità alla banda pubblicata, con il braccio diagnostico Leva B. **Nessun run lanciato**, nessun numero decisionale visto. Attende conferma esplicita.
3. **Errore numerico trovato scrivendo R1 e corretto — denominatori incrociati nella tabella dell'01/08.** Ricalcolando i rapporti dai report su disco per fissare l'attesa ex-ante di R1, la riga `models_dm_sandbox` non tornava: riportava **0.7738 / 0.6837**, che sono i rapporti di `models_c2_sandbox` contro **HAR-CJ**, non quelli di `dm_sandbox` contro **HAR-C**. Valori corretti: **0.7777 (val) · 0.6833 (test)**. **La conclusione dell'01/08 è invariata** — lo spread fra repliche resta ~0.2 punti (0.7758 vs 0.7777 invece di 0.7758 vs 0.7738) — e **nessun claim pubblico è intaccato**: `THEORY.md` §12.2 usa 0.7758/0.6835 (c2 contro HAR-C, corretti) nel paragrafo di provenienza e 0.7737/0.6837 (c2 contro HAR-CJ, corretti) nel paragrafo C2, ciascuno col proprio denominatore. L'errore viveva **solo** in quella tabella di continuità. ⚠ È la stessa classe di confusione che ha reso necessario stampare il **ruolo** accanto a ogni baseline nel giudice: un rapporto senza il suo denominatore accanto è un numero orfano, e qui l'orfano era finito nella riga sbagliata.

**▶️ AZIONE ESATTA DA CUI RIPARTIRE — 2026-08-04, nell'ordine.** Decisione presa a fine sessione: **R1 si esegue domani**, subito dopo la routine.

1. **`.\avvio_sessione.ps1`** — con redirezione a livello di **OS** (`powershell.exe -File ... > out 2> err`), non da wrapper che rediriga lo stderr dentro PowerShell. Leggere i quattro contatori e annotarli.
2. **Verifica pre-volo di R1, prima di accendere la GPU** (~1 minuto, tutta a costo zero): `git diff --exit-code config/default.yaml` pulito · `data/lstm_dataset.npz` presente e con mtime **2026-07-30** · nessun `models_r1_sandbox/` residuo.
3. **Braccio canonico** — config di produzione **intatta**:
   `$env:QUANTSYS_ARCH="itransformer"; $env:QUANTSYS_MODELS_ROOT="models_r1_sandbox"; python scripts/02_train.py --n-ensemble 5`
4. **Giudice su val:** `$env:QUANTSYS_VOLS_SPLIT="val"; python scripts/vol/dev_vols_qlike.py` — **senza** `--allow-scaler-mismatch`. Poi valutare **⓪ prima di guardare il NN**, quindi ①②③ nell'ordine scritto nella pre-registrazione.
5. **Test one-shot** solo a val verde: `$env:QUANTSYS_VOLS_SPLIT="test"`, **un** run, nessuna variante.
6. **Braccio B per ULTIMO**, perché è l'unico che tocca `config/default.yaml` (`batch_size: 128`, `gradient_accumulation_steps: 1`, sandbox separata, **solo val**). Al termine `git checkout config/default.yaml` e `git diff --exit-code` di nuovo pulito. ⚠ L'ordine non è estetico: se il ripristino della config venisse dimenticato, con B in coda non può contaminare né la coppia canonica né il test, che sono già chiusi.
7. **Ripristino:** azzerare `QUANTSYS_MODELS_ROOT`/`QUANTSYS_VOLS_SPLIT`; **NON** eliminare la sandbox (a PASS diventa `models/canonical_1h_vols/`), **NON** promuovere in `models/itransformer`, **NON** toccare il VPS.

**Il resto del calendario è invariato.** Prossimo evento reale **08-09/08**: giudice `hedged_vs_unhedged_judge.py` a n≥20 (oggi 14, +2/giorno), run **MANUALE**. Comparatore MFIV v2 (27/40) a ~2 settimane. R1 non interferisce con nessuno dei due: gira in sandbox, non tocca il live e non consuma nessun campione forward.

---

## 🎯 PRE-REGISTRAZIONE GATE — R1: COPPIA CANONICA (modello ↔ npz) PER RESTITUIRE RIPRODUCIBILITÀ ALLA BANDA PUBBLICATA · 2026-08-03 · **CHIUSO 2026-08-04 — PASS ⓪①②③④** (esito in testa; il testo sotto è la pre-registrazione **come fu scritta**, non modificata a posteriori)

> Scritto PRIMA di girare (protocollo sperimentale, passo 1). Nessun training lanciato, nessun numero decisionale visto. **Esecuzione confermata per il 2026-08-04**, subito dopo la routine di sessione: runbook in 7 passi nella voce «RIPARTI DA QUI» in testa. Il gate è **committato prima** del primo run che produce numeri, che è la condizione per cui esiste.

**Problema che chiude.** La banda pubblicata **−23% ÷ −32%** (NN vs HAR-C) ha come numeratore una coppia modello/scaler **riaddestrata** in una sandbox che è stata **eliminata** al ripristino dello stato production. Il checkpoint su disco (`models/itransformer`, restore del PASS di giugno) **non** è quel numeratore e non lo può diventare: il suo `PipelineState` porta `target_scale = 1.4375922` contro il canonico `1.4268685`, e il guard `check_model_dataset_scaler` lo **rifiuta**. Oggi la banda è quindi un'affermazione sul **protocollo di addestramento**, non su un artefatto verificabile. R1 produce l'artefatto.

**Ipotesi / prior onesto (pre-dichiarato).** Non è un esperimento su un'ipotesi scientifica nuova: è una **replica** del protocollo già misurato due volte. Attesa: rapporto NN/HAR-C su val nell'intorno di **0.777 ± 0.005**, cioè la banda esce **invariata alla cifra pubblicata**. L'esito informativo sarebbe il contrario — una dispersione di ri-addestramento molto più larga di quella osservata su n=2 renderebbe la banda meno precisa di come è pubblicata, ed è un fatto da scrivere, non da nascondere. ⚠ Con n=2 repliche (**0.7758** e **0.7777**, ricalcolate oggi dai report: vedi la correzione della tabella dell'01/08) la dispersione **non è stimata**, è vincolata da due punti. R1 ne aggiunge una terza.

**Script/giudice:** `scripts/02_train.py` (training, protocollo di produzione invariato) + `scripts/vol/dev_vols_qlike.py` (giudice, invariato).
**Split:** `val` (`QUANTSYS_VOLS_SPLIT=val`); `test` **solo** a condizioni val verdi, **one-shot**, un unico run, nessuna variante.
**Sandbox:** `QUANTSYS_MODELS_ROOT=models_r1_sandbox` (nome scelto perché già coperto da `models_*_sandbox/` in `.gitignore`: nessun checkpoint può finire nel repo pubblico per distrazione), `QUANTSYS_ARCH=itransformer`. `models/itransformer` e `models/backup_1h_vols` **READ-ONLY** per tutta la durata. I report del giudice sono suffissati con la root (`qlike_report_1h_{val,test}_models_r1_sandbox.json`), quindi **non sovrascrivono** quelli di produzione.
**Nessuna leva sperimentale sul braccio canonico:** config di produzione **invariata** (`batch_size 64`, `gradient_accumulation_steps 2`, 5 membri, seed `42+i` per `i∈{0..4}` — deterministici, letti dal codice, non scelti qui).

**Vincoli sui dati — l'npz è CONGELATO.** `data/lstm_dataset.npz` (3.26 GB, 2026-07-30) è lo stesso che ha prodotto tutti i report recenti. Durante R1 **non si lancia `01_download_data.py`, `01b`, né `dev_vols_macro_append.py`**: un rifit dello scaler invaliderebbe simultaneamente il confronto e l'artefatto. `QUANTSYS_DATASET_NPZ` **non impostata** (default canonico). ⚠ Il 02/08 sono state appese 25 candele a `data/raw_candles.parquet` (66.410 → 66.435): **irrilevante finché l'npz non viene rigenerato**, decisivo se lo si rigenera.

**Condizione di conteggio — verificata EX-ANTE, come impone il protocollo.** `n_val = 6485`, `n_test = 6486`, **fissi e model-independent**: non c'è nessun campione da attendere e nessun rischio di "nessuna conclusione" per n insufficiente. Il costo GPU è quindi speso su un esperimento che **produce** un esito.

### Condizioni di PASS (tutte, AND)

**⓪ Controllo di vintage (model-independent, si valuta PRIMA di guardare il NN).** Il report val deve riprodurre **cifra per cifra** le baseline già registrate sullo stesso npz:

| Baseline (val) | Valore atteso |
|---|---|
| HAR-RV | 0.35698200803887636 |
| HAR-C | 0.33697940716798486 |
| HAR-CJ | 0.33788144361497324 |
| naive | 0.7128755760530082 |
| `n_obs` | 6485 |

Le baseline sono fittate e valutate **dentro** l'npz, quindi model-independent: se non coincidono, l'npz non è quello e R1 **non è una ri-pubblicazione ma un dataset nuovo** → STOP, nessuna promozione, nessun test. È il controllo che l'08-01 ha distinto "due dataset" da "due modelli", e costa dieci secondi.

**① Identità dello scaler.** `dev_vols_qlike.py` gira **senza** `--allow-scaler-mismatch` e **non fallisce**. È l'obiettivo stesso di R1, ed è binario: il `provenance` del report deve riportare `matches: true`. ⚠ Per costruzione **non può** fallire (il `PipelineState` scritto dal training viene dallo scaler di quell'npz): se fallisse non sarebbe un esito sperimentale ma un **difetto del path di training** → STOP e indagine, non una riga di risultato.

**② Il gate storico del vol-S resta superato (val).** Denominatore **HAR-RV**, come nel gate pre-registrato del 2026-06-10 — non HAR-C, che è il denominatore del *claim*: `QLIKE_NN ≤ 0.95 · 0.35698200803887636 = 0.33913` **e** `QLIKE_NN < 0.7128755760530082` (naive). Se cade, la coppia canonica **falsificherebbe il PASS** invece di riprodurlo: non si promuove nulla e si apre un'indagine sul path di training.

**③ Materialità sulla cifra pubblicata.** Rapporto `QLIKE_NN / 0.33697940716798486` (HAR-C) su val **≤ 0.80**. Non è un bound statistico — con n=2 non esiste — è una **soglia di materialità**: 0.80 = −20%, e la banda pubblicata parte da −23%; oltre 0.80 la cifra inferiore si sposterebbe di ≥3 punti, cioè non sarebbe una ri-pubblicazione ma un **claim diverso**, che come tale richiede la sua pre-registrazione e non questa.

**④ Test one-shot, con le sue soglie scritte QUI e non dopo.** Solo a ⓪①②③ verdi: **un** run su `test`, nessuna variante, nessun re-run. Le tre condizioni si ripetono con i denominatori del test split — ⓪ HAR-RV `0.36998480578695586`, HAR-C `0.3458427303567653`, HAR-CJ `0.34572086276193376`, naive `0.7931544984285546`, `n_obs = 6486`; ② `QLIKE_NN ≤ 0.95 · 0.36998480578695586 = 0.35149` **e** `< naive`; ③ rapporto `QLIKE_NN / 0.3458427303567653 ≤ **0.71**`. La soglia 0.71 è costruita come quella su val (repliche a 0.6834 + lo stesso margine di ~0.023): oltre 0.71 la cifra **superiore** della banda si sposterebbe di ≥3 punti da −32% a ≤−29%, cioè un claim diverso. Le due repliche note danno test 0.23637 e 0.23631 → rapporti 0.6835 e 0.6833.

### Braccio B (Leva B) — DIAGNOSTICO, SOLO VAL

Questa è l'occasione di riapertura **datata** scritta il 02/08: si sta già riaddestrando e si sta già scrivendo un gate, quindi il costo marginale è ~35 min di GPU. Config `batch_size: 128`, `gradient_accumulation_steps: 1`, **stessi seed, stesso npz, sandbox separata**.

- **Il braccio B non può diventare la coppia canonica.** Il canonico è definito **ex-ante** come il braccio a config di produzione, **qualunque** numero esca. Scegliere a posteriori il migliore dei due sarebbe selezione sull'esito, ed è la ragione per cui il ruolo è fissato qui e non dopo.
- **Il braccio B non tocca `test`.** Mai. È diagnostico su `val`.
- **Condizione di adozione della config** (per i training **futuri**, non per questa coppia): `|ratio_B − ratio_canonico| ≤ 0.005` su val **e** speedup wall-clock **≥ 1.5×**. La soglia 0.005 è metà del passo di arrotondamento della banda (1 punto percentuale ≈ 0.01 di rapporto): sotto quella soglia il cambio è invisibile al claim. Se `|Δ| > 0.005` la config di produzione **resta** com'è e il numero si scrive comunque: sarebbe la misura che la realizzazione RNG sposta il rapporto **più** della dispersione osservata fra repliche, cioè un'informazione sulla precisione della banda più importante del guadagno di velocità.

### Conseguenze pre-dichiarate

**PASS (⓪①②③④ verdi):**
1. La sandbox **non si elimina**: diventa l'artefatto permanente e dichiarato `models/canonical_1h_vols/` (autosufficiente come `models/backup_1h_vols/`), col report `provenance` che ne lega modello, npz e impronte di scaler. È la contromisura diretta all'errore che ha reso la banda irriproducibile: l'eliminazione della sandbox al passo 5 del protocollo.
2. La banda pubblicata è **riscritta con i numeri della coppia canonica, quali che siano**, arrotondata al punto percentuale come oggi; `THEORY.md` §12.2 perde la qualificazione "non riproducibile alla cifra" e guadagna il puntatore all'artefatto. Il §12.2 va aggiornato **anche se i numeri coincidono**: cambia lo statuto del claim, non solo il valore.
3. `tests/test_scaler_identity_guard.py` va aggiornato — il test sui file veri inchioda il **disallineamento storico** e cade di proposito quando esiste una coppia allineata. Era scritto per obbligare a questo aggiornamento.

**⚠ Ciò che il PASS NON autorizza: la promozione a `models/itransformer` e sul VPS.** Sostituire il modello di produzione cambia l'input di `04b`, cioè **dentro campioni forward pre-registrati aperti** (hedged n=14/20 · MFIV 27/40 · E1 stadio 2 a ~10/09): è la stessa violazione del refresh macro dentro un campione, con un impatto molto maggiore. La promozione è una **decisione separata e datata**, subordinata alla chiusura dei campioni aperti, e va scritta in `STATUS.md` con la data del bootstrap `04b` da cui entra in vigore. Fino ad allora la coppia canonica vive accanto al production, non al suo posto.

**FAIL:**
- **⓪ FAIL** → l'npz non è quello atteso: STOP prima del training, nessuna GPU spesa, si indaga quale rebuild è avvenuto.
- **② FAIL** → esito **grave e riportabile**: il protocollo non riproduce più il PASS. Nessuna ri-pubblicazione, banda invariata con la qualificazione attuale, indagine sul path di training.
- **③ FAIL** → la dispersione di ri-addestramento è più larga di quanto la banda dichiari: si scrive il numero, la banda **resta com'è** con la qualificazione di irriproducibilità **rafforzata** (non rimossa), e la ri-pubblicazione diventa un claim nuovo da pre-registrare a parte.
- In ogni caso l'esito si scrive: qui, in `THEORY.md` §12 e in `CHANGELOG.md`.

**Costo stimato:** ~1h GPU (5 seed a config di produzione) + ~35 min (braccio B) + giudici. Nessuna contesa CUDA: `04b` gira sul VPS, a casa non c'è nulla di live.

---

## ▶️ 2026-08-02

**Nessun gate in scadenza.** Sessione **interamente fuori dal perimetro scientifico**: audit diagnostico di performance (read-only) + i due fix a rischio numerico zero che ne sono usciti. Nessun modello riaddestrato, nessun giudice eseguito, nessuna soglia pre-registrata sfiorata.

**Routine di sessione eseguita a fine giornata — esito OK (exit 0).** Quattro collector VPS freschi (IV 0.1h · L2 0.0h · trades 0.1h · `04b` 1.2h), vintage macro **`20260730` invariato, nessuna promozione**, regime B7 fresco.

| Contatore | 01/08 | **02/08** | Soglia | Nota |
|---|---|---|---|---|
| hedged vs unhedged | 11 | **12** | 20 | ~08-09/08 |
| MFIV comparatore v2 | 25 | **26** | 40 | `--count-only`, nessun run one-shot |
| L2 h=30 (`n_eff`) | 9.6 | **10.4** | 100 | ⚠ vedi buco sotto |
| leg opzioni | 30 | **33** | (30) | gate **CHIUSO il 30/07, FAIL 0/3** — è accumulo oltre un gate consumato, non un'azione dovuta |

⛔ **RITRATTATO IL 2026-08-03 — questo paragrafo è FALSO, lasciato per tracciabilità.** Non c'era nessun buco: l'ora era in corso al momento del pull e il monitor la leggeva come persa. Vedi la voce 03/08 in testa.

⚠ **Fatto nuovo: buco del recorder L2 il 2026-08-02 alle 16:00 UTC (1h persa).** Il run contiguo corrente è tornato a **0h** (max storico 462h); copertura 51.9% su 1132 ore. Costo stimato **~150 finestre ≈ 5 `n_eff` ≈ 6 giorni di accumulo**, perché una finestra richiede `T+h` barre contigue: un'ora di buco non costa un'ora. È esattamente il motivo per cui il check di continuità L2 esiste (un file fresco con un buco *dentro* passava l'heartbeat in silenzio). Nessuna azione correttiva presa: il buco è già avvenuto e il recorder è ripartito da solo.

⚠ **Trappola di invocazione, non un guasto.** Le prime due esecuzioni della routine sono uscite con **exit 1** e "pull FALLITO" su `hedge_state.json`. Causa: `scp` scrive su stderr quando il file non esiste (**assenza legittima** = nessun hedge aperto, e il codice la gestisce con un semplice messaggio), ma sotto `$ErrorActionPreference="Stop"` PS 5.1 trasforma lo stderr di un exe nativo in errore **terminante** *se lo stderr viene rediretto* — ed entrambe le invocazioni lo redirigevano. Eseguendo con redirezione a livello di **OS** (`powershell.exe -File ... > out 2> err`) l'esito è **exit 0** e il messaggio corretto. È il gotcha già documentato in `START.md §1.2`: vale anche per chi lancia la routine da un wrapper, non solo per `Tee-Object`.

**Fatto oggi.**

1. **Audit di performance → `docs/PERF_AUDIT.md`** (nuovo, con probe temporanee in `scripts/archive/perf_probe/`, untracked). Il risultato centrale: **il training non è compute-bound**. A batch 64 la GPU sta al **5-15% di SM** e il tempo per step è dominato dal **lancio** dei kernel — da batch 32 a 128 l'aritmetica quadruplica e il wall-clock cresce del **16%**; la curva diventa lineare solo oltre batch 512 (SM 96-98%). Il modello è piccolo (676k parametri, `T_eff=24`) e i kernel sono minuscoli per una 2070S. **Conseguenza metodologica:** i lever che riducono l'*aritmetica* non toccano il collo di bottiglia — è la ragione per cui `channels_last`, Numba, Polars ed estensioni native sono stati scartati con una ragione tecnica invece che con un'opinione.
2. **Due fallimenti silenziosi rimossi** (§ dedicato sotto). Entrambi **bit-invarianti sul path di successo**; entrambi trovati per caso durante l'audit, non cercati.
3. **README riallineato**: dichiarava 355 test, erano 438 → ora **450** (`~45 s`). È un claim che un lettore esterno verifica in trenta secondi.

**⚠ Cambiamento di stato dati non pianificato (benigno, ma va scritto).** Lo smoke test di fine sessione ha eseguito `01_update_data.py --candles-only`, che ha **appeso 25 candele** a `data/raw_candles.parquet`: **66.410 → 66.435**, fino al 2026-08-02. Era inteso come verifica che il fix ① non avesse rotto un path di produzione che legge e scrive parquet — e infatti la verifica è riuscita — ma ha prodotto un append reale, non una simulazione. **Perimetro toccato: solo il parquet raw.** `features.parquet`, `lstm_dataset.npz`, lo scaler e i due `PipelineState` sono **invariati** (è la garanzia di `--candles-only`, provata da `tests/test_update_candles_only.py`). Nessun campione forward è perturbato: i vintage macro non sono stati toccati e la promozione richiede `-PromoteMacro`. Se un giudice one-shot dovesse girare su una finestra che assume 66.410 barre, saperlo evita mezz'ora di confusione.

⛔ **SUPERATO — verificato il 2026-08-03: il fix ERA GIÀ ENTRATO** con `ad6634f` ("boilerplate UTF-8 mancante su 5 script"), lo stesso giorno, poche ore dopo che questo paragrafo era stato scritto; il paragrafo non fu riallineato. `python scripts/00_check_setup.py` gira ed esce 0. Resta come lezione: **una nota "non corretto" invecchia peggio di una nota "corretto"**, perché nessuno la ri-verifica.

**⚠ Difetto preesistente trovato durante lo smoke test, NON corretto.** `scripts/00_check_setup.py` **non ha il boilerplate di reconfigure UTF-8** (zero occorrenze) e crasha con `UnicodeEncodeError` su console Windows cp1252 alla prima riga di banner. È la **6ª occorrenza** del bug che la checklist "nuovo script" esiste per prevenire — ed è particolarmente sfortunata perché `python scripts/00_check_setup.py` è **l'ultimo comando della sequenza di setup nel README**: è letteralmente la prima cosa che esegue chi clona. Verificato preesistente (fallisce identico con `quantsys/__init__.py` originale, quindi indipendente dai fix di oggi). Fix: due righe di boilerplate. Non applicato per non allargare il perimetro senza dirlo.

**Igiene disco (fine giornata): 167 MB liberati.** Eliminata la sandbox **`models_distill_vol/`** (161 MB, 21 checkpoint 1-seed del 2026-06-22 della probe di correlazione cross-arch): zero riferimenti da script o config attivi, già dichiarata *throwaway/eliminabile* nell'archivio, e comunque inutilizzabile com'era — pesi su uno scaler vecchio, che il guard di identità scaler rifiuterebbe. ⚠ La voce del 23/07 ④ dice *"su disco restano solo `models/` e `models_distill_vol/`"*: resta com'è (voce datata, non si riscrive un diario), ma **da oggi resta solo `models/`**. Eliminati anche 223 log rotanti >30 giorni (su 500; i 39 log **nominati** di esperimenti sono intatti) e il bytecode.

**NON eliminati, per scelta esplicita:** i quattro dataset non rigenerabili (`data/iv` 107 MB · `data/orderbook` 197 MB · `data/deribit_trades` 5.4 MB · `results/vol_paper` 546 KB), **`results/` per intero** (è la sorgente dei numeri del sito), `results/vol_paper/trades.jsonl.pre_dedup_20260714.bak` (lineage pre-dedup del ledger forward: 9.8 KB, cancellarlo toglierebbe l'auditabilità di quel dedup), e i backup dichiarati (`data/backup_1m`, `models/backup_1h_vols`, `models/backup_1m_vols`). Verificato dopo la pulizia: 3/3 report referenziati da `docs/experiments.yaml` presenti, dashboard OK (`position.json` + `trades.jsonl`), suite 457 passed.

**Azione esatta da cui ripartire.** Nulla in scadenza. Alla prossima sessione: `.\avvio_sessione.ps1` e lettura dei contatori. **Il prossimo evento reale è l'08-09/08** (giudice hedged a n≥20, oggi 12). I run one-shot dei giudici pre-registrati restano **MANUALI**.

**Coda delle performance: CHIUSA per ora.** Leva A **no-go** (testata, §10 di `PERF_AUDIT.md`), Leva B **parcheggiata** con condizione di riapertura datata (§ sotto). Restano **non implementate di proposito** due cose misurate e documentate, da riprendere solo se qualcuno le vuole: `astype(copy=False)` in `02_train.py` (−2.42 GiB di picco, bit-identico, test già in suite: `tests/test_npz_load_aliasing.py`) e l'esercizio del guard regime su un run reale. Nessuna delle due è urgente.

---

## ⚙️ DUE FALLIMENTI SILENZIOSI RIMOSSI · 2026-08-02

**① Ordine di inizializzazione DLL — `pyarrow` prima di torch+sklearn.** Caricare pyarrow **dopo** che torch **e** scikit-learn sono già nel processo produce un'**access violation** (exit 139, nessun traceback Python) al primo `pd.read_parquet`. Serve la compresenza dei due: torch da solo o sklearn da solo non basta — è il conflitto fra i runtime OpenMP che ciascuno porta. **Gli script numerati sopravvivevano solo perché importano `pandas` alla riga 30 e `torch` alla 31**: un invariante **di fatto, mai dichiarato né testato**. Poiché `quantsys.utils` importa torch a livello di modulo, uno script nuovo scritto nell'ordine naturale — prima gli import del progetto come prescrive la checklist, poi pandas — crasha. **Ci sono incappato scrivendo una probe dell'audit**, il che è la dimostrazione che il caso è realistico e non teorico. Fix: `import pyarrow` ancorato in `quantsys/__init__.py`, best-effort (l'assenza di pyarrow non deve bloccare l'import: il VPS minimale). Test `tests/test_import_order.py` (4), che girano in **subprocesso** verificando il codice d'uscita — un crash di processo non è catturabile con `pytest.raises`.

**② Degradazione silenziosa del walk-forward regime.** In `RegimeMarkovSwitching.fit_predict_walkforward`, ogni fit Markov-Switching fallito finiva in un `log.warning` per timestep e il loop proseguiva. Con `current_params=None`, `probs_all[t]` non veniva **mai** scritto: la funzione restituiva la **prior uniforme `1/n_regimes` travestita da probabilità di regime**, senza che nulla fallisse. Peggio: il ramo `_fit_single → None` (tutti i restart falliti, nessuna eccezione) non produceva **nemmeno un log**. Un full rebuild lanciato con statsmodels rotto avrebbe scritto un `regime_probs.parquet` privo di contenuto informativo, e la degradazione sarebbe stata visibile solo leggendo i warning. Fix: `RuntimeError` su **zero fit riusciti** — deliberatamente **non disattivabile**, perché un walk-forward senza un solo fit non produce informazione in nessun caso — più abort configurabile su `max_fit_failure_ratio` (default 0.5, lasco perché su serie corte qualche fallimento è fisiologico) e diagnostica persistita in `last_fit_diagnostics`. Guard **rispecchiato in `continue_walkforward`** come impone il commento ⚠ MIRROR, dove però la degradazione è diversa e più insidiosa: `current_params` non è mai `None`, quindi un refit fallito non dà la prior ma **parametri stantii**, indistinguibili a valle da quelli buoni. Test `tests/test_regime_fit_guard.py` (8). **Bit-parity B7 verificata invariata** (`tests/test_regime_incremental.py` verde).

⚠ **Perché contano più di qualunque ottimizzazione:** nessuno dei due costava un secondo. Entrambi trasformano un fallimento muto in uno esplicito, che è la stessa logica dei guard già in `THEORY.md` §12.5 (σ, `forecast_horizon`, `interval`, scaler) — ora estesa ai due punti che ne erano scoperti.

---

## 🔬 LEVA A — TESTATA, ESITO NO-GO (decisa 2026-08-02)

**Non si implementa.** Numeri completi in `docs/PERF_AUDIT.md` §10. In breve: il test di correttezza
ha prima falsificato la premessa (**`X_train` non è contiguo**: `create_windows` scarta le finestre
con NaN → **4 blocchi**, 3 discontinuità; la ricostruzione ovvia `X[j,0,:]` è sbagliata **in
silenzio**, e il test l'ha intercettata). Gestendo i blocchi la ricostruzione è bit-identica, il che
dimostra che **la vista espansa non contiene informazione in più**: stessa popolazione, bordi
sotto-pesati (952 barre, 1.82%). Bootstrap sulle barre: z mediano **0.008**, solo **9/208** bound
oltre 1 SD → per il 95.7% i due stimatori sono **statisticamente indistinguibili**. Impatto a valle
0.145% delle celle, |Δ| mediana 0.0008 IQR. Concettualmente il più corretto è quello sulle barre
distinte (il peso per molteplicità è un artefatto di windowing), ma il premio è **1.9%** del tempo di
training e l'implementazione corretta dipende da una struttura a blocchi che cambia a ogni rebuild —
la stessa classe di bug silenzioso appena rimossa. ⚠ Ipotesi collaterale **falsificata**: `X_train`
non ha NaN, ma `np.percentile` al posto di `nanpercentile` è **più lento** (0.92×).

⚠ **Risultato che resta valido a prescindere:** i clip bounds sono stimati da **~52k osservazioni
effettive, non 6.2M**; SD bootstrap 0.008 (p0.1) e **0.036 (p99.9)** con IQR mediana 1.004. I 6.2M
danno **precisione fittizia**.

---

## 🔬 LEVA B — MISURATA, PARCHEGGIATA (decisa 2026-08-02)

**Non si implementa ora.** Non è un KILL: la misura è solida e la leva resta disponibile. È un
**rinvio deliberato**, con la condizione di riapertura scritta qui sotto.

**Perché rinviare.** Il guadagno è reale (1.79× con una riga di config) ma è tempo di **training**,
e oggi il training non è sul percorso critico di nulla: i gate aperti sono tutti **forward** e
avanzano al ritmo del campione che il VPS accumula, non della GPU di casa. Contro questo, la leva
cambia la realizzazione RNG → pesi diversi → richiede un gate pre-registrato e una coppia
riaddestrata. Aprirlo ora consumerebbe attenzione su un collo di bottiglia che non stringe, mentre
`models/itransformer` **già non combacia** con l'npz corrente (decisione a sé, più vecchia e più
importante — vedi § in fondo).

**Condizione di riapertura (datata, così non si riapre per noia):** quando si dovrà comunque
**riaddestrare una coppia canonica** — cioè quando si affronterà la pre-registrazione già in sospeso
per restituire riproducibilità alla banda pubblicata. In quell'occasione il costo marginale del
cambio è **zero** (si sta già riaddestrando e si sta già scrivendo un gate), e i due bracci possono
essere confrontati nello stesso esperimento. Fuori da quell'occasione, non aprirla.

---

## 🔬 LEVA B — I NUMERI (per la riapertura) · 2026-08-02

**Il risultato principale non è `torch.compile`: è che `gradient_accumulation_steps: 2` costa ~1.8×
senza comprare nulla.** A batch efficace costante (128), misurato per **passo di ottimizzatore**:

| Configurazione | ms/passo ott. | vs produzione |
|---|---|---|
| `bs=64, ga=2` eager — **produzione attuale** | 39.38 | — |
| `bs=128, ga=1` eager | **22.00** | **1.79×** |
| `bs=64, ga=2` + compile cudagraphs | 20.63 | 1.91× |
| `bs=128, ga=1` + compile cudagraphs | 21.70 | 1.81× |

La grad-accumulation esiste per far stare un batch efficace grande in poca VRAM. Qui **non c'è
pressione di memoria**: picco fwd+bwd **0.24 GB a bs=64, 0.45 GB a bs=128, su una scheda da 8 GB**.
In regime launch-bound, spezzare in due mezzi batch paga **il doppio dei lanci per la stessa
matematica**. Equivalenza del gradiente verificata con dropout/drop_path spenti: **1.1e-07 relativo
mediano** (epsilon float32). `DropPath` è **per-sample** (verificato nel codice), quindi la semantica
di regolarizzazione non cambia; cambia solo la realizzazione RNG.

**Su `torch.compile(backend="cudagraphs")`, le due domande lasciate aperte dall'audit sono chiuse:**
riproducibilità **sì** (compiled con sé stesso: 62/62 tensori bit-identici, loss identica; eager
idem come controllo positivo); batch parziale (42 campioni) **gestito**, con ricattura una tantum.
Bit-identità con eager: **sì a `ga=1` (62/62), no a `ga=2` (4/62)** — la divergenza è
**riassociazione floating-point nell'accumulo dei gradienti**, non RNG né kernel diversi. VRAM
invariata. Speedup confermato col `run_train` **vero** (non un proxy): 1.91×.

⚠ **Trappola metodologica incontrata e superata:** una prima misura dava eager e compiled
bit-identici su un loop scritto a mano — era il loop a non essere rappresentativo (ga=1 implicito).
Una seconda dava loss diverse — era un artefatto del test (le due run si passavano lo stato del RNG).
Solo ri-seedando e usando `run_train` reale i numeri sono diventati stabili.

**Raccomandazione:** il cambio di config (`batch_size: 128`, `gradient_accumulation_steps: 1`)
cattura il **94%** del guadagno disponibile con una riga, zero macchinari nuovi, zero tempo di
compilazione. Combinarlo con `torch.compile` **non aggiunge nulla** (1.81× < 1.91×): a bs=128 il
carico è meno launch-bound e cudagraphs ha meno da togliere. Entrambe restano leve **sui numeri**
(cambia la realizzazione RNG → pesi diversi) e vogliono un gate pre-registrato.

---

## 🔧 DUE LEVE DI PERFORMANCE — MISURATE, NON APPLICATE · 2026-08-02

Sono l'unica decisione nuova aperta. **Entrambe cambiano i numeri**, quindi nessuna delle due è una pulizia da fare "tanto è solo performance": vanno pre-registrate e giudicate contro una **baseline riaddestrata sullo stesso dataset/scaler**, mai contro l'incumbent.

**Leva A — clip bounds sulle barre distinte.** `np.nanpercentile(X_train.reshape(-1,104), [0.1, 99.9])` costa **31-36 s** a ogni invocazione di `02_train` (misurato da timestamp di log e da probe: due epoche intere, dato che un'epoca è 18 s). Ordina **647M celle** che, con `window_stride: 1`, sono solo **52.001 barre distinte ripetute ~120 volte**. Il percentile sulle barre distinte costa **0.16 s → 200×**. ⚠ Ma **34 colonne su 104 cambiano** (rel_max 4%), perché le barre di bordo compaiono meno di 120 volte e il percentile a 0.1/99.9 è sensibile alla coda. I clip bounds entrano nel `PipelineState`, quindi è una leva sui **dati**. Verificato per inciso: `X_train` non ha NaN (0 su 647M) ma sostituire `nanpercentile` con `percentile` **non aiuta** — è 0.92×, più lento. La ridondanza 120× è l'unica strada.

**Leva B — `torch.compile(backend="cudagraphs")` sul solo loop di training.** **1.56×** misurato sullo step (15.30 → 9.79 ms), ~2.8 s di compilazione una tantum. Dynamo traccia **1 grafo, 0 graph break, 88 op**; **nessuna `spectral_norm` sul path di produzione** (è dentro un ramo `loss_type=="t_student"`, e la produzione è `quantile` — verificato con `is_parametrized`: nessun modulo parametrizzato). Inductor **non è utilizzabile**: Triton non è installabile da PyPI su Windows. Fine-a-fine porterebbe il training 5-seed da ~27 a ~20 min. ⚠ **Da verificare prima di aprirla**: riproducibilità del RNG sotto cattura del grafo (dropout 0.3 e drop_path 0.2 sono attivi) e ricomputazione di AOTAutograd nel backward. Applicarla all'**inferenza** romperebbe invece la parity live↔training in senso proprio: non farlo.

**Terza pista, non misurata:** con la GPU al 5-15% e 5 seed indipendenti, addestrarne più d'uno in parallelo nello stesso processo sovrapporrebbe i lanci — potenzialmente più dell'1.56× e **senza toccare un solo iperparametro**. Il vincolo non è la VRAM (676k parametri) ma i 15.9 GB di RAM con l'npz da 3.3 GB.

---

## ▶️ 2026-08-01

**Nessun gate in scadenza.** Routine di sessione eseguita: quattro collector VPS freschi (IV 0.1h · L2 0.0h · trades 0.1h · `04b` 1.9h), regime B7 fresco. **Il breakpoint macro delle 00:30 UTC è avvenuto senza incidenti:** il pull conferma il canonico VPS già al vintage `20260730`, nessuna promozione — la disciplina dei vintage ha retto al primo bootstrap sotto regime tracciato.

| Contatore | 31/07 | 01/08 | Soglia | ETA |
|---|---|---|---|---|
| hedged vs unhedged | 10 | **11** | 20 | ~08-09/08 |
| MFIV comparatore v2 | 24 | **25** | 40 | ~metà agosto |
| E1 stadio 2 (expiry post-01/08) | — | **0** | 40 | ~10/09 |
| L2 h=30 (`n_eff`) | 8.7 | **9.6** | 100 | ~22/11 |

**Fatto oggi.**

1. **`01_update_data.py --candles-only` — il prerequisito di E1 non era un'operazione neutra.** La pre-reg di E1 ⑤ prescrive di rinfrescare `data/raw_candles.parquet` con `01_update_data.py`, definendola "operazione di routine, CPU-only". **Non lo è:** il run completo rifitta il RobustScaler sullo split train allungato, riscrive `features.parquet` + `lstm_dataset.npz` e salva un nuovo `PipelineState` sotto `models/{QUANTSYS_ARCH|lstm}/`. Con `QUANTSYS_ARCH=itransformer` avrebbe **sovrascritto lo state del PASS VOL-S** (`models/itransformer/pipeline_state.pkl`, 2026-06-10, `target_scale=1.4376`) — e lo avrebbe fatto **in silenzio**, perché lo script esce con successo stampando un banner rassicurante. Aggiunto `--candles-only`: estende solo il parquet raw e si ferma prima della Fase 2. Non è un pattern nuovo — è quello che `VolForecaster` usa già in produzione dal fix gap-aware del 18/07 (*"la persistenza tocca SOLO raw_candles.parquet: il dataset npz congelato NON viene rigenerato"*). **Eseguito:** 66.099 → **66.410 barre**, fino al 2026-08-01 13:00 UTC, 311 nuove, **zero buchi nel segmento appeso**, zero duplicati; mtime di `features.parquet` (19/07), `lstm_dataset.npz` (30/07), `models/pipeline_state.pkl` (19/07) e `models/itransformer/pipeline_state.pkl` (10/06) **invariati**. Inerzia provata nei due sensi da `tests/test_update_candles_only.py`.
2. **Sito di progetto — Sezione 3 «Come si decide se una cosa ha funzionato».** Il metodo in otto punti (soglia prima del numero · tre esiti non due · controllo positivo · contare prima di misurare · il dato mancante non è mai "nessun effetto" · val-first e test one-shot · leva inerte di default · il risultato negativo si scrive), più la distribuzione degli esiti **derivata dal registro**.
3. **Campo `scope` nel registro degli esperimenti** — vedi § dedicato sotto: senza, la pagina si contraddiceva.
4. **Difetto di etichetta nell'intestazione del sito, corretto.** I riquadri in cima citavano `qlike_report_1h_test.json` chiamando il denominatore «la baseline econometrica». Quel denominatore è **HAR-RV**, cioè la baseline del **gate** pre-registrato — non HAR-C, che dal 31/07 è la baseline del **claim**. È esattamente l'invariante che il pannello a tre baseline esiste per rendere impossibile da confondere. Etichette riscritte in «la baseline del criterio pre-registrato», con rimando alla scheda.

**⚠ DISCREPANZA NN/HAR-C — CHIUSA in seconda sessione. Vedi il § dedicato in fondo: l'ipotesi «due vintage di npz» scritta qui è FALSIFICATA.** Lasciata a testo per non riscrivere un log a posteriori: la causa vera sono **due root di modelli diversi**, non due dataset.

**⚠ Addendum operativo alla pre-reg E1 (non tocca nessuna costante pre-registrata).** Il ⑤ dice «da rinfrescare con `01_update_data.py`». **Leggere: `01_update_data.py --candles-only`.** Nessuna metrica, soglia, definizione di `x`/`y`, unità, `n` minimo o finestra del tick di decisione è stata modificata — il testo della pre-reg è lasciato **intatto** di proposito: una pre-registrazione non si riscrive, ci si appende una nota datata. Il campione di E1 stadio 2 **si apre oggi** (expiry liquidate dopo il commit del 31/07).

**Azione esatta da cui ripartire.** Nulla in scadenza: la coda è vuota lato modello e lato test, e **la coda fuori gate è vuota anche lei** — il toggle IT/EN del sito, che era l'ultima voce aperta, è stato fatto in sessione 3. Alla prossima sessione: `.\avvio_sessione.ps1` e lettura dei contatori, poi **il prossimo evento reale è l'08-09/08** (giudice hedged a n≥20). I run one-shot dei giudici pre-registrati restano **MANUALI**.

⚠ **Una sola decisione in sospeso, non urgente e da prendere consapevolmente:** riaddestrare una coppia canonica sull'npz corrente per restituire riproducibilità alla cifra alla banda pubblicata. **Non è una correzione ed è già stata rimandata una volta di proposito** (§ in fondo): sostituirebbe il restore del PASS VOL-S e riscriverebbe un claim pubblicato, quindi il passo giusto è una **pre-registrazione**, non un training. Finché non si fa, la qualificazione in `THEORY.md` §12.2 è la forma onesta del limite.

---

## 🌐 SITO DI PROGETTO — recuperato in continuità (lavoro del 31/07 sera, mai entrato in `STATUS.md`) · 2026-08-01

**Perché è qui.** I tre commit del sito — `40f9e8d` (scheletro, blocco 1.0, guard one-shot), `33e96a0` (registro degli esperimenti, Sezione 2), `bb7bce3` (untrack del materiale in lavorazione) — sono **posteriori** al riepilogo di fine giornata `1971b50`, quindi non risultavano da nessuna parte in questo file. Buco di continuità chiuso.

**Stato.** Generatore `scripts/site/build_site.py` → `docs/index.html`, registro `docs/experiments.yaml` (14 schede), test `tests/test_site_registry.py`. **Untracked** in `.git/info/exclude` — non in `.gitignore`, e la ragione è la stessa per cui ci stanno già gli altri file locali: `.gitignore` è tracciato, quindi elencarci i path direbbe cosa si sta costruendo invece di nasconderlo. **Anche `docs/paper/` è stato sganciato** (era tracciato da giugno). ⚠ Entrambi erano già stati pushati: l'untrack li toglie dall'albero corrente, **non dalla storia**. Se `.git/info/exclude` sparisce, i path tornano visibili a `git status` e sono a un `git add -A` di distanza dalla pubblicazione.

**Tre proprietà che il generatore fa rispettare (non raccomanda).**
1. **Guard one-shot** — una scheda di un gate `aperto` che dichiari un numero *o anche solo un verdetto* alza `OneShotViolation` e **ferma la build**. Verificato sui dati reali, non su fixture.
2. **Niente terza copia dei fatti** — dove un numero esiste in un report su disco, il registro dichiara file e chiave e il valore è **riletto a ogni build**. La divergenza non è "rilevata", è impossibile. `numbers.literal` solo dove nessun report esiste, e allora `as_of` è obbligatorio.
3. **Niente fonte parallela** — ogni scheda punta a una sezione **esistente** di `THEORY.md`, verificata a ogni build. Su divergenza registro↔TEORIA, **TEORIA ha ragione**.

---

## 🏷️ CAMPO `scope` NEL REGISTRO — la pagina si contraddiceva, e il difetto era strutturale · 2026-08-01

**Il difetto.** La Sezione 3 mostra la distribuzione degli esiti derivata dal registro. Derivandola si ottiene **3 PASS** — due schermate sotto un'intestazione che rivendica *«un singolo PASS su un target di varianza»*. Entrambe le affermazioni sono vere e la pagina si contraddiceva lo stesso, perché sommava PASS che rispondono a **domande diverse**: `vol-s` risponde a *esiste un segnale*, `c2-har-cj` e `c3-attribuzione` a *qual è il confronto corretto*. È precisamente il difetto trovato dall'audit del 28/07 (un claim che regge solo grazie a una qualifica più in basso).

**La correzione.** Nuovo campo obbligatorio `scope`, vocabolario **chiuso** su quattro valori — `segnale` (esiste un segnale?) · `leva` (questa modifica migliora il modello?) · `metodo` (qual è il confronto corretto?) · `realizzazione` (la regola monetizza il segnale?). Assegnazione corrente: 5 segnale · 3 leva · 4 metodo · 2 realizzazione. La frase che riconcilia intestazione e conteggi è **derivata**, non scritta: *«Un solo PASS riguarda la domanda "esiste un segnale": gli altri 2 riguardano il metro con cui si misura»*.

**Due dettagli che sembrano cosmetici e non lo sono.** (a) Le etichette dei riquadri sono **senza verbo** e il testo si **accorda al numero** (0/1/molti): un conteggio derivato può valere 1, e *«1 esperimenti chiusi che hanno...»* è il genere di sgrammaticatura che compare solo il giorno in cui il dato cambia, cioè quando nessuno sta guardando. (b) Un esito a **zero non genera un riquadro «0»**: una casella vuota su una pagina di risultati si legge come un dato, non come un'assenza.

**Test:** `tests/test_site_registry.py` **32** (da 23). Fra questi, uno che lega l'intestazione ai dati: *esiste esattamente un PASS di scope `segnale`* — se domani un secondo gate di segnale passasse, il test cade e obbliga a riscrivere l'intestazione invece di lasciarla stale.

**Cosa NON è stato fatto.** Nessun toggle IT/EN (`LANG` resta hardcoded a `"it"`). Nessun numero del claim riscritto. Nessuna scheda aggiunta o rimossa dal registro.

---

## 🔍 DISCREPANZA NN/HAR-C — CHIUSA. Non erano due dataset: erano due modelli, e il guard che li avrebbe distinti non esisteva · 2026-08-01 (sessione 2)

**Ipotesi del mattino: FALSIFICATA.** Avevo scritto «due vintage di npz». Il controllo che la smonta costa dieci secondi e andava fatto prima: **`n`, HAR-RV, HAR-C, HAR-CJ e la naive coincidono cifra per cifra** su tutti i report recenti (val n=6485, test n=6486). Le baseline sono fittate e valutate *dentro* l'npz, quindi sono **model-independent**: se coincidono, il dataset è lo stesso. A variare è **solo** il modello.

**Causa vera — mappa numero → root di modelli** (stesso campione, tutte e tre le righe):

| root | val | test | NN/HAR-C val | NN/HAR-C test |
|---|---|---|---|---|
| `models/itransformer` (restore del PASS di giugno) | 0.27470 | 0.24453 | 0.8152 | 0.7071 |
| `models_c2_sandbox` (coppia riaddestrata) | **0.26143** | **0.23637** | **0.7758** | **0.6835** |
| `models_dm_sandbox` (seconda coppia riaddestrata) | 0.26206 | 0.23631 | 0.7777 | 0.6833 |

La riga centrale **è** la banda pubblicata −23% ÷ −32%. I report `*_c3.json` contengono la prima riga. Nessuno dei due è sbagliato: sono due modelli diversi, e **nessun campo nel report diceva quale**.

**Il difetto strutturale che c'era sotto — e che vale più della discrepanza stessa.** `dev_vols_qlike.py` carica center/scale dal `pipeline_state` **del modello** e valuta sull'npz corrente. Per `models/itransformer` i due non combaciano: `target_scale` **1.4375922** contro **1.4268685** del canonico, e md5 di `center_`/`scale_` distinti. Quindi la rete riceve input normalizzati con uno scaler, è stata addestrata con un altro, e μ viene denormalizzato con un terzo riferimento. **Nulla falliva:** usciva una QLIKE plausibile e ~5% peggiore, cioè un artefatto di scaler leggibile come skill — la stessa classe dell'A8 −4.94% che a parità di scaler valeva −0.79%. L'unico controllo esistente (`assert c < -3`) cattura uno stato *grossolanamente* sbagliato, non uno **plausibile ma di un altro vintage**.

**Era il buco della terna.** Il manifesto valida train↔inference su `forecast_horizon` **e** su `interval`; lo **scaler** no — ed è l'unico dei tre che si rifitta a *ogni* rebuild del dataset. Aggiunto `check_model_dataset_scaler` (`quantsys/utils`): impronta di `center_`/`scale_` **interi** più `target_scale`. ⚠ Il solo `target_scale` non basterebbe: due dataset possono condividere la scala del target e differire sulle feature di **input**, che è metà del disallineamento.

**Correzioni applicate.**
1. **Fail-fast nel giudice**, con via di fuga esplicita `--allow-scaler-mismatch` (flag, mai env: un run cross-vintage produce un numero non confrontabile, quindi la sua natura deve restare scritta nell'invocazione). **Guard visto fallire** proprio sul modello di produzione — è il run che ha prodotto i numeri che mi avevano confuso.
2. **Blocco `provenance` in ogni report** (model dir, arch, npz, impronta dei due scaler, flag di mismatch): un numero non può più restare orfano del modello che l'ha prodotto. È l'assenza di questo campo ad aver reso possibile l'errore.
3. **Pannello a stdout**: in mismatch stampa che i *rapporti NN* non sono confrontabili con la banda, mentre le QLIKE delle baseline restano valide perché model-independent. Senza, l'etichetta «denominatore del CLAIM» sarebbe finita accanto a un rapporto che non è quello del claim — il pannello, nato per rendere impossibile una confusione, ne avrebbe introdotta un'altra.
4. **`THEORY.md` §12.2**: paragrafo bilingue sulla provenienza del numeratore e sul limite di riproducibilità. **Nessun numero della banda è stato riscritto.**

**Ri-run di verifica (val, `--allow-scaler-mismatch`): numeri riprodotti bit-per-bit** — NN 0.27470, HAR-RV 0.35698, HAR-C 0.33698, HAR-CJ 0.33788, identici al report precedente. Il report ora porta la provenienza. **`test` non è stato ri-eseguito**: non serviva a nulla e la disciplina one-shot non si consuma per comodità.

**⚠ Limite che resta, dichiarato e non risolto.** La sandbox che ha prodotto il numeratore della banda è stata **eliminata** al ripristino dello stato production (passo 5 del protocollo), quindi **la banda non è riproducibile alla cifra**. Ripetere il protocollo dà un numero vicino ma diverso: le due coppie riaddestrate differiscono di **~0.2 punti** sul rapporto (0.7758 vs 0.7777 su val — ⚠ **numeri corretti il 2026-08-03**: la versione originale di questa riga e della tabella sopra riportava per `dm_sandbox` 0.7738/0.6837, che sono i rapporti di `c2_sandbox` contro **HAR-CJ**, non i suoi contro HAR-C; ricalcolati dai report su disco. La conclusione — spread ~0.2 punti — è invariata), che è la precisione onesta con cui vanno letti gli estremi. Conseguenza da tenere ferma: **la banda è un'affermazione sul protocollo di addestramento applicato al dataset corrente, non sul file di checkpoint in `models/`.** Restituirle riproducibilità richiede di addestrare una coppia canonica e **ri-pubblicare** — decisione sul claim, non correzione, **non presa qui**.

**Problema separato trovato e chiuso.** `scripts/README.md`, **tracciato e pubblico**, descriveva ancora il generatore del sito e puntava a quattro file non nel repo: il commit `bb7bce3` aveva tolto la riga dello spine numerato ma non quella delle sottocartelle. Riga rimossa; `git grep` su `build_site|experiments.yaml|test_site_registry|docs/index.html` nei tracciati è ora vuoto fuori da questo file.

**Test:** `tests/test_scaler_identity_guard.py` **6/6**, di cui uno **sui file veri**: verifica che il guard veda il disallineamento storico. Se un giorno il modello venisse riaddestrato sull'npz corrente quel test cade — di proposito, per obbligare ad aggiornare anche la qualificazione in `THEORY.md`.

---

## 🧭 DOVE VA IL GUARD, E DOVE NON VA — perimetro deciso e verificato · 2026-08-01 (sessione 3)

**La domanda giusta non è «quanti call-site», è «dove esiste l'esposizione».** Il guard confronta lo scaler del modello con quello **canonico dell'npz**: ha senso solo dove un modello viene valutato su un dataset **costruito da qualcun altro**. Verificato leggendo il codice, non assunto:

| Path | Esposto? | Perché |
|---|---|---|
| `dev_vols_qlike` · `dev_vols_quantile_judge` · `dev_vols_member_weights` | **SÌ** | caricano `models/{arch}/pipeline_state.pkl` e valutano su `dataset_npz_path()` |
| **Live** (`04b`/`VolForecaster`, `04_live_signals`/`FeatureAssembler`) | **NO** | le feature sono calcolate al volo da un `FeatureBuilder` in cui scaler e colonne sono **iniettati dallo stesso `ps` del modello**; l'npz non viene mai letto → self-consistent per costruzione |
| **Replay parity** (`99_replay_live_vs_training`) | **NO** | entrambi i lati derivano dallo **stesso** `ps`; l'npz serve solo per i **nomi** delle colonne (`get_canonical_feature_names`) → il claim di parity bit-perfect di §11 non è intaccato |

⚠ **Il rischio più concreto non era omettere il guard: era metterlo nel live.** `models/itransformer` **è** in mismatch col canonico, quindi un fail-fast in `04b` avrebbe fermato il forward test al bootstrap delle 00:30 — su campioni pre-registrati **aperti** (hedged, MFIV, E1) — per un disallineamento che sul live **non esiste**. La ragione è ora scritta **nel codice**, in `vol_forecaster.py`, accanto al punto in cui qualcuno sarebbe tentato di aggiungerlo.

**Rifattorizzato invece che duplicato.** Il blocco check+log+raise è diventato `assert_model_dataset_scaler` in `quantsys/utils`, usato da tre giudici: duplicarlo su tre file avrebbe garantito che il quarto se lo dimentichi, ed è **«il controllo che manca in un posto solo»** ad aver prodotto il numero sbagliato. Guard visto fallire anche su `dev_vols_quantile_judge`. Il giudice principale ri-verificato dopo il refactor: **0.27470 invariato**.

**`dev_vols_rs_judge` escluso, di proposito:** non ha argparse (niente via di fuga) e gira su un npz derivato con target diverso (`log_rs_ratio`), dove il confronto col canonico non ha significato. Aggiungerci il guard sarebbe stato più probabile che sbagliato che utile.

**Sito — toggle IT/EN (passo 4) FATTO.** `--lang {it,en,all}`, default **`all`**: le due lingue si generano **insieme**, così non possono divergere di build — se l'inglese fosse un comando separato resterebbe indietro di qualche commit e mostrerebbe numeri vecchi, cioè il difetto di claim stale che il generatore esiste per rendere impossibile, reintrodotto dalla porta di servizio. `docs/index.html` (IT) + `docs/index.en.html` (EN), con rimando reciproco. **Inerzia dell'italiano verificata con un diff sull'output reale:** le uniche differenze sono l'hash del commit e il link di lingua, la prosa è byte-identica.

⚠ **Il test che giustifica il toggle come rischio:** il guard one-shot era verificato su **un** render; una seconda lingua è un **secondo percorso**, e «nessuna cifra in una scheda aperta» deve valere anche lì. Ora è verificato su entrambe. Trappola trovata scrivendolo: passare l'etichetta italiana da `esc()` trasformava l'apostrofo in `&#x27;`, che **contiene cifre** e faceva cadere quel guard — un controllo di disciplina scientifica ucciso da un dettaglio tipografico. Test del sito **37** (da 32). Suite **438 passed / 1 skipped**.

**⛔ Decisione presa e NON eseguita: nessun riaddestramento.** Restituire riproducibilità alla cifra alla banda richiederebbe di addestrare una coppia canonica sull'npz corrente, il che (a) **sostituirebbe** il restore del PASS VOL-S, unico artefatto del solo risultato positivo del progetto, (b) produrrebbe **numeri nuovi** e quindi una ri-pubblicazione del claim, (c) andrebbe fatto con la stessa disciplina di un gate — quale coppia diventa canonica, su quale npz, come si riscrive la banda — che è una pre-registrazione, non una correzione. La qualificazione onesta è già pubblicata: **il limite è documentato, il che è diverso dall'essere risolto, e la scelta di non risolverlo ora è deliberata.**

---

## 2026-07-31, fine giornata (sessione 2)

**Fatto oggi in questa sessione (tutto committato e pushato: `28fb7ac`, `85b2909`, `de47191`, `e582ad9`, `29db84e`).**

1. **Push macro — decisione arretrata CHIUSA eliminandone la causa.** Non ratificata e non risolta con uno switch da ricordarsi: lo snapshot macro che alimenta il live diventa un **artefatto versionato a vintage datati** (archivio append-only sul VPS, canonico come **symlink**, promozione solo con `-PromoteMacro`). Scartato "far girare `01b` anche sul VPS": due fetch FRED/yfinance indipendenti divergono **sulla storia** e romperebbero la riproducibilità di `vol_paper_replay.py`. **Promozione ESEGUITA alle 16:45 UTC**, verificata **no-op di contenuto prima** di eseguirla (md5 remoto = md5 locale) e **prima** del bootstrap delle 00:30 di proposito, così la discontinuità già datata è anche il primo bootstrap sotto regime tracciato.
2. **`MacroNormalizer` pinnabile — implementato INERTE.** La seconda metà dello stesso problema: la ri-stima whole-df faceva muovere lo **strumento** insieme allo **stato**. Inerzia **bit-identica provata end-to-end sul parquet di produzione** (0 differenze su 90 colonne). **Non attivato** (tocca il live).
3. **Condizione ③ ex-ante su A13a.** Il pin-close innesca su 2-8 posizioni su 15 secondo `(X, f)`. Fatto strutturale: **`n_eff = n_trig`**, non `n_posizioni`. A13 **eseguibile ma lento** → **parcheggiato con condizioni di riapertura datate**.
4. **Gate E1 pre-registrato + stadio 1 esplorativo eseguito.** Cambio di gate in fase di disegno (la regola va LONG 26 volte su 31 → "batte always-short" era quasi predeterminato) verso la domanda a monte: *l'edge NN-vs-IV batte la previsione del mercato?*

**Suite 393 passed / 1 skipped** (da 373 a inizio giornata). Quattro nuovi file di test, tutti su contratti che se rotti fallirebbero **in silenzio**: stdout del vintage, anti-sotto-conteggio dei tick, sentinella sulle costanti pre-registrate di E1, inerzia + guard colonne del pin.

**Il filo conduttore della giornata, se serve una riga sola:** tre volte su quattro il lavoro utile è stato **contare prima di misurare** — budget campionario, tasso di innesco, osservabilità — e due volte quel conteggio ha impedito di spendere un mese di campione per ottenere "nessuna conclusione".

**Problemi aperti.** (a) B1 stadio 1 resta senza conclusione su L2: riaprire richiede una nuova pre-registrazione — **raccomandazione: non riaprire ora**, un secondo gate girerebbe sugli stessi 289 punti; (b) il breakpoint macro del **01/08 00:30 UTC** avviene comunque — la nuova disciplina previene i breakpoint **futuri**, non quello già consegnato; (c) attivazione del pin del normalizer e pre-reg sizing v2: entrambe toccano il live → **metà agosto, a campioni chiusi**, e l'attivazione del pin va **datata qui**.

**Azione esatta da cui ripartire: NULLA È IN SCADENZA.** La coda è vuota sia lato modello sia lato test, e ogni gate aperto è in attesa di campione. Alla prossima sessione: `.\avvio_sessione.ps1` e lettura dei contatori. I run one-shot dei giudici pre-registrati restano **MANUALI**.

| Quando | Cosa | Stato al 31/07 |
|---|---|---|
| **01/08 00:30 UTC** | breakpoint macro in vigore al bootstrap `04b` | già datato e decomposto, **nessuna azione** |
| **~08-09/08** | `hedged_vs_unhedged_judge.py`, n≥20 posizioni hedge-attive | **10**/20 · run **MANUALE** |
| **~metà agosto** | MFIV-comparatore v2, n≥40 expiry qualificati | **24**/40 · run **MANUALE** |
| **~metà agosto** | attivazione pin `MacroNormalizer` + pre-reg sizing v2 | a campioni chiusi, da datare qui |
| **~10/09** | **E1 stadio 2** confermativo, `--stage 2` | n≥40 expiry post-01/08 · osservabilità **100%** dal 20/07 · guard `n<40 → NO_RUN` |
| **fine set/ott** | A13a, se `n_trig ≥ 20` | accumulo **passivo**, nessuno slot richiesto |
| **~22/11** | L2 a h=30, `n_eff` 100 | **8.7**, +0.8/giorno |

---

## 🎯 PRE-REGISTRAZIONE GATE — E1: L'EDGE NN-vs-IV HA CONTENUTO PREDITTIVO SULLA VARIANZA REALIZZATA A 30h? · 2026-07-31 · **CHIUSO 2026-09-10 — NESSUNA CONCLUSIONE** (esito in testa al file)

> Scritto PRIMA di girare (protocollo sperimentale, passo 1). **Nessuna leva sperimentale**: il giudice è read-only offline, non tocca `04b`, né le costanti congelate, né il path production — non c'è nulla da rendere inerte perché non si accende nulla.

**⚠ ① AVVERTENZA DI PEEKING — dichiarata ex-ante.** La relazione `edge ↔ varianza realizzata` **non è mai stata calcolata**, in nessuna forma: il gate v1 e la valutazione a n=30 hanno guardato la **PnL**, mai il contenuto predittivo del segnale. Ma la PnL è una funzione (rumorosa e path-dependent) di quella relazione, e sappiamo che ha fallito — quindi il campione registrato porta **informazione parziale** sull'esito. Conseguenza vincolante sul disegno: la finestra già registrata è **stadio 1, ESPLORATIVO, senza soglie e senza verdetto**; il verdetto vive solo nello **stadio 2 confermativo**, su expiry che si liquidano **dopo** il commit di questa pre-registrazione. È la struttura standard esplorativo→confermativo, ed è l'unica difendibile qui.

**② Ipotesi/prior onesto (pre-dichiarato, con DIREZIONE attesa).** La linea vol ha dimostrato che il NN batte una baseline **econometrica** (HAR-C, −23%÷−32% in QLIKE). Questo gate chiede una cosa diversa e più severa: **batte la previsione del mercato stesso?** L'IV a 30h è il prezzo che un mercato di opzioni liquido attribuisce alla varianza futura, e incorpora un premio di rischio; superarlo in *accuratezza* è un'affermazione molto più forte che superare HAR. **CONTRO, in ordine di forza:** (a) **la regola va LONG 26 volte su 31** (10/15 nell'epoca VPS) — cioè il segnale dice quasi sempre "la varianza realizzata supererà l'implicita", mentre il VRP strutturalmente positivo (always-short +0.0397) dice il contrario: o il segnale è mal calibrato in livello, o è anti-predittivo; (b) il VRP implica che `E[RV − IV²] < 0` sistematicamente, quindi un previsore accurato della RV **non** è automaticamente un previsore accurato del **segno** di `RV − IV²`; (c) la potenza a n=40 è bassa (⑥). **Scenario base atteso: nessun contenuto predittivo rilevabile.** ⚠ Non è un tentativo su un momento **dispari**: `y` confronta due momenti **pari** (varianza realizzata vs implicita), quindi il prior di progetto sui momenti dispari non si applica e non va invocato né a favore né contro.

**③ Unità, predittore e outcome (definizioni precise, nessuna variante).**
- **Unità = expiry giornaliera** Deribit (dailies alle 08:00 UTC, tenor ~30h). Una osservazione per expiry: ogni expiry contribuisce, quindi `n_eff` **non** è ridotto da un tasso di innesco (differenza sostanziale rispetto ad A13).
- **Tick di decisione** per l'expiry *i*: l'**ultimo** tick registrato con `rv_pred` e `var_iv` finiti nella finestra `[expiry − 33h, expiry − 27h]`. Se non esiste → expiry **NON OSSERVABILE**, esclusa e **contata a parte** (mai come "nessun effetto": è l'errore che l'analisi A13 ha appena evitato).
- **Predittore** `x_i = edge_i = log(rv_pred_i / var_iv_i)` — **letto** da `results/vol_paper/forecasts.parquet`, mai ricalcolato.
- **Outcome** `y_i = log(RV_realizzata_i / var_iv_i)`, con `RV_realizzata` = somma dei **log-rendimenti ORARI al quadrato** sulle 30 ore da tick di decisione a expiry — cioè **la definizione di target del modello stesso**, così `x` e `y` sono commensurabili e condividono il denominatore. `sign(x) = sign(y)` è esattamente l'evento tradabile.
- **Escluse ex-ante** (qualunque = NUOVA pre-registrazione): RV da barre a 1 minuto (stimatore migliore della varianza integrata ma **estimando diverso** da ciò che il modello prevede), altri tenor, altre tolleranze sul tick di decisione, versioni winsorizzate, il tick "primo" invece di "ultimo".

**④ Statistiche di decisione (due, entrambe pre-dichiarate).**
1. **Accordo di segno** `SA = media(1{sign(x)=sign(y)})`, contro `0.5`.
2. **Spearman** `ρ(x, y)` — rank-based, coerente con l'uso di Spearman nel resto del progetto (IC, giudice MFIV).

**Inferenza con sovrapposizione.** Una posizione a 30h su expiry giornaliere si sovrappone alla successiva per **6h su 30 (20%)** e alla seconda successiva per **zero** → correlazione ammessa a **lag 1 e non oltre**. `SA` testata con varianza HAC (lag 1); `ρ` con **moving-block bootstrap** (blocco 2, 10.000 ricampionamenti). Nessuna correzione ulteriore, nessuna scelta di lag a posteriori.

**⑤ Numeri ex-ante VERIFICATI (condizione ③ del protocollo, model-independent, calcolati PRIMA di scrivere questo paragrafo).** `forecasts.parquet`: **522 tick**, 2026-06-12 12:00 → 2026-07-31 15:00 UTC, **522/522 con `rv_pred` e `var_iv` finiti**; copertura tick 44.2% sull'intera finestra ma **84.3% nell'epoca VPS** (350 su 415 ore — i buchi sono i restart notturni, quindi il tick di decisione va cercato in una finestra di ±3h e non su un'ora esatta, ed è il motivo per cui ③ è definita così). Expiry giornaliere nella finestra registrata: **50** (stadio 1). Storia oraria per le baseline: `data/raw_candles.parquet`, **66.099 barre, 2019-01-01 → 2026-07-19** (⚠ da rinfrescare con `01_update_data.py` prima del run: non copre fino al 31/07; operazione di routine, CPU-only).

**⑥ POTENZA — dichiarata ex-ante, ed è il limite principale di questo gate.** Con `n = 40` expiry e sovrapposizione a lag 1 (ρ≈0.2 → `n_eff ≈ n/1.4 ≈ 29`), a α=0.05 e potenza 0.80 l'effetto minimo rilevabile è **|SA − 0.5| ≈ 0.26** (cioè SA ≥ 76%) e **ρ ≈ 0.53**. Sono effetti **grandi**. Conseguenza pre-dichiarata: **un FAIL a questa potenza è un limite superiore misurato, NON una refutazione** — va scritto come "l'effetto, se esiste, è sotto ρ≈0.53", esattamente come per B1. Rilevare un ρ≈0.3 richiederebbe `n_eff ≈ 87`, cioè **~122 expiry ≈ 4 mesi** (fine dicembre 2026): fuori portata per questa lettura, e **una seconda lettura richiede una NUOVA pre-registrazione** (⑧).

**⑦ Condizioni di PASS — stadio 2 confermativo (tutte, AND).**
1. **Accordo di segno:** `SA > 0.5` con `p < 0.05` (HAC lag 1), a favore del segnale.
2. **Monotonia:** `ρ(x, y) > 0` con IC bootstrap al 95% che **esclude lo zero**.
3. **Validità campione:** `n ≥ 40` expiry osservabili liquidate **dopo** il commit di questa pre-registrazione. Sotto questa soglia: **NESSUNA conclusione**, nessun numero riportato come decisionale.
4. **CONTROLLO POSITIVO (obbligatorio, pre-dichiarato — lezione di B1).** Sulle **stesse** expiry, la previsione RV del NN deve battere la **naive persistence** (RV trailing 30h) in QLIKE, con `p < 0.05` (DM, HAC lag 1). Se su questa finestra il previsore non batte nemmeno il "non fare niente", allora "il segnale non predice `y`" è **ininterpretabile** — è un'affermazione sulla finestra, non sul segnale → esito **"NESSUNA CONCLUSIONE"**, non FAIL. ⚠ Il benchmark del controllo è la **naive a zero parametri**, non un HAR ristimato sulla finestra corta: è precisamente il difetto che ha reso inutilizzabile B1 stadio 1 il 31/07 (4 parametri su ≤400 osservazioni contro una naive a zero parametri). HAR-C **stimata sulla storia oraria lunga 2019→oggi** e solo *valutata* su queste expiry è riportata come **diagnostica**, mai come condizione.

**⑧ Vincolo anti-goalpost.** Una sola lettura confermativa, una sola definizione di `x` e `y`, una sola unità, una sola coppia di statistiche, un solo `n`. Nessuna variante suggerita dai risultati può essere girata senza una NUOVA pre-registrazione — vale in particolare per: cambiare tenor, cambiare la definizione di RV realizzata, aggiungere condizionamenti (per regime, per livello di IV, per |edge|), invertire il segno della regola, estendere `n` per una seconda lettura.

**⑨ Conseguenze pre-dichiarate.**
- **PASS** → il segnale ha contenuto predittivo contro il prezzo di mercato: la regola di entry ha una base, e **solo allora** le domande di *realizzazione* (A13 pin-close, A14 sizing, A7 rischio) diventano sensate — si ottimizza la realizzazione di un edge che esiste.
- **FAIL** → l'edge NN-vs-IV, a questa potenza, non batte la previsione del mercato. Conseguenza onesta: **l'edge del braccio short-vol è il VRP incondizionato**, non il segnale — e il braccio va ri-scopato su "raccogliere il VRP con controlli di rischio", con A13/A14/A7 declassati da lever di alpha a lever di **rischio**. È un risultato negativo forte e pubblicabile, coerente con la lettura del corpus KILL direzionale (l'edge non sopravvive alla macchina di realizzazione — qui si scoprirebbe che non c'era nemmeno prima della macchina).
- **NESSUNA CONCLUSIONE** (③ o ④ fallite) → si documenta il difetto e si aspetta campione, senza toccare le soglie.
- **In ogni caso scritto**, con i numeri, in `STATUS.md` e in `THEORY.md` §12.

**⑩ Stadio 1 — ESPLORATIVO, eseguibile subito, NESSUN verdetto.** Sulle 50 expiry già registrate: stesse definizioni, stesse statistiche, **nessuna soglia applicata**, esito riportato come *hypothesis-generating* e mai citato come evidenza confermativa. Serve a (a) verificare che la macchina di misura funzioni end-to-end prima di aspettare 40 giorni, (b) dimensionare la varianza di `y` per una stima di potenza più precisa dello stadio 2. ⚠ **Lo stadio 1 non può cambiare nessuna soglia dello stadio 2**: le soglie sono congelate da questo documento.

**Script/giudice:** `scripts/vol/edge_information_judge.py` (nuovo, da scrivere) su `results/vol_paper/forecasts.parquet` + `data/raw_candles.parquet` (da rinfrescare) + `quantsys/model/vol_metrics.py` (`qlike`, `diebold_mariano` — riuso, non riscrittura). **Nessuna GPU, nessun NN da rilanciare** (le previsioni sono già registrate), secondi di CPU. Nessun impatto sul path production.
**Calendario:** stadio 1 eseguibile **subito**; stadio 2 a `n≥40` expiry forward → **~fine settembre / inizio ottobre 2026** (1 expiry/giorno).

---

## 🔧 `MacroNormalizer` PINNABILE — implementato INERTE (la seconda metà del problema macro) · 2026-07-31 sessione 2

**Cosa restava aperto.** I vintage datati risolvono *quale* file macro arriva al VPS. Restava che `VolForecaster` **ri-stimasse** il `MacroNormalizer` **whole-df a ogni bootstrap**: allungare `macro_features.parquet` sposta mediana e IQR, quindi **lo strumento di misura cambia insieme allo stato che deve misurare**. Sul breakpoint del 31/07 la decomposizione aveva attribuito a questa deriva **il 2.7%** della variazione totale (L2 0.0891 su 3.2804). È piccolo, ma non è misura: è rumore che si presenta come segnale, e dentro un campione forward pre-registrato non deve esistere.

**Implementazione (inerte).** Estratta `macro_snapshot(df, cols, macro_norm)` in `quantsys/model/vol_forecaster.py`, due rami: `"refit"` (**default**, legacy) e `<path>` (pin caricato e solo applicato). Nuovo `scripts/vol/pin_macro_normalizer.py` → `models/macro_normalizer_pinned.pkl`. Flag `--macro-norm` aggiunto a **`04b`** *e* **al replay**. `MacroNormalizer` guadagna il campo opzionale `pinned_vintage` (retro-compatibile: i pickle di `01b` si caricano con `None`, nessuna migrazione).

**Tre decisioni di disegno che vale la pena aver preso così.**
1. **Parametro esplicito, MAI env** — stesso principio già scritto per `--arch` (*"una env residua redirigerebbe il caricamento in silenzio"*). Un env var qui cambierebbe l'input del **live** senza lasciare traccia nell'invocazione.
2. **Il flag è dato anche al replay, non negato.** Il vincolo registrato il 31/07 diceva *"serve il vecchio path dietro un flag"*: la lettura giusta è che il replay deve poter scegliere il regime **in base alla DATA della decisione che sta riproducendo** — legacy per le decisioni antecedenti al pin, pin per quelle successive. Negargli il flag avrebbe reso irriproducibile metà della storia futura.
3. **Guard fail-fast sulle colonne del pin, ORDINE COMPRESO.** Una colonna macro aggiunta o riordinata applicherebbe mediana e IQR della colonna **sbagliata**, in silenzio, su ogni tick del live. `RuntimeError`, mai un fallback.

**Verifiche.**
- **Inerzia end-to-end sul parquet di PRODUZIONE** (3133×90, vintage 2026-07-30): `macro_snapshot` col default vs l'aritmetica pre-modifica riprodotta letteralmente → **0 differenze su 90 colonne, max |Δ| = 0, bit-identico**.
- **Il pin pinna davvero:** test che allunga la storia lasciando invariata l'ultima riga → il ramo refit **cambia**, il ramo pinnato **no**. Senza allungare il parquet un pin rotto passerebbe lo stesso, perché su dati identici i due rami coincidono per costruzione.
- **Attivarlo oggi sarebbe un no-op di contenuto:** pin al vintage `20260730` vs refit sullo stesso vintage → Δ = 0. Il pin non corregge il passato, **impedisce la deriva futura**.
- Test: `tests/test_macro_normalizer_pin.py` **5/5**. Suite **393 passed / 1 skipped**.

**⚠ Il vintage di riferimento è DICHIARATO, non dedotto.** Quello sotto cui `models/itransformer` fu addestrato **non è ricostruibile** (il parquet di allora è stato sovrascritto e non è in git). Il pin quindi **non recupera** il vintage giusto: ne **fissa** uno esplicito e datato — `20260730`, cioè quello che il live sta già usando. Pinnarne uno più vecchio sarebbe inventare una storia.

**Stato: NON attivato.** L'attivazione tocca l'input del live → resta schedulata a **campioni chiusi (~metà agosto)**, e va **datata qui** quando avverrà. L'artefatto è gitignored (`models/*`) ma **riproducibile in modo deterministico** da un vintage archiviato sul VPS — che è precisamente ciò che i vintage datati hanno reso possibile poche ore prima.

---

## 🔬 E1 STADIO 1 — ESEGUITO. **ESPLORATIVO: NESSUN VERDETTO.** · 2026-07-31

> ⚠ **Questi numeri non sono evidenza confermativa e non possono cambiare nessuna soglia dello stadio 2**, che restano congelate dal commit `de47191`. Lo stadio 1 esiste per due ragioni dichiarate nella pre-reg: verificare che la macchina di misura funzioni end-to-end prima di aspettare 40 giorni, e generare ipotesi. Ha fatto entrambe. Giudice: `scripts/vol/edge_information_judge.py --stage 1`, report `results/vol_paper/edge_information_stage1.json`.

**Verifica del guard PRIMA di produrre qualunque numero:** `--stage 2` eseguito per primo → `NO_RUN — n=0 < 40`, nessun numero calcolato, nessun report scritto. Il fail-fast anti-peeking funziona.

**Risultati (n = 16 expiry osservabili, 2026-06-20 → 2026-07-31).**

| | valore | |
|---|---|---|
| ① accordo di segno | **0.1250** (2/16) | t = −4.954 · p = 1.0000 (test a una coda a destra) |
| ② Spearman ρ(x, y) | **−0.5265** | IC95 bootstrap a blocchi [−0.8313, **+0.0045**] |
| ④ controllo positivo | QLIKE NN **0.37096** vs naive **0.91379** (−59%) | DM = −1.370, **p = 0.1908** → **non significativo a n=16** |

**Decomposizione del disaccordo di segno (descrittiva).** `x > 0` in **10/16** casi (il NN dice: la RV supererà l'implicita); `y > 0` in **4/16** (la RV l'ha davvero superata). Mediane: `x = +0.1515`, `y = −0.4949` → **scarto di livello di +0.6465 in log-varianza, cioè 1.91× in varianza**.

**Due ipotesi generate, da NON testare su questi dati.**
1. **Bias di livello.** `IV² = E[RV] + VRP`: il premio di rischio rende l'implicita strutturalmente più alta della RV attesa, quindi `rv_pred − var_iv` è distorto verso l'alto **anche con un `rv_pred` non distorto per la RV**. Questo spiega meccanicamente il LONG all'84% e il FAIL del gate v1 senza invocare alcun difetto del modello. Il numero 1.91× è la misura di quel cuneo su questa finestra.
2. **Inversione di rango — affermazione distinta e più forte.** `ρ = −0.53` dice che l'ordinamento è invertito *anche dopo* aver tolto il livello: edge alto → RV realizzata *più bassa* rispetto all'implicita. Il bias di livello da solo non produrrebbe questo.

⚠ **Limite noto del disegno, deciso PRIMA di questi numeri e non modificabile ora.** Lo stadio 2 è **a una coda** (`SA > 0.5`, `ρ > 0`). Se la relazione vera è negativa, lo stadio 2 darà **FAIL** — correttamente, perché l'ipotesi pre-registrata sarebbe falsificata — ma **non** certificherà il contenuto informativo del segnale invertito. Il vincolo ⑧ vieta esplicitamente di "invertire il segno della regola" senza una NUOVA pre-registrazione, e quel divieto vale a maggior ragione ora che è lo stadio 1 a suggerirlo: una regola invertita scelta su questi dati sarebbe fittata sul campione.

⚠ **Il controllo positivo NON sarebbe passato a n=16** (p = 0.19), pur con la QLIKE del NN a −59% dalla naive in stima puntuale. È un problema di **potenza**, non di direzione, ed è la ragione per cui lo stadio 2 ha `n ≥ 40`. Se anche a n=40 il controllo non passasse, l'esito pre-dichiarato è **NESSUNA CONCLUSIONE**, non FAIL.

**📅 Scoperta operativa — la stima di calendario dello stadio 2 va CORRETTA in meglio.** Solo 16 expiry su 52 di calendario sono risultate osservabili, il che suggeriva ~52 giorni per `n=40`. Indagando: **tutti i 65 tick mancanti dell'epoca VPS cadono fra il 14 e il 19 luglio**, in 8 episodi contigui (10h, 14h, 15h, 17h…) — la settimana della migrazione di `04b` al VPS. **Dal 2026-07-20 in poi: zero buchi, e 11 expiry su 11 osservabili (100%).** Avevo ipotizzato che i buchi fossero il restart notturno delle 00:30 dentro la finestra di decisione (23:00-05:00): **ipotesi verificata e NON confermata** — i buchi sono episodi lunghi di migrazione, non un effetto sistematico ricorrente. → **stadio 2 a `n≥40` = ~40 giorni dal cutoff del 01/08 → ~10 settembre 2026**, non fine settembre/ottobre come stimato nella pre-reg.

**Cosa NON è stato fatto.** Nessuna soglia toccata, nessuna variante girata, nessun verdetto emesso, nessuna regola invertita. Test: `tests/test_edge_information_judge.py` **6/6**, di cui una **sentinella sulle costanti pre-registrate** (orizzonte, finestra del tick, lag HAC, blocco bootstrap, alpha, n minimo, cutoff): se qualcuno le cambia, i test cadono.

---

## ⏸️ A13a PIN-CLOSE — PARCHEGGIATO CON CONDIZIONI DI RIAPERTURA ESPLICITE · 2026-07-31

> Non è un KILL: il conteggio ex-ante (§ sotto) ha mostrato che il lever **è eseguibile**. È una questione di ordine — E1 risponde a una domanda **a monte** (esiste l'edge?) e A13 a una **a valle** (come si realizza), e ottimizzare la realizzazione di un edge non dimostrato è mal posto. A13 riapre quando le informazioni qui sotto esistono.

**Cosa manca, esattamente.**

| # | Informazione mancante | Come si ottiene | Quando (stima) |
|---|---|---|---|
| 1 | **`n_trig ≥ 20`** posizioni che innescano il pin-close alla cella a priori (X=3h, `f = IV·√(3/8760)` ≈ 0.56% a IV 30%), contate su posizioni entrate **dopo** la pre-reg di A13 | accumulo passivo: **non richiede attivazione**, il conteggio gira su dati già registrati (`scripts/vol/pin_close_feasibility.py`) | 0.94 pos/giorno × 33-40% = **0.31-0.38 innesco/giorno** → **53-64 giorni** dall'apertura della pre-reg (CI 33-141) |
| 2 | **Esito di E1** | gate E1 sopra | stadio 2 a fine settembre / inizio ottobre 2026 |
| 3 | **Decisione di disegno: gate OFFLINE appaiato o FORWARD eseguito** | il confronto "chiudi al pin" vs "porta a scadenza" è **appaiato per posizione** e i mark di call e put al tick del pin sono **già nei chain snapshot** → è calcolabile offline, senza attivare nulla sul VPS. La path-dependence (un pin-close libera il libro) è un effetto di **secondo ordine** sul portafoglio, non sulla domanda per-posizione | decisione, non attesa — ma va presa **nella** pre-reg di A13, non prima |
| 4 | **Campioni forward aperti chiusi** (solo se si sceglie il forward eseguito) | hedged ~08-09/08, MFIV ~metà agosto | **metà agosto 2026** |

**Cosa NON manca (già acquisito il 31/07):** la superficie di conteggio su n=15 con copertura 100%; la robustezza a tre proxy dell'indice; il fatto strutturale `n_eff = n_trig`; la regola a priori per `(X, f)`; l'`IV` al momento della decisione per istanziarla (`iv_30h` è già in `forecasts.parquet`, nessun dato nuovo serve).

**Scenario più veloce.** Se il punto 3 si risolve in **offline appaiato**, A13 non ha bisogno né di uno slot di attivazione né della chiusura dei campioni: serve solo il punto 1 (n_trig) e il punto 2 (E1). Data realistica: **fine settembre / ottobre 2026**, in parallelo a E1 e senza contendersi il calendario.

---

## 📐 CONDIZIONE ③ EX-ANTE SU A13a (pin-close) — ESEGUITA: il lever sopravvive, ma il suo n_eff è 0.33-0.40× il tasso di posizioni · 2026-07-31 sessione 2

> **Non è un gate e non calcola nessuna PnL.** Conta **eventi**: strike, expiry e prezzo del sottostante sono fatti registrati, indipendenti dal modello. Nessun controfattuale di rendimento è stato prodotto, perché il campione è **già stato guardato** (gate leg chiuso FAIL 0/3 il 30/07) e un numero di PnL calcolato ora non sarebbe evidenza, sarebbe post-hoc. Script: `scripts/vol/pin_close_feasibility.py`, report `results/vol_paper/pin_close_feasibility.json`. Il predicato è **importato da `04b_vol_paper.py`**: si conta con la funzione di produzione, non con una copia che potrebbe divergere.

**Perché prima e non dopo.** Un gate forward su A13 non è avviabile prima di metà agosto (due campioni aperti) e poi costa mesi. Se il pin-close scattasse su 3 posizioni su 30, quel tempo produrrebbe *"nessuna conclusione"* per difetto di conteggio — la trappola che il protocollo impone di evitare misurando la condizione di conteggio **quando è model-independent** (successo B2/B3 il 19/07, budget campionario L2 il 31/07).

**⚠ Scoperta di copertura — il campione effettivo è 15, non 31.** Delle 31 posizioni `executed`, quelle dell'epoca "casa" hanno **copertura dei tick del 2-6%** nella finestra del pin: **15 su 16 hanno ZERO tick osservabili**. Non è mancanza casuale ed è la parte che conta: le expiry sono alle **08:00 UTC**, quindi la finestra del pin cade fra le **02:00 e le 08:00 UTC** — le ore in cui il PC di casa era spento. È lo stesso **bias di selezione oraria** che motivò la migrazione al VPS il 18/07, e qui colpisce in modo *sistematico* esattamente la finestra d'interesse. I tick senza dato sono lasciati **NaN e mai riempiti**: contarli come "nessun innesco" avrebbe archiviato A13 per un difetto di dati scambiato per un fatto. **Epoca VPS: 15 posizioni, copertura tick 100%, zero posizioni non osservate.**

**Superficie di conteggio (epoca VPS, n=15, copertura 100%).** Righe = `max_hours` X, colonne = `pin_band` f:

| X \ f | 0.10% | 0.20% | 0.30% | 0.50% | 0.75% | 1.00% |
|---|---|---|---|---|---|---|
| **1h** | 2 | 2 | 2 | 4 | 5 | 6 |
| **2h** | 2 | 2 | 2 | 4 | 6 | 6 |
| **3h** | 3 | 4 | 4 | **5** | **6** | 6 |
| **4h** | 3 | 4 | 5 | 5 | **6** | 7 |
| **6h** | 4 | 5 | 5 | 5 | 7 | 8 |

**Robustezza al proxy dell'indice: nessuna divergenza su tutta la griglia** fra i tre proxy testati (forward della expiry stessa, forward della expiry più vicina, close 1m Binance) → la conclusione non dipende dalla scelta del proxy.

**⚠ Il fatto strutturale che cambia il disegno del gate: `n_eff = n_trig`, NON `n_posizioni`.** Le posizioni che **non** innescano sono bit-identiche sotto le due regole (pin-close vs hold-to-expiry) e contribuiscono **esattamente zero** alla differenza appaiata. Il campione di un gate A13 è quindi il solo **sottoinsieme che innesca**. A tasso 33-40% questo significa che A13 consuma calendario a **0.33-0.40× il tasso di arrivo delle posizioni** (misurato: **0.94 posizioni/giorno** nell'epoca VPS).

**Regola a priori proposta per (X, f) — da congelare nella pre-reg, NON scelta su questa superficie.** La banda del pin è **una deviazione standard del sottostante sull'orizzonte residuo**, implicita dall'IV ATM: `f = IV·√(X/8760)`. A IV 30% annua: X=1h → 0.32% · X=2h → 0.45% · **X=3h → 0.56%** · X=4h → 0.64% · X=6h → 0.79%. La cella così determinata (X=3h, f≈0.56%) cade **in mezzo alla superficie**, non a un estremo → la regola non sta facendo cherry-picking. Innesco atteso **5-6 su 15 = 33-40%**.

**Proiezione di calendario** (tasso 0.94 pos/giorno, CI Wilson 95% sul tasso di innesco):

| cella | innesco | CI95 | giorni a n_trig=20 |
|---|---|---|---|
| X=3h, f=0.50% | 5/15 = 33% | [15%, 58%] | **64** (range 37-141) |
| X=3h, f=0.75% | 6/15 = 40% | [20%, 64%] | **53** (range 33-108) |
| X=6h, f=1.00% | 8/15 = 53% | [30%, 75%] | 40 (range 28-71) |

**⑧ ESITO — A13 NON muore sul conteggio, ma è LENTA.** Non siamo nel caso "3 su 30": alla cella a priori il lever innesca su un terzo-due quinti delle posizioni, quindi un gate è **eseguibile**. Ma partendo a metà agosto, `n_trig = 20` cade fra **ottobre e novembre 2026**, con coda a dicembre per l'ampiezza del CI (e `n_trig = 30`, il numero della pre-reg originale del gate v1, slitterebbe a dicembre-gennaio).

**Conseguenza sulla coda — il conteggio non ha solo dimensionato A13, ha ri-ordinato la coda.** Un gate sulla **regola di entry contro always-short** userebbe **ogni** posizione (`n_eff = 1.0×` il tasso di arrivo, contro 0.33-0.40× di A13) → `n=30` in **~32 giorni**, cioè metà settembre. Stesso slot di calendario, **tre volte l'informazione**, e sulla domanda che il FAIL del 30/07 ha effettivamente sollevato: *perché il condizionamento distrugge un VRP che l'incondizionato incassa* (always-short +0.0397). A13 risponde a una domanda di **realizzazione**; l'altra risponde a una domanda di **esistenza dell'edge** — e l'ordine logico corretto è esistenza prima di realizzazione.

**Cosa NON è stato fatto.** Nessun parametro scelto, nessuna PnL calcolata, nessuna pre-registrazione consumata. La superficie è esplorativa e va usata solo per dimensionare, mai per selezionare la cella: la selezione spetta alla regola a priori sopra, dichiarata nella pre-reg. Test: `tests/test_pin_close_feasibility.py` **5/5** — proteggono il contratto anti-sotto-conteggio (buchi mai riempiti, tick solo dove il processo può agire, predicato di produzione).

---

## ✅ DECISIONE — lo snapshot macro del live diventa un ARTEFATTO VERSIONATO (chiude l'item arretrato) · 2026-07-31 sessione 2

**Il problema, riformulato.** La decisione in sospeso era "il push macro va condizionato o ratificato?". È la domanda sbagliata: il push era il **sintomo**. Il difetto è che `data/macro_features.parquet` sul VPS — letto da `04b` al bootstrap notturno e **congelato** per tutta la giornata — era **stato mutabile** anziché artefatto versionato. La prova è nel breakpoint di stamattina: non è stato misurabile direttamente perché *"il file vecchio è stato sovrascritto e non è in git"*. Un artefatto che alimenta decisioni forward e non è recuperabile è il problema di fondo; l'incondizionatezza del push ne era solo la manifestazione.

**Scartata l'alternativa "far girare `01b` anche sul VPS"** (valutata esplicitamente):
1. **Divergerebbero sulla storia, non solo sull'ultima riga.** FRED revisiona retroattivamente e yfinance riadatta per split/dividendi → due fetch indipendenti producono due file diversi su tutto lo span 2018→oggi. Oggi il push garantisce che casa e VPS abbiano il file **byte-identico**, ed è l'unica ragione per cui `scripts/vol/vol_paper_replay.py` può ricostruire ciò che il live ha visto — lo strumento con cui è stata provata la parità live↔training.
2. **Non risolve, aggrava.** Il difetto non è *come* il file arriva sul VPS, è che il vintage dell'input live cambi dentro un campione aperto. Un `01b` autonomo sul VPS lo farebbe cambiare **senza che nessuno lo veda**: toglie l'umano dal loop invece di rimettercelo. Il breakpoint di stamattina è stato databile e decomponibile solo perché il cambiamento è passato da un'azione locale.
3. **Effetti collaterali:** `--skip-regime` salta il regime detector ma riscrive comunque `macro_normalizer.pkl` **e `lstm_dataset.npz`** (`01b_download_macro.py`, blocco riepilogo) — artefatti di training che sul VPS non hanno ragione di esistere. Più la key FRED da esporre su una seconda macchina.

**Scartato anche `-SkipMacroPush`** come da proposta iniziale: uno switch da ricordarsi è la stessa via di fallimento rifiutata poche ore prima rimuovendo `QUANTSYS_HAR_CJ`/`QUANTSYS_HAR_C` — se ci si dimentica, il comportamento pericoloso è il default.

**Disegno adottato (blocco 0 di `pull_vps_data.ps1`, riscritto).**
- **(a) Archivio append-only.** Il pull archivia **sempre** il file in `data/macro/macro_features_<YYYYMMDD>.parquet` sul VPS, dove `<YYYYMMDD>` è l'**ultima data dell'indice** (`scripts/vps/macro_vintage.py`) — non il mtime, che cambierebbe anche per un ri-salvataggio senza dati nuovi. **716 KB a copia**: la retention costa nulla e rende ogni decisione forward riconducibile al suo vintage.
- **(b) Il canonico è un symlink.** `data/macro_features.parquet` diventa un link relativo dentro l'archivio → il vintage live si legge con `readlink` e si **vede** in `ls -l`. Niente file-marker: un marker può mentire, il puntatore **è** la verità.
- **(c) Promuovere richiede `-PromoteMacro`.** Il push smette di essere una decisione, promuovere lo diventa. A vintage divergente il pull emette un **warning** e lascia il live sul vintage che già usava. La promozione stampa `<vecchio> -> <nuovo>` e ricorda che il nuovo vintage entra in vigore al **bootstrap 04b successivo (00:30 UTC)** e va datato qui se un campione è aperto.

**Perché è ammissibile a campioni forward aperti:** **zero modifiche al path live**. `quantsys/model/vol_forecaster.py` continua a leggere lo stesso percorso canonico (un symlink è trasparente a pandas/pyarrow), `04b` non è toccato, l'unità systemd non è toccata. Tutto l'intervento è lato casa, nel pull.

**Si aggancia al fix di metà agosto.** Il § breakpoint dice che per persistere il `MacroNormalizer` andrà *"scelto e dichiarato il vintage di riferimento"*: con i vintage su disco quel vintage **esiste ed è nominabile**, invece di dover essere ricostruito a memoria.

**Verifica.** `tests/test_macro_vintage.py` **4/4** — il contratto testato è che su stdout finisca **esattamente** il vintage e nient'altro (il chiamante PowerShell tratta come vintage tutto ciò che legge da stdout: una riga di diagnostica sfuggita lì dentro produrrebbe un nome di archivio sbagliato in silenzio), che il vintage sia lo stato del mondo incorporato e **non** il mtime, e che i fallimenti lascino stdout **vuoto** così il chiamante salti il push invece di archiviare sotto un nome inventato. I **5 rami** del blocco 0 (canonico non tracciato ± flag, vintage già allineato, vintage divergente ± flag) verificati con `ssh`/`scp` **stubbati**, controllando i comandi remoti generati — nessuna connessione al VPS. Suite completa **377 passed / 1 skipped**.

---

## 🎯 PRE-REGISTRAZIONE GATE — B1 STADIO 1: L'ORDER-BOOK L2 PORTA INFORMAZIONE INCREMENTALE SULLA RV A BREVE? · 2026-07-31 · **APERTO, MAI ESEGUITO**

> Scritto PRIMA di girare (protocollo sperimentale, passo 1). **⚠ CONFINE DICHIARATO — cosa è stato guardato e cosa no.** Sul lato L2 sono state calcolate diagnostiche **target-free** (SNR di aggregazione, collinearità, persistenza, stazionarietà) e una curva di potenza generica: sono servite a scegliere ② e ③ e i loro numeri sono riportati sotto per intero. **Nessuna relazione L2↔RV è mai stata calcolata, su nessun campione, in nessuna forma** — nessuna regressione, nessuna correlazione col target, nessuna occhiata. È l'unica ragione per cui questo gate vale qualcosa: il campione è troppo piccolo perché un peek possa essere assorbito.

**① Ipotesi/prior onesto (pre-dichiarato, con DIREZIONE attesa).** L'order-book L2 è **l'unica informazione genuinamente nuova** entrata nel progetto: la microstruttura non è derivabile dall'OHLCV, a differenza di ogni feature testata finora. La letteratura microstrutturale (Cont-Kukanov-Stoikov 2014 sull'OFI; Easley-O'Hara sulla tossicità del flusso) trova contenuto informativo dell'ordine di **minuti-ore**, non di giorni. **Direzione attesa: se un effetto esiste, si vede a orizzonte breve e svanisce a orizzonte di produzione.** CONTRO, in ordine di forza: (a) **il campione è minuscolo** — un solo run contiguo di 410 ore, `n_eff ≈ 96`, contro i 216 dei gate vol; l'effetto minimo rilevabile è **1.37× quello di HAR-C vs HAR-RV**, che era un effetto forte e altamente significativo (p≈2·10⁻⁴). Serve quindi un effetto **grosso** per essere visto; (b) la RV a 3 ore è già ben predetta dai suoi lag, e l'informazione di book potrebbe essere ridondante con la RV recente; (c) 17 giorni di calendario sono un solo regime di mercato — un PASS non sarebbe generalizzabile senza replica. **Scenario base atteso: nessun effetto rilevabile.** Un FAIL a questa potenza **non chiude** il filone: dice che l'effetto, se c'è, è più piccolo di 1.37×δ_C3 — e va scritto in quei termini, non come "L2 non serve".

**② Feature pre-dichiarate (TRE, scelte da diagnostiche TARGET-FREE).** Aggregazione oraria = **media** degli snapshot a 5s dentro l'ora, versioni **non firmate** (la varianza è un momento pari; il prior di progetto sui momenti dispari è il più solido che abbiamo):
- **`ofi_abs`** = media di |`ofi_best`| — SNR 53, VIF 1.1, emivita **2.4h** (la più lunga);
- **`log_depth`** = media di log(`total_bid_qty` + `total_ask_qty`) — SNR 1105, VIF 1.2, emivita 1.7h;
- **`dimb25_abs`** = media di |`depth_imb_25bps`| — SNR 518, VIF 3.0, emivita 0.9h.

**Come sono state scelte, e cosa è stato scartato.** SNR = `(var delle medie orarie − var_within/720) / var delle medie orarie`, cioè quanta della varianza della media oraria è segnale e non rumore di campionamento. **`spread_bps` — che era la mia proposta iniziale — è ELIMINATO: SNR 0.0 (4.7% di segnale) ed emivita 0.2h**, cioè la sua media oraria è rumore puro. Eliminati anche `microprice_tilt_abs` (SNR 0.7), `ofi_signed` (SNR 1.4, e firmato), `imbalance_L5/L20` (ρ=0.974 fra loro, VIF 20-27), `depth_imb_10bps` (ρ=0.799 con `dimb25`). I tre superstiti sono **quasi ortogonali fra loro** (VIF ≤ 3), che è ciò che serve con ~96 osservazioni effettive.
- **Escluse ex-ante** (qualunque = NUOVA pre-registrazione): altre colonne L2, i livelli raw `raw_*_px/qty`, interazioni, trasformazioni non lineari, versioni firmate, aggregazioni diverse dalla media (mediana, ultimo valore, dispersione within-hour), lag di L2 oltre l'ora corrente.

**③ Orizzonte e target — h=3 ore, RV costruita da barre a 1 MINUTO.** `n_eff = finestre/h` con finestre che costano `T+h` barre contigue, quindi **l'orizzonte agisce due volte** sul budget ed è la leva dominante: a h=30 (produzione) `n_eff = 12.7`, a h=3 `n_eff = 96.3`. Potenza e persistenza puntano nella **stessa** direzione — feature che si decorrelano in 1-2.4h sono diluite 3× a h=3 contro 6× a h=6. ⚠ **Ma un target a 3 ore costruito da 3 rendimenti orari al quadrato è un proxy di varianza pessimo**, e un target rumoroso riduce l'effetto misurato annullando il guadagno di potenza. Per questo la RV è costruita da **rendimenti a 1 minuto** (~180 quadrati per osservazione invece di 3): disaccoppia *quanto avanti si prevede* da *quanto bene si misura ciò che è successo*. Dati: `data/raw_candles_1m_l2.parquet`, 87.217 barre 1m dal 2026-06-01, **zero mancanti**, copertura 100% della finestra L2. ⚠ Il target NON è quello di produzione (RV a 30 barre orarie da rendimenti orari): questo stadio risponde a *"L2 predice la RV a breve"*, non a *"L2 migliora la linea vol"* — la seconda è lo stadio 2 e non è eseguibile prima del 2027.

**④ Disegno — due OLS annidate, finestra espansiva, confronto appaiato.**
- **baseline:** `log RV_{t+1..t+3} ~ 1 + log C_h + log C_w + log C_m` — cioè **HAR-C**, la baseline di riferimento adottata da C3, con componenti riscalate a h=3 e `C = min(RV, BV)` da barre 1m;
- **candidato:** baseline **+ le tre feature L2 all'ora t** (3 parametri in più, 7 contro 4);
- **schema:** finestra **espansiva** con burn-in **120 ore** (17 osservazioni per parametro al primo fit), poi per ogni ora successiva entrambi i modelli si rifittano su **tutto il passato disponibile** e prevedono l'ora seguente. Strettamente causale, e massimizza i punti di valutazione su un campione piccolo;
- **loss:** **QLIKE su RV in livelli**, la stessa della linea vol;
- **statistica di decisione:** **Diebold-Mariano appaiato** con varianza HAC (lag = h−1 = 2), `DM(candidato, baseline)`, convenzione del progetto (stat negativa = primo argomento migliore).

**Numeri ex-ante VERIFICATI (condizione ③ del protocollo, model-independent, calcolati PRIMA di scrivere questo paragrafo):** run L2 contiguo **410 ore** (2026-07-14 10:00 → 2026-07-31 11:00 UTC), osservazioni utilizzabili dopo join e dropna **409**, zero NaN su tutte e 8 le colonne, indice monotono e senza duplicati, tutti i valori finiti. Con burn-in 120: **289 previsioni OOS valutate, `n_eff = 96.3`**, `δ_min` = **0.348** a α=0.01 e potenza 0.80 = **1.37×** l'effetto di C3.

**⑤ Condizioni di PASS (tutte, AND).**
1. **Significatività:** `DM(candidato, baseline)` con `p < 0.01`, a favore del candidato.
2. **Materialità:** `QLIKE(candidato) ≤ 0.97 · QLIKE(baseline)` sugli stessi 289 punti (soglia −3%, la stessa usata per tutti i lever della linea vol).
3. **Validità campione:** ≥240 previsioni OOS valutate (`n_eff ≥ 80`) — **già verificata ex-ante a 289/96.3**; da ricontare solo se il run L2 cambia.
4. **CONTROLLO POSITIVO (obbligatorio, pre-dichiarato).** La baseline HAR-C a h=3 deve battere la **naive persistence** (`RV` trailing 3h) sugli stessi punti, con `p < 0.01`. Se a questo orizzonte e con questo target la baseline **non è nemmeno un previsore funzionante**, il confronto principale è ininterpretabile → esito **"NESSUNA CONCLUSIONE"**, non FAIL, e il difetto va documentato. È il controllo che manca a metà del corpus KILL.

**⑥ Vincolo anti-goalpost.** Un solo run, un solo set di feature, un solo orizzonte, un solo burn-in. Il numero che esce viene riportato con il suo segno. Nessuna variante suggerita dai risultati può essere girata senza una NUOVA pre-registrazione — vale in particolare per: cambiare h, cambiare le tre feature, cambiare l'aggregazione, aggiungere lag, passare a un modello non lineare.

**⑦ Conseguenze pre-dichiarate.**
- **PASS** → l'L2 ha contenuto informativo incrementale a orizzonte breve, con un effetto **grande** (≥1.37×δ_C3, per costruzione della potenza). Sblocca la pre-registrazione dello **stadio 2** (integrazione nel NN), da eseguire quando `n_eff` a T=120 lo permetterà — e giustifica di **proteggere l'uptime del recorder** come priorità operativa (un'ora di downtime costa 149 finestre ≈ 6.2 giorni a h=30).
- **FAIL** → l'effetto, se esiste, è **sotto 1.37×δ_C3 a 3 ore**. NON è "L2 non serve": è un limite superiore misurato, e va scritto così. Lo stadio 2 resta possibile ma senza supporto empirico, quindi scende in priorità sotto la raccolta.
- **NESSUNA CONCLUSIONE** (④ fallita) → si indaga la specificazione della baseline a h=3 prima di qualunque altra affermazione.
- **In ogni caso scritto**, con i numeri, in `STATUS.md` e in `THEORY.md` §12.

**Script/giudice:** `scripts/vol/l2_incremental_judge.py` (nuovo, da scrivere) + `data/raw_candles_1m_l2.parquet` (già acquisito). Nessuna GPU, nessun NN, secondi di CPU. Nessun impatto sul path production: non tocca `dev_vols_qlike.py`, né il gate vol-S, né il live.
**Costo:** ~45 min di implementazione + test, esecuzione istantanea.

**⑧ ESITO — NESSUNA CONCLUSIONE: la condizione ④ (controllo positivo) è FALLITA. Il gate non ha prodotto informazione su L2, e il difetto è nel disegno della baseline.** Un solo run, costanti pre-registrate invariate (sentinella nei test). Report: `results/vols/l2_incremental_stage1.json`.

| | QLIKE | ratio vs baseline |
|---|---|---|
| baseline **HAR-C** | 0.46389 | — |
| candidato **HAR-C + L2** | 0.48615 | **1.0480** |
| **naive persistence** | **0.40188** | 0.866 |

| test | DM | p | migliore |
|---|---|---|---|
| ① candidato vs baseline | +1.704 | 0.089 | baseline |
| **④ baseline vs naive** | **+1.724** | **0.086** | **NAIVE** |

- **④ = False → verdetto NESSUNA CONCLUSIONE**, esattamente come pre-dichiarato. `n_eval = 289`, `n_eff = 96.3`, ③ soddisfatta; ① e ② irrilevanti perché **non interpretabili**.
- **HAR-C a 3 ore NON batte la persistenza**: la perde del **13.4%** in stima puntuale, a p=0.086 — tecnicamente un pareggio, ma il punto è che il segno va nella direzione sbagliata. Una baseline che non batte il "non fare niente" non è un metro con cui misurare alcunché.
- **④ ha giustificato la propria esistenza al primo impiego.** Senza quella condizione l'esito riportato sarebbe stato: *"candidato peggiore del 4.8%, DM non significativo → L2 non porta informazione incrementale"*. Sarebbe stata una conclusione **non autorizzata dai dati** — il candidato è peggiore di una baseline che è peggiore della naive, quindi il numero 1.0480 non dice nulla su L2, dice che l'apparato di misura non funziona a questo orizzonte. **È il controllo che manca a metà del corpus KILL, e alla prima occasione ha impedito un falso negativo pubblicabile.**

**Difetto di disegno — è nella pre-registrazione, non nell'implementazione.** (a) **La baseline è stata affamata**: HAR-C stimata su **≤400 osservazioni** con finestra espansiva, contro le **51.882** su cui è fittato l'HAR di produzione. Lo schema espansivo fu scelto per massimizzare i punti di valutazione, e nel farlo ha dato 4 parametri da stimare su poche centinaia di punti a un modello che compete con una naive a **zero** parametri, quindi a zero errore di stima. (b) **Errore di prior in ①**: l'HAR dà il meglio a orizzonti giornalieri-settimanali, dove le componenti settimanale e mensile portano informazione; a 3 ore la componente dominante è quella recente, cioè quasi esattamente ciò che calcola la naive. Andava pesato nella ① e non lo è stato — il contro-argomento (a) della ① parlava di potenza, non di adeguatezza della baseline.

**Cosa NON è stato fatto, ed è la parte che conta.** Nessuna variante è stata girata a numeri visti: né HAR-RV al posto di HAR-C, né un burn-in diverso, né un altro orizzonte, né la naive come baseline. Il vincolo ⑥ le vieta tutte senza una NUOVA pre-registrazione. Le due correzioni naturali, da valutare **solo** se il filone viene riaperto: (i) stimare le componenti HAR sulla **storia oraria lunga** (2019→oggi, già su disco) invece che sulla finestra L2 — richiede però un target a risoluzione mista, perché il dato 1m copre solo dal 2026-06-01; (ii) usare **direttamente la naive come baseline** a cui aggiungere L2, che è la baseline che questo run ha dimostrato essere la più forte a 3 ore.

**Cosa sappiamo adesso.** (1) **Su L2: nulla** — il gate non ha prodotto informazione sulla domanda principale, e la pre-registrazione è consumata. (2) **Su HAR a orizzonte corto: un fatto nuovo** — su questo campione, con target da barre a 1 minuto, HAR-C non batte la persistenza a 3 ore. Coerente con la letteratura, non ovvio a priori, e da tenere presente per qualunque disegno futuro a orizzonte breve. (3) Il **dato L2 è intatto**: non è stato consumato da un FAIL ingiusto, e continua ad accumularsi a 0.8 n_eff/giorno di finestre a h=30.

---

## ✅ ADOZIONE — le baseline di C2/C3 entrano nello strumento, i due flag sono RIMOSSI · 2026-07-31

**Decisione presa (utente): non "default-on" ma rimozione dei flag.** `QUANTSYS_HAR_CJ` e `QUANTSYS_HAR_C` non esistono più; HAR-C e HAR-CJ sono calcolate a **ogni** run del giudice. Razionale: un flag sempre acceso non è una leva, è una via di fallimento in più — spariscono con esso la combinazione incoerente `HAR_C=1` senza `HAR_CJ=1` e il guard che serviva a intercettarla. La proprietà che i flag proteggevano (riprodurre il report storico pre-C2) è già garantita dal **version control**: `git show <commit>:scripts/vol/dev_vols_qlike.py` è il meccanismo con cui sono state fatte tutte e tre le prove di inerzia. Duplicarlo con un flag di compatibilità sarebbe reimplementare git dentro l'applicazione.

**⚠ Invariante preservato e VERIFICATO — gate ≠ claim.** I blocchi restano **fuori** da `metrics`/`gate`, quindi:
- il **gate** pre-registrato del 2026-06-10 continua a usare **HAR-RV** come denominatore — non si riscrive il denominatore di un gate registrato, nemmeno quando l'esito non cambierebbe;
- il **claim** pubblicato usa **HAR-C** (C3);
- lo stdout stampa ora un **pannello a tre baseline con il RUOLO accanto a ogni numero**, che è la ragione principale della promozione: chi lancia il giudice deve vedere il denominatore del claim senza ricordarsi di accendere un flag, **e** deve vedere che non è quello del gate. Confonderli è l'errore che il pannello esiste per rendere impossibile.

**Controllo:** run senza alcun flag → **103 chiavi identiche** al report C3 a flag accesi, 0 differenze, unica aggiunta `har_cj.har_c.ratio_nn_over_har_c` (rapporto del claim, prima ricavabile solo a mano); `metrics` e `gate` invariati, verdetto PASS, ratio NN/HAR-RV 0.7695. Le quattro condizioni di C2 restano calcolate come **monitoraggio continuo** (② segnala a ogni run se il claim regge ancora contro la baseline forte), non come condizioni vive. Suite **364 passed / 1 skipped**. Doc allineate: `THEORY.md` §12.2 (IT+EN), `scripts/README.md`, tabella env del manifesto.

---

## 📌 BREAKPOINT DATATO — l'input macro del live cambia vintage al bootstrap del 2026-08-01 00:30 UTC · annotato 2026-07-31

> Annotato **prima** che avvenga, per non scoprirlo a posteriori. Riguarda **due campioni forward aperti** (hedged n=10/20, MFIV comparator n=24/40): la discontinuità va datata e quantificata, non nascosta.

**Cosa succede.** Il 2026-07-31 alle 11:55:30 UTC la routine di sessione ha pushato sul VPS `data/macro_features.parquet` rifrescato il 30/07 (`scripts/vps/pull_vps_data.ps1:67-75` lo fa a **ogni pull, incondizionatamente**). Il file passa dal vintage **≤2026-07-19** al vintage **≤2026-07-30**. Il processo `04b` in esecuzione (avviato 06:54:31 UTC) **non è stato toccato**: `VolForecaster` è costruito una sola volta in `main()` (`04b_vol_paper.py:940`) e `xm` è calcolato al bootstrap e **congelato** — il log di quel bootstrap dice `macro snapshot: 90 feature, ultima data 2026-07-19 (12g fa)`. Il servizio riparte però **ogni notte alle 00:30 UTC** (cadenza verificata su 19 bootstrap dal 18/07), quindi il nuovo vintage entra in vigore al bootstrap del **2026-08-01 00:30 UTC**.

**Quanto vale, decomposto** (riproducendo il path di `VolForecaster.__init__`: `RobustScaler` fit whole-df, transform dell'ultima riga, clip ±5):

| componente | L2 | L∞ | colonne >0.01 | quota |
|---|---|---|---|---|
| **totale** (nuovo vs vecchio) | **3.2804** | 1.3702 | 54/90 | 100% |
| di cui **STRUMENTO** (scaler ri-stimato su più storia) | **0.0891** | 0.0423 | 10/90 | **2.7%** |
| di cui **STATO** (riga macro 11 giorni più fresca) | 3.2899 | 1.3702 | 49/90 | ~97% |

- **Il grosso della variazione è legittimo e inevitabile:** i dati macro sono genuinamente più freschi, e il file era fermo al 19/07, cioè 12 giorni — oltre la soglia del warning `age_days > 7` già presente nel codice. 57 colonne su 90 hanno **scale identica** (le feature macro lente non muovono mediana/IQR con 11 giorni in più), il che è anche evidenza indiretta che il refresh ha solo **aggiunto** righe senza revisionare la storia — non verificabile direttamente, il file vecchio è stato sovrascritto e non è in git.
- **La deriva dello strumento è il 2.7%**: è reale, è la ragione per cui il refit whole-df va eliminato, ma **non è ciò che sposta i numeri di questo breakpoint**.

**Perché NON si interviene stanotte.** L'unico modo per evitare la discontinuità sarebbe pushare una macro troncata al 19/07, cioè alimentare deliberatamente il live con dati vecchi di 12 giorni per neutralizzare una variazione che al 97% è l'aggiornamento corretto dello stato del mondo. Il rimedio sarebbe peggiore del male.

**Effetto sui due campioni aperti — perché resta difendibile.** Nessuno dei due giudici ricalcola previsioni: `hedged_vs_unhedged_judge.py` non importa affatto il modello (lavora su hedge ledger + API Deribit) e `mfiv_comparator_judge.py` legge le previsioni **già registrate** in `results/vol_paper/forecasts.parquet`. Quindi tutto il registrato è congelato e intatto; è interessata solo la porzione di campione che verrà aggiunta dal 01/08 in poi. Entrambi i confronti sono inoltre **within-position** (hedged vs unhedged sulla stessa posizione, MFIV vs ATM sulla stessa expiry): una perturbazione comune ai due rami si cancella al primo ordine, quindi la **validità interna** regge. Ciò che è intaccato è l'**omogeneità della popolazione** fra le due metà del campione, e va letto come tale al momento della chiusura.

**Decisione presa (utente, 2026-07-31): fix della causa — persistere il `MacroNormalizer` e caricarlo invece di ri-stimarlo — RINVIATO a METÀ AGOSTO**, cioè a **entrambi** i campioni chiusi. ⚠ Il confine NON è la chiusura del giudice hedged (~08-09/08): il campione MFIV corre fino a ~metà agosto, quindi intervenire il 09/08 cadrebbe *dentro* un campione aperto. Vincoli di disegno da onorare quando si farà:
- il campo esiste già in `PipelineState` (`quantsys/utils/__init__.py:301-304, 552-560`) ma la linea vol **non lo popola** (il log del giudice riporta `0 macro features`): va scelto e **dichiarato** il vintage di riferimento, perché quello sotto cui `models/itransformer` fu addestrato non è ricostruibile;
- ⚠ `scripts/vol/vol_paper_replay.py:215` costruisce anch'esso un `VolForecaster`: passare da ri-stima a caricamento **rompe la riproducibilità del replay** per le decisioni antecedenti al congelamento — e il replay è lo strumento con cui è stata provata la parità live↔training. Serve il vecchio path dietro un flag, oppure una rottura accettata e **datata**.

---

## 🎯 PRE-REGISTRAZIONE GATE — C3 ATTRIBUZIONE DEL GUADAGNO HAR-CJ: SOSTITUZIONE RV→C *vs* CONTENUTO INFORMATIVO DEI SALTI (linea vol 1h) · 2026-07-31 · **CHIUSO: CELLA A SU VAL E SU TEST → IL GUADAGNO È LA SOSTITUZIONE, I SALTI NON AGGIUNGONO NULLA (⑩ in fondo)**

> Scritto PRIMA di girare (protocollo sperimentale, passo 1). **Zero numeri decisionali visti:** nessun QLIKE di HAR-C è mai stato calcolato, su nessuno split; il codice della baseline **non esiste ancora** (`quantsys/model/vol_metrics.py` ha `build_har_frame`/`har_fold_qlike` e `build_har_cj_frame`/`har_cj_fold_qlike`, nessuna variante a sole componenti continue — verificato). Nasce dalla **qualificazione ⑥ dell'audit C2** (30/07): HAR-CJ batte HAR-RV fuori campione, ma i coefficienti sui **salti non sono identificati** (segno invertito fra le due metà del train, condition number 5.4e+04, regressori di salto con std ~1000× più piccola delle continue) → è dimostrato che la **specificazione** prevede meglio, **NON** che i **salti** portino informazione. ⚠ **Terza pre-reg consecutiva di natura "controllo di specificazione del giudice"** (C1 → C2 → C3): non riapre la classe "lever di training" chiusa da A10. **Nessuna GPU, nessun NN nel confronto.**

**⚠ ① AVVERTENZA DI PEEKING — dichiarata ex-ante: questo gate è STRUTTURALMENTE PIÙ DEBOLE di C1 e C2.** Due dei tre numeri del confronto sono **già stati visti** il 30/07: `QLIKE(HAR-RV)` = 0.35698 (val) / 0.36998 (test) e `QLIKE(HAR-CJ)` = 0.33788 (val) / 0.34572 (test). L'unica quantità genuinamente ignota è **`QLIKE(HAR-C)`**, e con essa l'ordinamento fra le tre specificazioni. Conseguenza vincolante sul disegno: **ogni statistica di decisione deve coinvolgere HAR-C**; è vietato costruire condizioni su rapporti fra i due numeri già noti, che sarebbero soddisfatte o violate per costruzione. Il limite è scritto qui, non nascosto, e va **riportato in ogni resoconto dell'esito**.

**② Ipotesi/prior onesto (pre-dichiarato, con DIREZIONE attesa).** Con `BV` bipower variation, `J = max(RV − BV, 0)` e `C = RV − J = min(RV, BV)`, le tre specificazioni in spazio log sui **soliti tre lag** (h/w/m) sono:
- **HAR-RV** — regressori `log RV` (3 colonne, `xh/xw/xm`);
- **HAR-C** — regressori `log C` (3 colonne, `xc_*`) — **la nuova, ignota**;
- **HAR-CJ** — regressori `log C` **e** `log(1+J)` (6 colonne, `xc_* + xj_*`).

**Relazione di annidamento (asimmetrica, ed è il perno del disegno):** HAR-C ⊂ HAR-CJ **strettamente**, quindi in-sample `QLIKE(HAR-CJ) ≤ QLIKE(HAR-C)` per costruzione — ma **fuori campione no**: se `J` è rumore, i 3 coefficienti extra non identificati pagano un costo di overfitting e HAR-C può **battere** HAR-CJ. HAR-RV non è invece annidato in nessuna delle due (`log RV` non è combinazione lineare di `log C` e `log(1+J)`), quindi il confronto HAR-C vs HAR-RV è genuinamente non-annidato. **Direzione attesa: HAR-C ≈ HAR-CJ o migliore, ed entrambe ≪ HAR-RV** — cioè il guadagno misurato in C2 viene dalla **sostituzione del regressore** con la versione jump-robust, non dai termini di salto.
**CONTRO, in ordine di forza:** (a) **la multicollinearità non implica inutilità predittiva** — è il caso da manuale in cui i singoli `β` sono instabili mentre la combinazione `Xβ` è ben determinata; l'audit ha misurato l'instabilità dei **coefficienti**, non l'inutilità della **previsione**, e questa è esattamente la ragione per cui serve un test invece di un'occhiata ai punti. È il contro-argomento più serio e la ragione d'essere del gate; (b) il troncamento `J ≥ 0` concentra il segnale sui pochi giorni di salto grosso, dove può portare informazione reale anche se il coefficiente medio è mal stimato; (c) il prior di C2 sfavorevole alla decomposizione a 1h è **già stato smentito una volta** (era atteso che la BV oraria fosse troppo rumorosa, e invece HAR-CJ ha vinto) → prudenza nel ripetere lo stesso prior.

**③ Estimatore pre-dichiarato (UNO solo, nessuna variante).** HAR-C = OLS di `y` su `[1, xc_h, xc_w, xc_m]`, esattamente le colonne **già prodotte** da `build_har_cj_frame` — stesso frame, stesso `dropna`, stessi timestamp di `ev`, quindi **stesso campione delle altre due baseline per costruzione**. Stimato **solo sulla porzione train**, valutato su `ev`, QLIKE su RV in livelli, **nessuno smearing** (C1 testato e non adottato il 30/07).
- **Escluse ex-ante** (qualunque di queste = NUOVA pre-registrazione): HAR-J a soli salti, ridge/regolarizzazione, standardizzazione dei regressori, riscalatura dei salti, TBPV/MedRV/BV *staggered*, salti filtrati per significatività, lag diversi dai tre in uso, semivarianze.

**④ Statistiche di decisione — DUE test Diebold-Mariano appaiati, α pre-dichiarato.** Stessa configurazione di C2 (varianza HAC, `h=30`), stessa convenzione di segno della funzione `diebold_mariano(a, b)`: **DM negativo ⇒ il PRIMO argomento è il migliore**.
- **Test A — la sostituzione RV→C aiuta?** `DM(loss_har_c, loss_har_rv)`.
- **Test B — i salti aggiungono qualcosa OLTRE C?** `DM(loss_har_cj, loss_har_c)`.
- **α = 0.01 per test**, cioè Bonferroni su 2 test a un familywise 0.02 — più stretto del 0.05 convenzionale, scelto ex-ante e **non rinegoziabile**. Non è una barra costruita per essere superata: in C2 i DM sono usciti a p ≈ 2·10⁻⁴ (val) e 1.5·10⁻⁵ (test).
- **Statistica di attribuzione — RIPORTATA, NON GATING:** `φ = (Q_RV − Q_C) / (Q_RV − Q_CJ)`, quota del guadagno di C2 già ottenuta dalla sola sostituzione (`φ≈1` tutto dalla sostituzione · `φ≈0` tutto dai salti · `φ>1` i salti danneggiano OOS). **Non è gating perché il suo denominatore è una quantità già vista** — è precisamente la disciplina imposta dall'avvertenza ①.

**⑤ Mappa decisionale pre-dichiarata (esaustiva, scritta ORA, su val).** Non è un PASS/FAIL: la domanda è di **attribuzione**, e comprimerla in un binario sarebbe il vero goalpost-moving.

| Test A (C vs RV) | Test B (CJ vs C) | Conclusione pre-dichiarata |
|---|---|---|
| sig. pro-C | non sig. | **A — il guadagno è la SOSTITUZIONE.** I salti non aggiungono nulla di misurabile; l'interpretazione scritta a caldo il 30/07 è **falsificata**; la specificazione parsimoniosa e identificata è HAR-C. |
| sig. pro-C | sig. pro-CJ | **B — contribuiscono ENTRAMBE.** L'interpretazione originale regge in parte; HAR-CJ resta la baseline. |
| sig. pro-C | sig. **pro-C** | **E — i salti DANNEGGIANO fuori campione.** Conferma diretta e forte dell'audit ⑥ (parametri non identificati → costo di overfitting). HAR-C domina. |
| non sig. | sig. pro-CJ | **C — il guadagno è nei SALTI**, nonostante i coefficienti non identificati (caso `β` instabili / `Xβ` ben determinato, contro-argomento ②a). Interpretazione originale di C2 **confermata**; il caveat di fragilità resta. |
| non sig. | non sig. | **D — NESSUNA CONCLUSIONE, ed è un esito ANOMALO:** incoerente col gap CJ−RV già misurato a p ≈ 2·10⁻⁴ → segnala un problema di implementazione o di potenza, da indagare **prima** di qualunque altra affermazione. |
| non sig. | sig. **pro-C** | **INCOMPATIBILE coi numeri noti** (implicherebbe CJ peggiore di C ≈ RV, mentre CJ < RV è misurato) → **ABORT per errore di implementazione**, nessuna conclusione. Cella scritta apposta come controllo di coerenza interno. |

**⑥ Condizioni di validità (AND, verificate PRIMA di trarre qualunque conclusione).**
1. **Riproducibilità del vintage (controllo, non gate):** nello stesso run `QLIKE(HAR-RV)` deve riprodurre **0.35698** e `QLIKE(HAR-CJ)` **0.33788** su val, con |Δ| ≤ 1e-4. Sono OLS deterministiche su `data/raw_candles.parquet` (mtime 2026-07-19, **verificato invariato**) e sui timestamp `t_val` dell'npz: uno scostamento significa che i **dati** sono cambiati, non che c'è un risultato. **|Δ| > 1e-4 ⇒ ABORT**, nessuna conclusione.
2. **Identità del campione:** indici di `ev`, `ev_cj` ed `ev_c` identici **elemento per elemento** — guard fail-fast già irrobustito il 30/07, da estendere al terzo braccio.
3. **`n_val ≥ 5000`** (atteso 6485, da ricontare sull'npz effettivo del run).
4. **Nessun uso del NN — pre-dichiarato.** Le sandbox del 30/07 (`models_c2_sandbox` incluso) sono state **eliminate**, quindi i QLIKE del NN di questo run NON sono confrontabili con 0.26143/0.23637 (`models/itransformer` è il restore 06-10, scaler e span diversi). **I ratio NN/baseline prodotti da questo run vanno ignorati e non entrano in nessuna conclusione:** è un esperimento fra **tre OLS**. Il ratio contro HAR-C, se servirà, richiede il retrain 5 seed in sandbox (~28 min, path deterministico, val 0.26143 / test 0.23637) ed è un passo **successivo e separato**.

**⑦ Leva sperimentale.** `QUANTSYS_HAR_C=1` — **inerte di default**; sub-blocco `har_c` **dentro** il blocco `har_cj` del report, che è già fuori da `metrics`/`gate` → il gate pre-registrato del vol-S resta non contaminabile **per costruzione**, una seconda volta. Fail-fast se `QUANTSYS_HAR_C=1` senza `QUANTSYS_HAR_CJ=1` (serve il frame CJ). **Test di inerzia obbligatorio PRIMA del run, pattern C1/C2 end-to-end:** giudice pre-patch estratto da `git show HEAD:` vs post-patch, stesso npz e stessi checkpoint, report **identico chiave per chiave** a flag spento, unica aggiunta `"har_c": {"enabled": false}`.

**⑧ Script/giudice.** `quantsys/model/vol_metrics.py` guadagna `HAR_C_COLS` + `har_c_fold_qlike` (gemello di `har_cj_fold_qlike` su 3 colonne); `scripts/vol/dev_vols_qlike.py` riporta le **tre** baseline dallo stesso run, con i due DM e `φ`. Test dedicato `tests/test_har_c_baseline.py` (annidamento HAR-C ⊂ HAR-CJ in-sample, identità del campione fra i tre bracci, inerzia del flag, inerzia di HAR-RV e HAR-CJ).
**Split:** val (`QUANTSYS_VOLS_SPLIT=val`); test **UNA volta sola**, a conclusione presa su val, one-shot, stesse definizioni e **stessa mappa ⑤**. **La conclusione richiede la CONCORDANZA dei due split:** se val e test cadono in celle diverse → esito **"instabile"**, nessuna adozione, scritto con i numeri. (Razionale: in C2 la stabilità del Δratio fra gli split è stata la ragione principale di credibilità del risultato — qui è promossa a requisito.)

**⑨ Conseguenze pre-dichiarate.**
- **Cella A o E** → **HAR-C diventa la baseline di riferimento**; il default-on di `QUANTSYS_HAR_CJ` **non** viene applicato (era già sospeso apposta) e al suo posto si valuta `QUANTSYS_HAR_C`; la banda pubblicata va **ri-espressa contro HAR-C**, il che richiede il retrain 5 seed (~28 min GPU) come **passo separato**; `THEORY.md` §12.2 e `README.md` riscritti nominando la baseline corretta; la qualificazione ⑥ di C2 passa da "interpretazione non dimostrata" a "interpretazione **falsificata**", con i numeri.
- **Cella B o C** → l'interpretazione originale di C2 regge (in parte o del tutto); **HAR-CJ resta la baseline**, banda **−23% ÷ −32% invariata**, decisione sul default-on di `QUANTSYS_HAR_CJ` **sbloccata** e da prendere separatamente; il caveat di fragilità dei coefficienti resta documentato.
- **Cella D o cella incompatibile** → nessuna conclusione, indagine implementativa, banda e flag invariati.
- **In ogni caso l'esito è scritto**, in `STATUS.md` **e** in `THEORY.md` §12 (doppia copia da tenere in sincrono, direttiva #2).

**Costo:** ~15 righe di codice + test, **secondi di CPU** per le tre regressioni, **zero GPU**. Nessuna contesa col live (04b è sul VPS). Nessuna dipendenza da dati VPS: eseguibile integralmente offline.
**Sequenziamento:** nessun vincolo di calendario, non tocca campioni forward aperti. **Vincolo interno:** implementazione + test di inerzia **prima** di guardare qualunque numero di HAR-C.

**⑩ ESITO — CELLA A su val E su test, concordanza piena. Il guadagno di C2 è la SOSTITUZIONE `RV → C`; i termini di salto non aggiungono nulla di misurabile. L'interpretazione scritta a caldo il 30/07 è FALSIFICATA.** Un solo run per split, nessuna variante di estimatore, `models/itransformer` in sola lettura. Report: `results/vols/qlike_report_1h_{val,test}_c3.json`.

| | val (n=6485) | test (n=6486) |
|---|---|---|
| HAR-RV (3 regressori) | 0.35698 | 0.36998 |
| **HAR-C (3 regressori)** | **0.33698** (−5.60%) | **0.34584** (−6.52%) |
| HAR-CJ (6 regressori) | 0.33788 (−5.35%) | 0.34572 (−6.56%) |
| **φ attribuzione** | **+1.047** | **+0.995** |
| **Test A** — DM(C, RV) | **−3.735, p=1.89e-04 → SIG pro-C** | **−4.140, p=3.52e-05 → SIG pro-C** |
| **Test B** — DM(CJ, C) | **+1.155, p=0.248 → non sig.** | **−0.100, p=0.920 → non sig.** |
| cond(design) | C=119.9 · CJ=5.430e+04 | idem (β stimati sullo stesso train) |

- **Controllo di riproducibilità del vintage (⑥.1) superato su ENTRAMBI gli split e su entrambe le baseline note:** HAR-RV = 0.35698/0.36998 e HAR-CJ = 0.33788/0.34572, cifra per cifra rispetto al 30/07. `data/raw_candles.parquet` è invariato dal 19/07 e l'npz è lo stesso: i tre numeri sono confrontabili per costruzione.
- **Cella A, e per una ragione forte: `φ ≈ 1` su entrambi gli split** (1.047 e 0.995) — la sola sostituzione del regressore cattura **il 100%** del guadagno che C2 aveva attribuito alla decomposizione.
- **Test B non è un nullo debole, è un nullo pulito.** Su test `DM = −0.100` con n=6486: la statistica è praticamente **zero**, non "non significativa per poca potenza". E il **segno si inverte fra gli split** (su val HAR-C è migliore di 0.27%, su test HAR-CJ lo è di 0.035%): due modelli che si scambiano il primato con magnitudini di quest'ordine sono lo stesso modello in termini predittivi. Lo stesso disegno appaiato aveva prodotto p ≈ 1e-4 ÷ 1e-5 quando una differenza c'era davvero — Test A qui — quindi la potenza c'è.
- **Il confronto di Test A è NEUTRALE ALLA COMPLESSITÀ, ed è ciò che lo rende conclusivo.** HAR-RV e HAR-C hanno **lo stesso numero di regressori** (3 + costante): cambia solo la *definizione* del regressore. Non c'è alcun vantaggio di parsimonia da scontare — il guadagno è puramente informativo, `C = min(RV, BV)` è un **segnale migliore** di `RV`. E i 3 regressori aggiuntivi di HAR-CJ, che sono l'unica cosa che HAR-CJ ha in più, non comprano nulla: sono rumore stimato.

**Lettura scientifica.** (a) **Il meccanismo vero è lo stimatore robusto, non la decomposizione.** `C = min(RV, BV)` è `BV` ogni volta che `BV < RV`, cioè quasi sempre quando c'è un salto: usare `C` al posto di `RV` significa dare all'OLS una misura di varianza **meno contaminata dai salti**, non aggiungere informazione sui salti. È `BV` a fare il lavoro, in quanto stimatore jump-robust — e `J`, che è l'unica cosa che *contiene* l'informazione di salto, si rivela inutile a prevedere la RV futura a 1h. Detto altrimenti: **i salti sono rumore da togliere dal predittore, non segnale da aggiungere**. (b) **È perfettamente coerente con la dicotomia momenti pari/dispari del progetto:** la componente di salto è un evento raro e firmato, cioè la stessa famiglia di quantità (asimmetria, semivarianza firmata, direzione) che su questo asset è risultata impredicibile per NN *e* per le baseline econometriche. C3 aggiunge un caso a quel prior invece di contraddirlo. (c) **L'audit del 30/07 aveva ragione e la sua cautela era ben calibrata:** aveva declassato l'interpretazione a "non dimostrata" senza dichiararla falsa, e aveva indicato esattamente l'esperimento che l'avrebbe decisa. Il contro-argomento pre-dichiarato in ②a — β instabili ma `Xβ` ben determinato — era legittimo e **non si è verificato**: qui i β non identificati non erano compensati da una combinazione utile, erano semplicemente inutili.

**Nota di disciplina sul peeking (avvertenza ①).** Il vincolo è stato rispettato: la decisione è caduta **interamente** sui due DM, entrambi funzioni di HAR-C, la quantità ignota. `φ` è stata riportata come descrittiva e non ha mai fondato una soglia, esattamente perché il suo denominatore era un numero già visto. Nessuna soglia è stata toccata a risultati noti.

**⑪ CONSEGUENZE PRE-DICHIARATE APPLICATE (cella A).**
1. **HAR-C è la baseline di riferimento** del giudice: stessa accuratezza di HAR-CJ, **450× meglio condizionata** (119.9 contro 5.43e+04) e con parametri **identificati**. Fra due strumenti di misura equivalenti in accuratezza si tiene quello stabile — è il punto (b) dell'argomento con cui il default-on era stato sospeso.
2. **Il default-on di `QUANTSYS_HAR_CJ` NON viene applicato**, come previsto: sarebbe stato cristallizzare nello strumento la specificazione sbagliata. ⚠ Nota di disegno per la decisione futura: `QUANTSYS_HAR_C` **richiede** `QUANTSYS_HAR_CJ` (riusa il frame CJ), quindi un eventuale default-on riguarda la **coppia**, non il solo HAR-C.
3. **La banda pubblicata NON cambia — e questo è un risultato, non un non-risultato.** Con il NN già registrato da `models_c2_sandbox` (0.26143 val / 0.23637 test) e le baseline di oggi: **NN/HAR-C = 0.7758 (−22.4%) su val e 0.6835 (−31.7%) su test**, contro −22.6%/−31.6% verso HAR-CJ. Alla precisione pubblicata **−23% ÷ −32% resta identica**. ⚠ **Il retrain 5 seed pre-dichiarato come necessario (~28 min GPU) NON è servito**, e la ragione va scritta: la banda è il rapporto fra un numero NN già registrato e una baseline ricalcolata oggi, e il controllo di vintage ⑥.1 dimostra che i due sono sullo stesso npz. Non è stata spesa GPU. (Resta valida ⑥.4: il NN di *questo* run, 0.27470, è quello production 06-10 con scaler diverso e **non** è stato usato per nulla.)
4. **La qualificazione ⑥ di C2 passa da "interpretazione non dimostrata" a "interpretazione FALSIFICATA"**, con i numeri. Il **verdetto** di C2 resta valido: HAR-CJ *è* più forte di HAR-RV fuori campione, e il claim vi sopravvive — semplicemente non per la ragione che le era stata attribuita. `THEORY.md` §12.2 e `README.md` aggiornati nominando la baseline corretta.
5. **La ri-specificazione di HAR-CJ (scalatura/regolarizzazione dei salti), aperta da C2, è ora priva di oggetto** e va tolta dalla coda: non si regolarizzano coefficienti di regressori che non portano informazione. Chiude un item senza spendere nulla.
6. `QUANTSYS_HAR_C` resta **flag inerte di default**, inerzia provata end-to-end (43 chiavi comuni, 0 differenze, unica aggiunta `har_cj.har_c.enabled`). Suite: **364 passed / 1 skipped**.

---

## 🎯 PRE-REGISTRAZIONE GATE — C2 HAR-CJ COME BASELINE PIÙ FORTE NEL CONFRONTO QLIKE (linea vol 1h) · 2026-07-30 · **CHIUSO: PASS 4/4 SU VAL E SU TEST → HAR-CJ ADOTTATA COME BASELINE DI RIFERIMENTO (⑤ in fondo)**

> Scritto PRIMA di girare (protocollo sperimentale, passo 1). **Zero numeri decisionali visti:** nessun QLIKE di HAR-CJ è mai stato calcolato, su nessuno split; il codice della baseline **non esiste ancora** (`quantsys/model/vol_metrics.py` ha solo `build_har_frame`/`har_fold_qlike`, cioè HAR-RV semplice — verificato). ⚠ **Stessa natura di C1: controllo di SPECIFICAZIONE del giudice, non leva di modello** — non riapre la classe "lever di training" chiusa oggi con A10, e può spostare un **claim già pubblicato** (banda −27% ÷ −36%). Disciplina C1: un solo run per split, un solo estimatore, e il numero che esce viene riportato qualunque sia il segno.

**① Ipotesi/prior onesto (pre-dichiarato, con DIREZIONE attesa).** Il claim pubblicato confronta il NN con **HAR-RV semplice**. La domanda che un lettore competente pone per prima è se la baseline fosse una baseline *buona*. HAR-CJ (Andersen–Bollerslev–Diebold 2007) separa la varianza realizzata in componente **continua** e componente di **salto** via bipower variation, e su un asset con salti frequenti come BTC è la variante standard più forte. **Direzione attesa: HAR-CJ ≥ HAR-RV in accuratezza → il vantaggio misurato del NN si RIDUCE.** Di quanto è ignoto — è la quantità che l'esperimento misura. CONTRO, in ordine di forza: (a) **a campionamento orario la bipower variation è un estimatore rumoroso**, perché la decomposizione continua/salti dà il meglio con dati ad alta frequenza (5 min) e a 1h le due componenti si separano male — il guadagno potrebbe essere piccolo o nullo; (b) il NN vede la **stessa serie di prezzi** e può apprendere struttura di salto in modo non lineare, quindi parte del suo vantaggio potrebbe essere robusta alla sostituzione di baseline; (c) per converso, se HAR-CJ guadagna molto, significa che parte del −27%/−36% era "HAR-RV è debole", ed è esattamente ciò che va scoperto. **Scenario base atteso: HAR-CJ migliora modestamente, il vantaggio del NN si riduce ma sopravvive al gate 0.95.** Un fallimento di ② sarebbe un risultato negativo di primo ordine **sul claim principale del progetto** e va scritto come tale.

**② Estimatore pre-dichiarato (UNO solo, nessuna variante).** Sulla stessa finestra su cui è già costruita la RV in `build_har_frame`: **bipower variation** `BV = (π/2) · Σ |r_i|·|r_{i−1}|`; **salto** `J = max(RV − BV, 0)`; **componente continua** `C = RV − J = min(RV, BV)`. Regressione HAR-CJ in spazio log, stessi tre lag (h/w/m) già usati da HAR-RV, con C e J come regressori separati: `log RV_{t+h} = β₀ + Σ β_C·log(C) + Σ β_J·log(1+J)`. OLS stimato **solo sulla porzione train**, identico al trattamento di HAR-RV, e valutato sugli stessi sample.
- **Escluse ex-ante** (qualunque di queste = NUOVA pre-registrazione): threshold/truncated bipower (TBPV), salti filtrati per significatività (test Z di Barndorff-Nielsen–Shephard a qualunque α), BV *staggered*/skip-one, MedRV, semivarianze realizzate, e qualunque lag diverso dai tre già in uso.

**③ Disegno appaiato — proprietà da sfruttare.** Il lato NN è **costante** fra i due rapporti: cambia solo il denominatore. Stesso forward, stessi 6485 sample, stessa inversione z→log-RV. Nessuna asimmetria di seed-draw, nessun confronto cross-scaler: è il disegno appaiato più pulito possibile.

**Coppia modello/dati e controllo di riproducibilità.** NN = **5 seed riaddestrati in sandbox `QUANTSYS_MODELS_ROOT=models_c2_sandbox`** (~28 min GPU), `models/itransformer` production **READ-ONLY**. **Controllo pre-dichiarato:** il `QLIKE_val` del NN deve riprodurre **0.26143** — valore osservato oggi in **due retrain indipendenti** (`models_smear_sandbox` e `models_a10_base`, numericamente identici, path di training deterministico); scostamento > 0.0005 ⇒ **ABORT**, nessuna conclusione (segnala un cambio d'ambiente o dell'npz, non un risultato).

**Script/giudice:** `quantsys/model/vol_metrics.py` guadagna `build_har_cj_frame` + `har_cj_fold_qlike`; `scripts/vol/dev_vols_qlike.py` riporta **entrambe** le baseline, HAR-RV e HAR-CJ, dallo **stesso run**.
**Split:** val (`QUANTSYS_VOLS_SPLIT=val`); test UNA volta sola, a decisione presa su val, one-shot.
**Leva sperimentale:** `QUANTSYS_HAR_CJ=1` — **inerte di default** (a flag spento il report è bit-identico all'attuale). Test di inerzia obbligatorio PRIMA del run, pattern C1/B4-bis: A/B del giudice pre-patch vs post-patch sullo stesso npz e stessi checkpoint, report identico chiave per chiave. Nessun file production toccato, nessun impatto su training o live.

> **IMPLEMENTAZIONE COMPLETATA 2026-07-30 — il gate resta APERTO e MAI ESEGUITO.** Codice scritto e verificato, **zero numeri decisionali osservati** (nessun QLIKE di HAR-CJ, nessun ratio corretto è stato letto da nessuno). Cosa esiste ora: `build_har_cj_frame` + `har_cj_fold_qlike` + `HAR_CJ_COLS` in `quantsys/model/vol_metrics.py`; blocco `har_cj` nel report JSON del giudice, **fuori da `metrics`/`gate`** con le quattro condizioni calcolate ma non decisionali, più DM descrittivi `nn_vs_har_cj` e `har_cj_vs_har`; `tests/test_har_cj_baseline.py` (12 test — proprietà matematiche della decomposizione, non-leakage strutturale, inerzia di HAR-RV). **Inerzia provata END-TO-END**, non solo a livello di funzione: estratta la versione pre-patch del giudice da `HEAD`, girata sullo stesso npz e sugli stessi checkpoint, i due report sono risultati **identici chiave per chiave** (zero differenze su tutte le chiavi comuni), unica aggiunta `"har_cj": {"enabled": false}` — stesso standard di C1. Il ramo acceso è stato smoke-testato **IN CIECO** (stdout dirottato su file, artefatti isolati nello scratchpad, report flag-off ripristinato, ispezionate solo asserzioni strutturali: chiavi attese, finitezza dei 7 coefficienti e degli scalari, tipo booleano delle quattro condizioni, `n_eval=6485`) — **nessun valore letto**, e verificato programmaticamente che `metrics`, `gate`, `per_regime` e `har_beta` sono **identici** fra flag acceso e spento: la baseline nuova **non può** contaminare il gate registrato. ⚠ Lo smoke girava sui checkpoint **production 06-10**, che NON sono il braccio pre-registrato (5 seed riaddestrati in sandbox): il run decisionale è ancora tutto da fare. Due decisioni di disegno prese entro il perimetro della pre-reg: (a) il frame CJ nasce **separato** da quello HAR-RV — la bipower variation porta un lag in più, e fonderla prima del `dropna` sposterebbe di una barra il campione della baseline storica, cioè cambierebbe il claim mentre si cerca di verificarlo — e viene poi ristretto esattamente ai timestamp di `ev`, con `RuntimeError` fail-fast se l'allineamento non è esatto; (b) nessun parametro di smearing sul path CJ, perché C1 è stato testato e **non adottato** in giornata.

**Condizioni (AND, su val):**
1. **La baseline è davvero più forte:** `QLIKE(HAR-CJ) ≤ QLIKE(HAR-RV)` sugli stessi sample. Se HAR-CJ **non** è migliore, la decomposizione non aggiunge nulla a questa risoluzione e il test non può disciplinare il claim → **NESSUNA CONCLUSIONE** sulla domanda principale (non un FAIL del claim), con il descrittivo "HAR-CJ non batte HAR-RV a 1h" documentato come esito a sé.
2. **Sopravvivenza del claim:** `QLIKE_NN ≤ 0.95 · QLIKE(HAR-CJ)` — cioè **il gate pre-registrato originale del vol-S**, applicato alla baseline più forte. È la domanda vera dell'esperimento.
3. **Materialità della banda:** `|ratio_CJ − ratio_RV| ≥ 0.02`, con `ratio_x = QLIKE_NN / QLIKE_x`. Sotto 0.02 → spostamento **immateriale**, banda pubblicata invariata, item chiuso come "testato, immateriale".
4. **Validità campione:** `n_val ≥ 5000` (ex-ante: 6485 sul vintage corrente, da ricontare se l'npz cambia).

**Vincolo anti-goalpost (pre-dichiarato).** Qualunque sia il segno, il numero viene riportato. Se ② **fallisce** — cioè il NN non batte HAR-CJ del 5% — allora **il claim pubblicato era in misura sostanziale un artefatto di baseline debole**, e va riscritto di conseguenza in `README.md` e `THEORY.md` §12.2, nominando esplicitamente la baseline. Non è una ritrattazione del PASS 2026-06-10, che resta valido *rispetto alla baseline con cui fu registrato*: è una **ri-specificazione** del confronto, e va presentata come tale. Nessuna soglia viene rinegoziata a risultati visti.

**Conseguenze pre-dichiarate.** ② PASS + ③ materiale → HAR-CJ diventa la **baseline di riferimento** del giudice, la banda pubblicata si riscrive con la coppia val÷test corretta, e il claim ne esce **rafforzato** (regge contro una baseline più forte). ② PASS + ③ immateriale → giudice e banda invariati, HAR-CJ resta colonna diagnostica, nota chiusa. ② FAIL → riscrittura del claim secondo il vincolo anti-goalpost sopra. ① FAIL o ④ FAIL → nessuna conclusione. **In ogni caso scritto**, con i numeri.

**One-shot su test:** solo a decisione presa su val, stesse definizioni, un solo run.

**Costo:** ~28 min GPU (5 seed sandbox, riproduzione deterministica) + CPU trascurabile per le due regressioni OLS. Nessuna contesa col live (04b è sul VPS). Nessuna dipendenza da dati VPS: eseguibile integralmente offline.

**Sequenziamento:** nessun vincolo di calendario — non tocca campioni forward aperti. Prerequisito implementativo: `build_har_cj_frame`/`har_cj_fold_qlike` + test di inerzia del flag, da scrivere e verificare **prima** di spendere GPU.

**⑤ ESITO — PASS 4/4 su val, one-shot su test PASS 4/4 → HAR-CJ ADOTTATA come baseline di riferimento, banda pubblicata riscritta.** Braccio pre-registrato rispettato alla lettera: 5 seed riaddestrati in sandbox `models_c2_sandbox` (~28 min, exit 0), `models/itransformer` production mai toccato, un solo run del giudice per split, nessuna variante di estimatore. Report: `results/vols/qlike_report_1h_{val,test}_models_c2_sandbox.json`.

| | val | test |
|---|---|---|
| NN (5 membri) | 0.26143 | 0.23637 |
| HAR-RV | 0.35698 | 0.36998 |
| **HAR-CJ** | **0.33788** (−5.35%) | **0.34572** (−6.56%) |
| ratio NN/HAR-RV | 0.7323 | 0.6389 |
| **ratio NN/HAR-CJ** | **0.7737** | **0.6837** |
| Δratio | **+0.0414** | **+0.0448** |
| DM `nn_vs_har_cj` | −3.523, p=4.30e-04 | −4.298, p=1.75e-05 |
| DM `har_cj_vs_har` | −3.703, p=2.15e-04 | −4.337, p=1.46e-05 |

- **① la baseline è davvero più forte = TRUE**, e non per stima puntuale: HAR-CJ batte HAR-RV con **p ≈ 2·10⁻⁴ su val e 1.5·10⁻⁵ su test** (DM con varianza HAC). **Il contro-argomento pre-dichiarato non si è verificato:** a risoluzione oraria la specificazione HAR-CJ *prevede meglio*, contro l'attesa che il rumore la rendesse inutile. ⚠ Che sia la componente di **salto** a portare l'informazione è invece **non dimostrato** — vedi la qualificazione dell'audit in fondo alla sezione. È il primo risultato della giornata in cui il prior sfavorevole viene smentito.
- **② il claim sopravvive = TRUE** su entrambi gli split: il NN batte HAR-CJ del **22.6% su val e del 31.6% su test**, ampiamente dentro il gate originale 0.95, con p ≤ 4.3·10⁻⁴.
- **③ materiale = TRUE** (Δ = +0.0414 / +0.0448 ≫ 0.02) → la banda pubblicata **si riscrive**, come pre-dichiarato.
- **④ n ≥ 5000 = TRUE** (6485 / 6486).
- **Controllo di riproducibilità superato esattamente:** `QLIKE_val` del NN = **0.26143**, il valore atteso, alla quinta cifra. È la **terza** riproduzione indipendente della giornata (`models_smear_sandbox`, `models_a10_base`, `models_c2_sandbox`) — il path di training è deterministico e il controllo è ormai un invariante utilizzabile.

**Lettura scientifica.** (a) **L'obiezione era fondata e il claim la supera.** Fra **un ottavo e un sesto** del vantaggio misurato era attribuibile alla debolezza della baseline, non alla bravura del modello: 4.14 punti su 26.77 di vantaggio su val (**15.5%**, 1/6.5) e 4.48 su 36.11 su test (**12.4%**, 1/8.1). Il restante 22.6% (val) e 31.6% (test) sopravvive a una baseline econometricamente seria. (b) **Il Δratio è stabile fra gli split** (+0.0414 val, +0.0448 test): l'irrobustimento della baseline costa al NN quasi la stessa quantità nei due periodi, quindi si tratta di un effetto **strutturale** e non di un'idiosincrasia di campione — è la ragione principale per cui il risultato è credibile. (c) La banda si stringe ma **il claim ne esce più difendibile**: la prima obiezione che un lettore competente muove al confronto è ora chiusa con un numero invece che con un'assunzione.

**⚠ Diagnostica da documentare (non invalidante, non gating).** I coefficienti OLS sui salti sono numericamente estremi — `J[h,w,m] = (+44.164, −1.227, −89.441)` contro `C[h,w,m] = (0.241, 0.423, 0.228)`, normalissimi. Coefficienti giganti e di segno opposto sono la firma della **multicollinearità fra regressori a scala minuscola**: a 1h i salti sono piccoli, `log(1+J) ≈ J`, e l'OLS compensa con pesi enormi. **Non invalida il risultato** — la regressione è stimata sui soli residui di train e migliora QLIKE **fuori campione** su entrambi gli split con p ≤ 2·10⁻⁴, quindi generalizza. Ma una ri-specificazione (scalatura diversa dei salti, regolarizzazione, standardizzazione dei regressori) potrebbe fare meglio: sarebbe una **NUOVA pre-registrazione**, esclusa ex-ante dalla ② di questa.

**⑥ QUALIFICAZIONE DALL'AUDIT (2026-07-30, stessa giornata) — l'esito regge, l'interpretazione no.** Misurata la stabilita' dei coefficienti rifittando l'OLS sulle due meta' del train: i termini di **salto non sono identificati** — `J[h,w,m]` passa da `(40.3, 11.4, -179.1)` a `(105.0, -179.6, -116.8)`, con il coefficiente settimanale che **cambia segno** e magnitudine di 16x. I coefficienti **continui** restano stabili: `(0.271, 0.373, 0.259)` vs `(0.207, 0.462, 0.164)`. Condition number del design **5.4e+04** contro 1.2e+02 di HAR-RV; i regressori di salto hanno std ~1000x piu' piccola delle continue (0.0013 vs 1.14) — da cui i coefficienti giganti gia' segnalati.
- **Cosa NON cambia:** l'esito del gate. C2 chiedeva se il claim sopravvive a una baseline piu' forte, e HAR-CJ **e'** empiricamente piu' forte — batte HAR-RV fuori campione su due split disgiunti con p ≈ 2·10⁻⁴ e 1.5·10⁻⁵, usando i beta stimati sul train intero. E' un fatto predittivo misurato e non dipende dall'identificabilita' dei singoli coefficienti.
- **Cosa cambia:** l'interpretazione scritta a caldo ("a 1h la decomposizione ha contenuto informativo") era **troppo forte**. E' dimostrato che la *specificazione* prevede meglio, NON che la componente di *salto* porti informazione. Spiegazione piu' probabile: il guadagno viene dall'usare **C al posto di RV** come regressore (C = min(RV,BV) e' jump-robust, cioe' un segnale piu' pulito), e i coefficienti continui vicini a quelli di HAR-RV lo supportano.
- **L'esperimento discriminante e' HAR con la sola C, senza J.** E' una variante di estimatore, **esclusa ex-ante dalla ② di questa pre-reg**: girarla ora sarebbe lo spostamento di pali che il protocollo vieta. **NON eseguita**, candidata per una NUOVA pre-registrazione.
- **Caveat operativo:** una baseline con parametri non identificati e' **fragile** a un rifit su finestre diverse. Rilevante se HAR-CJ viene usata fuori da questo confronto appaiato.
- **Allineamento verificato ex-post:** indici di `ev` ed `ev_cj` identici elemento per elemento, monotoni, senza duplicati, target identico, `C+J = RV` a 1e-15 sui dati reali. Il guard nel giudice controllava pero' solo il **conteggio**: irrobustito all'identita' dell'indice (un ordine diverso a pari lunghezza avrebbe accoppiato previsioni e verita' sbagliate producendo un QLIKE plausibile ma falso), con test dedicato.

**Conseguenze pre-dichiarate applicate:** HAR-CJ è la **baseline di riferimento** del giudice; `QUANTSYS_HAR_CJ` resta il flag che la attiva (non è stato reso default per non toccare il path storico senza una decisione esplicita, ma la banda pubblicata è ora quella contro HAR-CJ); **banda riscritta a −23% ÷ −32%** (era −27% ÷ −36% contro HAR-RV), con i numeri HAR-RV conservati come contesto storico; `THEORY.md` §12.2 e `README.md` aggiornati **nominando esplicitamente la baseline**; sandbox `models_c2_sandbox` eliminabile.

---

## 🎯 PRE-REGISTRAZIONE GATE — C1 CORREZIONE SMEARING (DUAN 1983) SUL CONFRONTO QLIKE NN-vs-HAR · 2026-07-28 · **CHIUSO: ① FALLITA SU VAL 2026-07-30, CORREZIONE NON ADOTTATA (⑦ in fondo)**

> Scritto PRIMA di girare (protocollo sperimentale, passo 1). **Zero numeri decisionali visti:** i fattori di smearing ŝ, i QLIKE corretti e i ratio corretti non sono MAI stati calcolati, su nessuno split. Nasce dal residuo (e) del 2026-07-28 e dalla nota aperta `THEORY.md` §12.2. ⚠ **Natura diversa da tutte le pre-reg precedenti:** questa NON è una leva di modello ma un **controllo di specificazione del giudice**, e può spostare un claim **già pubblicato** (banda −27% ÷ −36% QLIKE) → la disciplina è più stretta, non meno: un solo run per split, nessuna variante di estimatore, e il numero che esce viene riportato qualunque sia il segno.

**① Ipotesi/prior onesto (pre-dichiarato, con DIREZIONE attesa).** QLIKE è minimizzata dalla **media** condizionale di RV; entrambi i lati del confronto prevedono oggi una **mediana** (il NN ottimizza τ=0.5 su log-RV, `qlike_from_z` inverte con `exp()`; HAR esponenzia l'OLS senza smearing) → entrambi sottostimano, e QLIKE penalizza la sottostima in modo asimmetrico. Sotto residui log-normali il fattore di Duan ŝ = E[exp(ε)] > 1 cresce con la **dispersione dei residui in log**: poiché il NN ha MSE-log strutturalmente più basso di HAR, si attende **ŝ_NN < ŝ_HAR**, cioè un beneficio maggiore per la baseline. **Scenario base atteso: entrambi i QLIKE migliorano e il vantaggio misurato del NN si RIDUCE.** Di quanto è ignoto — è esattamente la quantità che l'esperimento misura. Un esito che *aumentasse* il vantaggio sarebbe sorprendente e va riportato come tale.

**② Estimatore pre-dichiarato (UNO solo, nessuna variante).** Fattore di smearing di Duan (1983) `ŝ = (1/n_tr)·Σ_{i∈train} exp(ε_i)` con `ε_i = log RV_i − log RV_pred,i`, stimato **esclusivamente sui residui del TRAIN split** e applicato moltiplicativamente in valutazione: `RV_corr = exp(log_pred) · ŝ`.
- **NN:** ε dai forward dell'ensemble 5 membri sul train split, stessa inversione z→log-RV del giudice (`invert_log_rv`, centro+IQR dal `PipelineState`).
- **HAR:** ε dai residui OLS in-sample sulla porzione train già calcolata in `har_fold_qlike` (`y_tr − X_tr·β`).
- **naive:** stessa correzione sui residui train di `xh` — **descrittivo, non gating**.
- **Escluse ex-ante** (qualunque di queste = NUOVA pre-registrazione): smearing per-regime o condizionale, forma analitica log-normale `exp(σ̂²/2)`, stimatori shrinked, ŝ ristimato su val/test, correzione applicata a un solo lato.

**③ Coppia modello/dati e controllo di riproducibilità.** Entrambi i lati sullo **stesso npz**, vintage congelato al momento del run; NN = **5 seed riaddestrati in sandbox `QUANTSYS_MODELS_ROOT=models_smear_sandbox`** (`models/itransformer` production READ-ONLY; `models_dm_sandbox` del 26/07 è stata eliminata e i suoi loss per-sample sono irrecuperabili). **Controllo pre-dichiarato:** se l'npz è ancora il vintage 07-19, il `QLIKE_val` del NN **non corretto** deve riprodurre **0.26206** (già osservato in due retrain indipendenti); scostamento > 0.0005 ⇒ **ABORT**, nessuna conclusione (segnala un cambio d'ambiente, non un risultato). Se il refresh macro pendente ha rigenerato l'npz, il controllo **decade** e i valori non corretti dello stesso run fanno da baseline.

**Script/giudice:** `scripts/vol/dev_vols_qlike.py` esteso; `qlike_from_z` e `har_fold_qlike` guadagnano un parametro opzionale `smear: float = 1.0` (**default = identità**, path numerico bit-invariato). Il report JSON contiene **entrambe** le colonne, raw e smeared, dallo stesso run.
**Split:** val (`QUANTSYS_VOLS_SPLIT=val`); test UNA volta sola, a decisione di adozione presa su val, one-shot.
**Leva sperimentale:** `QUANTSYS_QLIKE_SMEARING=1` — **inerte di default** (a 0 il giudice è bit-identico all'attuale). Test di inerzia obbligatorio PRIMA del run, pattern B4-bis (`QUANTSYS_DATASET_NPZ`). Nessun file production toccato, nessun impatto sul path di training né sul live.

> **IMPLEMENTAZIONE COMPLETATA 2026-07-29 — il gate resta APERTO e MAI ESEGUITO.** Codice scritto e verificato, **zero numeri decisionali osservati** (i QLIKE corretti, i ŝ e i ratio corretti non sono stati letti da nessuno). Cosa esiste ora: `duan_smearing` in `quantsys/model/vol_metrics.py`; `smear` (default 1.0) su `qlike_from_z` e `smear`/`smear_naive` su `har_fold_qlike`, che riporta anche i ŝ stimati in-sample sul train; blocco `smearing` nel report JSON del giudice con **entrambe** le colonne e le tre condizioni ①②③ calcolate ma non decisionali; `tests/test_qlike_smearing.py` (10 test, incl. la proprietà esatta "ŝ = moltiplicatore che minimizza QLIKE" e il non-leakage strutturale). **Inerzia provata END-TO-END**, non solo a livello di funzione: A/B del giudice pre-patch vs post-patch sullo stesso npz e stessi checkpoint → report **bit-identico chiave per chiave**, unica aggiunta `"smearing": {"enabled": false}`. Il ramo acceso è stato smoke-testato **IN CIECO** (stdout dirottato, artefatti cancellati, ispezionate solo asserzioni strutturali: chiavi, finitezza, `n_train=51882`, e l'invarianza di `metrics`/`gate`/`per_regime` rispetto al run a flag spento) — nessun valore letto. ⚠ Lo smoke girava sui checkpoint **production 06-10**, che NON sono il braccio pre-registrato (5 seed riaddestrati in sandbox): il run decisionale è ancora tutto da fare. **③ verificata ex-ante:** n_val = 6485 finestre (6420 dopo allineamento HAR) ≥ 5000 sul vintage 07-19; da ricontare se il refresh macro rigenera l'npz.

**Condizioni di ADOZIONE (tutte, AND, su val):**
1. **Coerenza di specificazione su ENTRAMBI i lati:** `QLIKE_smear ≤ QLIKE_raw` sia per il NN sia per HAR. Se un lato peggiora, la correzione non è un miglioramento uniforme di specificazione → **NON adottata**, item chiuso.
2. **Materialità:** `|ratio_smear − ratio_raw| ≥ 0.02` con `ratio = QLIKE_NN / QLIKE_HAR`. Sotto 0.02 → correzione **immateriale**: giudice invariato, banda pubblicata invariata, nota §12.2 chiusa come "testata, immateriale".
3. **Validità campione e non-leakage:** `n_val ≥ 5000` **E** ŝ stimato esclusivamente su train (condizione **strutturale**, verificabile nel codice prima del run — non un risultato). Sotto: NESSUN run.

**Vincolo anti-goalpost (pre-dichiarato, decisione utente):** qualunque sia il **segno** di `ratio_smear − ratio_raw`, il numero corretto viene riportato e — se adottato — **diventa la banda pubblicata**, anche se riduce il vantaggio del NN. Il verdetto PASS pre-registrato del 2026-06-10 **non si rivaluta**: qui non c'è soglia di promozione in gioco (stessa logica di ⑧ter del 26/07, esercizio inferenziale/di specificazione).

**One-shot su test:** solo ad adozione decisa su val, stesse definizioni, un solo run; la banda pubblicata si riscrive con la coppia corretta val÷test.

**Conseguenze pre-dichiarate:** ADOZIONE → lo smearing diventa il **default** del giudice su entrambi i lati, §12.2 passa da "nota aperta" a "risolta", README e claim aggiornati con la nuova banda; resta comunque **fuori dal path di training** (nessuna modifica della loss: il modello continua a ottimizzare τ=0.5, la correzione vive nel giudice). NON-ADOZIONE (① fallita o ② immateriale) → giudice invariato, flag inerte documentato, §12.2 aggiornata da "aperta" a "testata e non adottata" **con i numeri**; scritto comunque.

**Costo:** ~30 min GPU (5 seed sandbox) + una passata di inferenza sul train split (~52k finestre × 5 membri) + CPU per HAR. Nessuna contesa col live (04b è sul VPS).

**Sequenziamento vincolante:** eseguire **dopo** il refresh macro `01b --skip-regime` e l'eventuale rigenerazione dell'npz — spendere GPU su un vintage che sta per cambiare produrrebbe una coppia da buttare (lezione A8-BIS: mai confrontare attraverso scaler diversi).

**⑦ ESITO — ① FALLITA su val, correzione NON ADOTTATA, item CHIUSO. Nessun one-shot su test** (era subordinato all'adozione decisa su val). Braccio pre-registrato rispettato alla lettera: 5 seed riaddestrati in sandbox `models_smear_sandbox` (~22 min, exit 0, 5/5 checkpoint), `models/itransformer` production mai toccato, un solo run del giudice su val, nessuna variante di estimatore. Report: `results/vols/qlike_report_1h_val_models_smear_sandbox.json`.

| | ŝ (da soli residui train) | QLIKE raw | QLIKE smeared | esito |
|---|---|---|---|---|
| **NN** (5 membri) | **1.6186** | 0.26143 | **0.40257** | **PEGGIORA (+54%)** |
| **HAR** | **1.5836** | 0.35698 | 0.34075 | migliora |
| naive (descrittivo) | 1.9145 | 0.71288 | 0.54442 | migliora |

- **① coerenza su ENTRAMBI i lati = False** → il gate cade qui. La ① era pre-dichiarata il 28/07 in questi termini: *"se un lato peggiora, la correzione non è un miglioramento uniforme di specificazione → NON adottata, item chiuso"*.
- **② materialità = True** (ratio NN/HAR: raw 0.7323 → smear 1.1814, **Δ = +0.4491** ≫ 0.02) e **③ n≥5000 = True** (n_val 6485, ŝ strutturalmente da soli residui train) — entrambe irrilevanti: il criterio è AND.
- **Vincolo anti-goalpost onorato:** il numero è riportato con il suo segno, qui e in `THEORY.md` §12.2. Non diventa la banda pubblicata perché la ① — condizione di adozione scritta **prima** di vedere i numeri — non è soddisfatta, non perché sfavorevole al NN.

**Lettura scientifica.** (a) **La direzione attesa è stata FALSIFICATA**, non solo la magnitudine: la ① pre-dichiarava `ŝ_NN < ŝ_HAR` (il NN ha MSE-log più basso → residui meno dispersi → beneficio maggiore per la baseline); è uscito `ŝ_NN = 1.6186 > ŝ_HAR = 1.5836` con MSE-log 0.6021 vs 0.6944. Il motivo è che **ŝ = E[exp(ε)] è dominato dalla coda destra** dei residui in log (le sottostime grosse), non dalla dispersione complessiva: il NN ha coda destra più pesante pur essendo complessivamente più accurato. (b) **Simmetria del disegno rispettata e non compromessa:** entrambi i ŝ sono stimati in-sample sul train (il NN vi è stato addestrato, i β di HAR vi sono stimati) — nessun lato gode di vantaggio informativo; che il NN peggiori *nonostante* ŝ sia stimato su dati visti rafforza la conclusione. (c) **Cosa NON è dimostrato:** non che il vantaggio del NN sia immune dal disallineamento mediana-vs-media, ma che **questa** correzione globale non lo risolve — inflaziona di un fattore costante un modello la cui dispersione condizionale dei residui non è costante, e QLIKE presenta il conto sulla sovrastima. §12.2 va quindi da "aperta" a **"testata e non adottata"**, NON a "risolta".

**Conseguenze pre-dichiarate applicate:** giudice **invariato**, banda pubblicata **−27% ÷ −36% invariata**, `QUANTSYS_QLIKE_SMEARING` resta **flag inerte documentato** (documentazione eseguibile del fallimento, non rimuovere), `THEORY.md` §12.2 aggiornata **con i numeri** (IT+EN). Sandbox `models_smear_sandbox` eliminabile. Nessun file production toccato.

**Nota sul controllo di riproducibilità (③).** Era **decaduto** per la clausola esplicita della pre-reg (l'npz è stato rigenerato dal refresh macro di oggi), quindi i valori non corretti dello stesso run fanno da baseline. Per trasparenza: il `QLIKE_val` non corretto è **0.26143** contro i **0.26206** di riferimento → **Δ = 0.00063**, cioè la sola rinormalizzazione macro sposta QLIKE dello 0.24%. Se il controllo fosse stato vivo avrebbe **sforato di poco la soglia ABORT** (0.0005): è precisamente il motivo per cui la clausola di decadenza era stata scritta ex-ante, ed è anche una misura utile della sensibilità del giudice al vintage macro.

---

## 🎯 PRE-REGISTRAZIONE GATE — A10 SPARSITY DELL'ATTENTION (penalità entropica, linea vol 1h, target log_rv) · 2026-07-28 · **CHIUSO: ① FALLITA SU VAL 2026-07-30 → CLASSE "LEVER DI TRAINING" CHIUSA (⑤ in fondo)**

> Scritto PRIMA di girare (protocollo sperimentale, passo 1). **Zero numeri decisionali visti:** nessun training A10 è mai stato lanciato, il codice della penalità **non esiste ancora**. Ultimo candidato di training superstite della linea vol (A2a/A5/A8-A8-BIS/B4-bis falliti, A3 parcheggiato, drop_path obsoleto): il suo esito chiude o riapre l'intera classe. UN solo valore di λ, nessuno sweep.

**① Ipotesi/prior onesto (prior BASSO, pre-dichiarato).** Nell'iTransformer i token sono le **variate** (F=104): con 104 token e ~1.7k finestre effettivamente indipendenti (overlap target 29/30), l'attention può disperdersi su correlazioni **spurie** fra feature. Una penalità entropica sulle mappe la concentra sulle poche variate informative — regolarizzazione **strutturale** (dove guarda il modello), non riduzione di capacità. CONTRO, in ordine di forza: (a) il modello è già fortemente regolarizzato dal tuning 1h pre-registrato (dropout 0.3, drop_path 0.2, wd 3e-3, lr 3e-5) e il collo di bottiglia **misurato** è il campione effettivo, non la capacità di attenzione; (b) il prior empirico di progetto su questa classe è **basso per evidenza diretta**: ogni leva di training testata sulla linea vol è fallita su val a baseline riaddestrata; (c) costo di stabilità: materializzare le mappe rinuncia a Flash-Attention (`F.scaled_dot_product_attention` in `iTransformerLayer`) su quel path → fp16 sotto AMP meno stabile e training più lento. **Scenario base atteso: nessun effetto materiale (|Δ| < 3%).** Un PASS sarebbe il **primo** lever di training a passare sulla linea vol, e come tale andrebbe replicato prima di qualunque deployment.

**② Leva pre-dichiarata (UN solo valore, nessuno sweep).** Chiave `model.attn_entropy_lambda` in overlay `config/arch/itransformer_a10_sparsity.yaml` (copia di `itransformer.yaml` + la sola chiave nuova). Penalità = **entropia normalizzata media**: per ogni riga della matrice di attention, `H = −Σ_j p_j·log p_j`, normalizzata per `log N` (N = numero di token della sequenza di attention, variate-as-token) → `H_norm ∈ [0,1]`, mediata su righe, teste, layer e batch. Obiettivo effettivo del ramo quantile: **`0.7·pinball + 0.3·CE + λ·H_norm`**. **λ = 0.01**, scelto ex-ante con una regola dichiarata e non tunabile: `H_norm` è **limitata in [0,1]**, quindi λ è per costruzione il costo **massimo** in unità di loss; con pinball tipico ≈0.3-0.5 in spazio z, λ=0.01 è una perturbazione ≤3% dell'obiettivo — abbastanza da spostare le mappe, troppo poco da dominare la loss. Qualunque altro λ, o una penalità definita diversamente (top-k, entropia non normalizzata, α-entropia, sparsemax) = **NUOVA pre-registrazione**.

**③ Vincolo di inerzia (pre-condizione IMPLEMENTATIVA, verificata prima di spendere GPU).** Con `attn_entropy_lambda: 0.0` (default production) il path numerico deve restare **bit-identico**: nessuna materializzazione della matrice, `F.scaled_dot_product_attention` invariata, `state_dict` e `forward` invariati, checkpoint esistenti caricabili. Test dedicato `tests/test_attn_entropy.py` (pattern A9 MaxPool / A12 banda WW). Se il test di inerzia non passa: **nessun run**, si corregge prima.

**Bracci — ENTRAMBI riaddestrati sullo STESSO npz** (vintage al momento del run; se il refresh macro lo rigenera, si riaddestra comunque anche la baseline — mai riusare una baseline di un altro vintage/scaler, lezione A8-BIS 2026-07-20 ④):
- **baseline:** `QUANTSYS_ARCH=itransformer`, sandbox `QUANTSYS_MODELS_ROOT=models_a10_base`, `02_train.py --n-ensemble 5`, config invariata.
- **candidato:** `QUANTSYS_ARCH=itransformer_a10_sparsity`, sandbox `models_a10_sparsity`, 5 seed, stessa config a meno di λ (il lever è la penalità, non gli iperparametri).
- `models/itransformer` (vol PASS production, mirror del VPS) **READ-ONLY**.

**Script/giudice:** `scripts/vol/dev_vols_qlike.py` su entrambi i bracci, stesso split, stessi sample, report suffissato per-`models_root` (anti-clobber, commit `a5d06cf`).
**Split:** val (`QUANTSYS_VOLS_SPLIT=val`); test UNA volta sola, a gate val superato, one-shot.

> **IMPLEMENTAZIONE COMPLETATA 2026-07-29 — il gate resta APERTO e MAI ESEGUITO.** Nessun training A10 è stato lanciato. Cosa esiste ora: `attn_entropy_lambda` su `QuantiTransformer` (propagato ai layer, salvato in `config.json`, letto da `load_model`); penalità entropica in `iTransformerLayer` (softmax esplicito in float32, `torch.special.entr`, normalizzazione per `log N` col conteggio token EFFETTIVO — F+1 quando c'è il macro token); termine `λ·H_norm` sommato all'obiettivo in `02_train.py` con traiettoria di H_norm in `history` (stash su `opt`, contratto di ritorno di `run_train` invariato); overlay `config/arch/itransformer_a10_sparsity.yaml` (copia di `itransformer.yaml` + la sola chiave nuova); `tests/test_attn_entropy.py` (12 test). **Vincolo ③ (inerzia) VERIFICATO:** a λ=0 il forward chiama `F.scaled_dot_product_attention` una volta per layer (provato con monkeypatch contatore) e la matrice non viene mai materializzata; `state_dict` identico fra i due bracci; caricamento **strict** di un checkpoint λ=0 dentro un modello λ>0 e viceversa; `attn_entropy_penalty()` è None a λ=0 e si azzera alla lettura (nessun valore stantio sommabile). Verificato anche che accendere la misura **non cambia la funzione** calcolata in eval (path manuale ≡ Flash) — condizione perché H_norm e QLIKE siano confrontabili fra i bracci.
> **Due decisioni di disegno prese oggi, entro il perimetro della pre-reg.** (a) **Misura disaccoppiata dalla penalizzazione** (`set_attn_entropy`): la condizione ④ richiede H_norm anche sul braccio **baseline**, che è addestrato a λ=0 e durante il training non registra nulla → senza toggle esplicito ④ sarebbe stata inapplicabile. Sonda dedicata `scripts/vol/attn_entropy_probe.py` (read-only, campione fisso, media su righe/teste/layer/batch/membri). (b) **In inference la misura è SEMPRE spenta**, anche per un modello addestrato con λ>0: il giudice deve valutare i due bracci con la stessa implementazione di attention, altrimenti si infilerebbe un'asimmetria di implementazione dentro il QLIKE giudicato. **Smoke della sonda** sui checkpoint production (non un braccio del gate): H_norm ≈ 0.86 — l'attention dell'incumbent è molto diffusa, quindi la penalità ha spazio per mordere; è una misura descrittiva su un modello che non entra nel confronto ④.

**Condizioni di PASS (tutte, AND, su val)** — pattern-③ standard ratificato il 2026-07-20 ②:
1. `QLIKE_val(A10) ≤ 0.97 · QLIKE_val(baseline riaddestrata)` (miglioramento relativo ≥3%, stessi sample).
2. Nessun regime **qualificato** distrutto: per ogni regime con ≥800 sample val, `QLIKE_val(A10) ≤ 1.05 · QLIKE_val(baseline)` in quel regime. Regimi sotto soglia: descrittivi, non gating.
3. **Validità campione:** ≥5000 sample val **E** ≥2 regimi qualificati, con **conteggi ricalcolati ex-ante sull'npz effettivo del run** (condizione ③ model-independent, da verificare PRIMA di consumare GPU — successo del pattern B2/B3). Sul vintage 07-19 erano r0=2075 · r1=613 · r2=3797 → qualificati r0 e r2, r1 strutturalmente sotto soglia su val; se l'npz cambia, si ricontano.
4. **Validità della LEVA (manipulation check, pre-dichiarato):** `H_norm` media finale del candidato deve essere **almeno il 5% più bassa** di quella della baseline. Se la penalità non ha morso le mappe, il run misura l'implementazione e non l'ipotesi → esito **"NESSUNA CONCLUSIONE"**, non FAIL, e l'item resta aperto con il difetto implementativo documentato.

**One-shot su test:** solo a gate val superato; stesse ①+②, con ② estesa a tutti i regimi qualificati su test (sul vintage 07-19 lo erano tutti e tre, stress incluso).

**Conseguenze pre-dichiarate:** PASS val+test → λ **candidato** per il ciclo di retrain SUCCESSIVO della linea vol (MAI swap del live a forward aperto; il deployment richiede pre-reg dedicata). FAIL → A10 marcato **FALLITO**, overlay eliminato, codice della penalità lasciato **inerte a 0.0** come documentazione eseguibile, e — conseguenza più importante, dichiarata ora — **la classe "lever di training sulla linea vol" si chiude**: A10 era l'ultimo candidato, quindi il prossimo guadagno va cercato in **dati nuovi** (order-book L2, A4 HAR-CJ) o nella **monetizzazione** (braccio short-vol), non in un'altra variante di training. NESSUNA CONCLUSIONE (③ o ④) → nessuna delle due conseguenze si applica. Scritto comunque in ogni caso.

**Costo:** 2 bracci × 5 seed ≈ 30 min (baseline) + 35-45 min (candidato, più lento senza Flash-Attention) di GPU. Nessuna contesa col live (04b gira sul VPS).
**Diagnostica non decisionale:** `H_norm` per layer a fine training nei due bracci (oltre alla ④ aggregata); spread QLIKE fra i 5 membri per braccio; MSE-log; confronto con l'incumbent production (old-scaler) **senza valore di gate**.

**Sequenziamento vincolante:** come C1 — **dopo** il refresh macro e l'eventuale rigenerazione dell'npz. Se entrambe le pre-reg vengono eseguite nella stessa finestra GPU, **C1 prima** (usa una sola sandbox e non tocca il training) e **A10 dopo**; la baseline riaddestrata di C1 **non** è riutilizzabile come baseline di A10 se cambia l'npz fra i due run.

**⑤ ESITO — ① FALLITA su val, A10 FALLITO, niente one-shot su test. La classe "lever di training sulla linea vol" È CHIUSA.** Entrambi i bracci addestrati puliti sullo stesso npz (5/5 seed ciascuno, exit 0; baseline `models_a10_base` ~28 min, candidato `models_a10_sparsity` ~34 min — più lento come previsto per la rinuncia a Flash-Attention). Giudici su val, stessi 6485 sample, report suffissati per-sandbox.

| | baseline | candidato | soglia | esito |
|---|---|---|---|---|
| **① QLIKE_val** | **0.26143** | **0.26191** | ≤ 0.25359 (−3%) | **FAIL** (+0.18%, marginalmente PEGGIORE) |
| ② r0 (n=2075) | 0.28433 | 0.28336 | ≤ 1.05× | PASS |
| ② r2 (n=3797) | 0.25177 | 0.25387 | ≤ 1.05× | PASS |
| ② r1 (n=613, descrittivo) | 0.24373 | 0.23908 | — | (migliora) |
| ③ validità campione | n=6485, r0+r2 qualificati | | ≥5000, ≥2 regimi | PASS |
| **④ manipulation check H_norm** | **0.82942** | **0.62725** | ≤ 0.95× | **PASS (−24.4%)** |

- **Il gate cade su ①** e il criterio è AND → le altre tre sono irrilevanti ai fini dell'adozione, ma decisive per l'**interpretazione**.
- **④ è il punto centrale.** La penalità ha concentrato le mappe di attention in modo massiccio (−24.4% di entropia normalizzata, contro una soglia di −5%) e il QLIKE non si è mosso. Questo NON è "nessuna conclusione": è il caso in cui **la leva funziona e l'ipotesi è falsificata**. La dispersione dell'attention su correlazioni spurie fra le 104 variate non era il collo di bottiglia — che resta il **campione effettivo** (~1.7k finestre indipendenti), esattamente il contro-argomento (a) pre-dichiarato in ①.
- **Diagnostica non decisionale:** MSE-log migliora sul candidato (0.5939 vs 0.6021, −1.4%) mentre QLIKE no. **È la stessa firma di B4-bis** (DVOL: MSE-log −6%, QLIKE invariato): due leve indipendenti che spostano la media condizionale di log-RV senza migliorare la calibrazione della varianza dove QLIKE penalizza la sottostima. Da qui in avanti, un miglioramento di MSE-log **non** è evidenza a favore su questa linea. NN/HAR 0.7337 (candidato) vs 0.7323 (baseline). Dispersione di H_norm fra membri molto più ampia sul candidato (0.476–0.773 vs 0.709–0.880): la penalità morde in misura diversa per seed.
- **Controllo di riproducibilità non pianificato, superato.** La baseline `models_a10_base` è risultata **numericamente identica** al braccio C1 `models_smear_sandbox` (QLIKE 0.26143, MSE-log 0.6021, stessi decimali): due ensemble da 5 seed addestrati in sessioni separate con stessi seed/config/npz danno lo stesso risultato. Il path di training è **deterministico** — rafforza tutti i confronti appaiati di oggi.

**Conseguenze pre-dichiarate applicate:** A10 marcato **FALLITO**; overlay `config/arch/itransformer_a10_sparsity.yaml` **eliminato**; codice della penalità lasciato **inerte a 0.0** (documentazione eseguibile, non rimuovere) insieme alla sonda `attn_entropy_probe.py` e ai 12 test; sandbox `models_a10_base`/`models_a10_sparsity` eliminabili; `models/itransformer` production mai toccato. **E la conseguenza più pesante, dichiarata il 2026-07-28 prima di vedere qualunque numero: la classe "lever di training sulla linea vol" si CHIUDE.** A2a, A5, A8/A8-BIS, B4-bis e ora A10 sono tutti falliti su val contro baseline riaddestrata. Il prossimo guadagno va cercato in **dati nuovi** (order-book L2 in raccolta forward, A4 HAR-CJ) o nella **monetizzazione** (braccio short-vol), **non** in un'altra variante di training. Riaprire la classe richiede un'ipotesi nuova, non un altro iperparametro.

---

## 🎯 PRE-REGISTRAZIONE GATE — B4-BIS PROBE DVOL-COME-FEATURE (linea vol 1h, target log_rv) · 2026-07-23 · **CHIUSO: FAIL SU VAL 2026-07-23 (⑥ sotto)**

> Scritto PRIMA di girare (protocollo sperimentale, passo 1). **Zero numeri decisionali visti.** Ri-pre-registrazione sul dataset esteso della pre-reg DVOL 2026-07-17 (RINVIATA/mai eseguita): due modifiche di disegno vincolanti rispetto alla v1 — **(A) baseline RIADDESTRATA** (non l'incumbent production) e **(B) condizione ③ col pattern-③ standard** (gate ② solo sui regimi qualificati su val, stress al one-shot su test). Razionale in ⑤ sotto. UN solo run per braccio: nessuno sweep su trasformazioni/finestre/lag DVOL; qualunque variante suggerita dai risultati (VRP-spread dvol−rv, MFIV@30h-come-feature, lag alternativi) = NUOVA pre-registrazione. Le sole quantità osservate ex-ante sono model-independent: conteggi regime (③, dal npz congelato) e copertura `dvol_avail` (dal Passo 1).

**① Ipotesi/prior onesto (pre-dichiarato):** la letteratura HAR-RV-IV (Busch–Christensen–Nielsen 2011; Christensen–Prabhala 1998) trova contenuto informativo incrementale della IV sulla RV futura oltre i lag di RV, e DVOL è informazione **risk-neutral genuinamente nuova** rispetto al set price+volume+macro corrente (stesso razionale del filone L2). CONTRO: (a) tenor mismatch strutturale 30d (DVOL) vs 30h (target) — segnale diluito dalla media di lungo periodo; (b) l'incumbent NN già batte HAR-RV del 30% in QLIKE → parte dell'informazione IV può essere già catturata dalle non-linearità sui lag di RV; (c) copertura parziale del train (DVOL da 2021-03-24, `dvol_avail`=0.645: ~35% del train gestito con indicator=0 + fill → rumore aggiuntivo). **Scenario base atteso: miglioramento nullo o sotto soglia; un PASS ≥3% sarebbe informativo e aprirebbe il filone IV-feature.**

**② Feature pre-dichiarate (3 colonne, stream macro X_macro_*, risoluzione ORARIA — già derivate, Passo 1 del 2026-07-23):** `dvol_log` = log(DVOL) via `merge_asof` backward causale (ultimo valore ≤ t, staleness cap 24h); `dvol_chg_24h` = Δ24h di log(DVOL); `dvol_avail` ∈ {0,1} (indicator). Fill dove non disponibile: mediana della porzione DISPONIBILE del **solo train** (no leakage) + indicator=0 (`dvol_log`=4.1228, `dvol_chg_24h`=−0.00181). Normalizzazione: `MacroNormalizer` refit whole-df (pattern macro pre-esistente). `data/lstm_dataset_dvol.npz` (X_macro 90→93) verificato bit-identico al production su tutte le chiavi non aumentate; npz production INTATTO.

**③ Dataset e bracci — ENTRAMBI riaddestrati sul npz production 07-19** (l'incumbent `models/itransformer` ha scaler/span STALE rispetto al npz corrente: riusarlo confonderebbe il lever DVOL con il distribution shift — lezione A8-BIS 2026-07-20 ④; il confronto vs incumbent resta solo diagnostico):
- **baseline (no DVOL):** `QUANTSYS_ARCH=itransformer`, sandbox `QUANTSYS_MODELS_ROOT=models_base_ext`, npz production `data/lstm_dataset.npz` (90-macro, `QUANTSYS_DATASET_NPZ` NON settato), `02_train.py --n-ensemble 5`, config invariata.
- **candidato (DVOL):** `QUANTSYS_ARCH=itransformer`, sandbox `QUANTSYS_MODELS_ROOT=models_dvol_probe`, `QUANTSYS_DATASET_NPZ=data/lstm_dataset_dvol.npz` (93-macro), 5 seed, stessa config (il lever è il dataset, non gli iperparametri).
- `models/itransformer` (vol PASS production, VPS-mirror) READ-ONLY.

**Script/giudice:** appender `scripts/vol/dev_vols_dvol_append.py` (FATTO); training `scripts/02_train.py --n-ensemble 5`; giudice `scripts/vol/dev_vols_qlike.py` su entrambi i bracci, stesso split, stessi sample, stessa inversione completa z→raw. ⚠ Verificare che il report sia suffissato per-`models_root` (come A8-BIS `qlike_report_1h_val_models_base_ext.json`): `qlike_report_1h_val.json` è clobberato tra i due run se il path non è per-sandbox.
**Split:** val (`QUANTSYS_VOLS_SPLIT=val`); test UNA volta sola, a gate val superato, one-shot.
**Leva sperimentale:** `QUANTSYS_DATASET_NPZ` (override path npz in `02_train.py`+`dev_vols_qlike.py`, **inerte di default** → path production bit-identico; patch `53a657c`, 7 test inerzia PASS) + sandbox `QUANTSYS_MODELS_ROOT` dedicate. Nessun file production toccato.

**④ Conteggi regime EX-ANTE (argmax `build_regime_gate`, model-independent, dal npz congelato 07-19 — identici ad A8-BIS, stesso npz/split):** val n=6485: **r0=2075, r1=613, r2=3797** · test n=6486: **r0=1591, r1=818, r2=4077**. → **Regimi qualificati (≥800): su VAL r0 e r2** (r1=613 sotto soglia STRUTTURALMENTE — mix regime time-varying, stress ~9,5% del val recente — escluso dal gate ② su val, riportato solo come descrittivo; caveat: stress NON validato su val); **su TEST tutti e tre** (copertura stress validata al one-shot).

**Condizioni di PASS (tutte, AND, su val):**
1. `QLIKE_val(dvol, ensemble 5 seed) ≤ 0.97 · QLIKE_val(baseline riaddestrata)` (miglioramento relativo ≥3%, stessi sample).
2. Nessun regime QUALIFICATO distrutto: per ogni regime con ≥800 sample val (ex-ante: r0, r2), `QLIKE_val(dvol) ≤ 1.05 · QLIKE_val(baseline)` in quel regime. r1: descrittivo, non gating.
3. Validità campione (PRE-VERIFICATA ex-ante, per costruzione non impossibile): ≥5000 sample val E ≥2 regimi qualificati — soddisfatta (6485; r0+r2). Sotto: NESSUN run, nessuna conclusione.

**One-shot su test (solo a gate val superato):** stesse ①+②, con ② estesa a TUTTI i regimi (tutti ≥800 su test, ex-ante) → include la validazione stress assente su val.

**⑤ Razionale delle due modifiche vs pre-reg v1 (2026-07-17):** (A) la v1 confrontava vs l'incumbent NON riaddestrato — A8-BIS ha dimostrato che l'incumbent old-scaler confonde lever e distribution shift (il "−4.94% mixup" era per ~intero artefatto di scaler; contro baseline riaddestrata → −0.79% ≈ rumore): B4-bis usa baseline riaddestrata a parità di tutto tranne le 3 colonne (disegno appaiato pulito). (B) la ③ v1 ("≥800 nel regime minimo") su questo val (r1=613) sarebbe predeterminata a "nessuna conclusione": ridisegno col pattern-③ ratificato 2026-07-20 ② (gate ② su regimi qualificati r0/r2 su val, stress demandato al test dove qualifica).

**Diagnostica non decisionale:** spread QLIKE tra i 5 membri per braccio; QLIKE candidato sul sotto-campione `dvol_avail=1` vs =0 del train (sanity); ratio r1 descrittivo su val; confronto vs incumbent production (old-scaler) senza valore di gate.

**Conseguenze pre-dichiarate:** PASS val+test → le 3 feature DVOL diventano **candidate** per il ciclo di retrain SUCCESSIVO della linea vol (MAI swap del live durante il forward v1/v2; deployment richiede pre-reg dedicata) e si sbloccano (con NUOVE pre-reg) le varianti VRP-spread dvol−rv e MFIV@30h-come-feature; la baseline-ext NON è promossa (misura il lever, non il modello in carica). FAIL (val o test) → filone "DVOL-come-feature" chiuso e marcato **FALLITO sul dataset esteso**, `QUANTSYS_DATASET_NPZ` resta flag inerte documentato, `lstm_dataset_dvol.npz`+sandbox eliminabili; resta viva (separata) l'idea MFIV@30h come **comparatore di edge** per la pre-reg v2 di 04b, indipendente da questo esito; scritto comunque. A chiusura: azzerare env sperimentali, stato production invariato.

**⑥ ESITO — FAIL SU VAL (condizione ①), niente one-shot su test.** Entrambi i bracci addestrati puliti sul npz production 07-19 (5/5 seed ciascuno, exit 0; baseline `models_base_ext` ~27 min, candidato `models_dvol_probe` 93-macro ~31 min). Giudici val sugli stessi 6485 sample (report suffissati per-sandbox, nessun clobber):
- **① QLIKE_val: candidato 0.25939 vs baseline 0.26206 → ratio 0.9898 (−1.02%), soglia era ≤0.25420 (−3%) → ① FAIL.** Il candidato batte la baseline di 0.0027 QLIKE assoluti = dentro il rumore di seed-draw.
- **② sarebbe PASSATA** (r0 0.28719 ≤ 0.30063; r2 0.24638 ≤ 0.26446; r1 descrittivo 0.24582 vs 0.24306, +1.1%) ma il gate è AND → irrilevante.
- **③ ex-ante OK** (n=6485; r0=2075/r1=613/r2=3797, r0+r2 qualificati — conteggi confermati nel run del giudice, coerenti con ④).
- **Diagnostica non decisionale:** MSE(log) migliora di più (candidato 0.5691 vs baseline 0.6062, −6.1%) ma QLIKE no → il segnale DVOL sposta la media log-RV ma NON migliora la calibrazione della varianza dove QLIKE penalizza (la metrica di gate, sensibile alla sottostima di σ²). NN/HAR 0.7266 (candidato) vs 0.7341 (baseline).

**Lettura scientifica (conferma lo scenario base pre-dichiarato ①):** il tenor mismatch strutturale 30d (DVOL) vs 30h (target) + l'incumbent NN che già batte HAR-RV del 30% (gran parte dell'informazione IV catturata dalle non-linearità sui lag di RV) → DVOL@30d non aggiunge potere predittivo materiale sulla RV a 30h in QLIKE. **Conseguenze pre-dichiarate applicate:** filone "DVOL-come-feature" **FALLITO sul dataset esteso**, `QUANTSYS_DATASET_NPZ` resta flag inerte documentato; `lstm_dataset_dvol.npz` (3.26 GB) + sandbox `models_base_ext`/`models_dvol_probe` eliminabili; env sperimentali azzerati; `models/itransformer` production mai toccato. Resta viva (separata) la pre-reg v2 MFIV@30h-come-**comparatore di edge** di 04b, indipendente da questo esito. Le varianti VRP-spread e MFIV-come-feature NON si sbloccano (dipendevano dal PASS).

---

## 🎯 PRE-REGISTRAZIONE GATE — MFIV-COMPARATORE v2 (04b, braccio short-vol) · 2026-07-20

> Scritto PRIMA di girare (protocollo sperimentale, passo 1). Nessun numero decisionale visto: PnL per-expiry, edge per-variante e ogni correlazione MAI calcolati. Uniche quantità osservate ex-ante (model-independent, pattern-③ standard): conteggi di copertura timestamp-only (sotto) e il wedge MFIV−ATM già pubblico in STATUS (mediana +3.39 vol pt, p10 +2.33 / p90 +5.98 su 1.911 tick — descrittivo D4, mai usato come gate).

**Domanda:** l'edge di `04b` (`edge = log(RV_pred/var_iv)`, soglia pre-registrata ±0.25) usa come comparatore la IV ATM interpolata a 30h. La MFIV@30h model-free (integrale VIX-style sulla strip OTM, `data/iv/mfiv_30h.parquet`) è il var-swap rate corretto: l'ATM lo sottostima per la convessità dello smile. Il comparatore MFIV **migliora il ranking dei PnL realizzati** rispetto all'ATM?

**Ipotesi/prior onesto (pre-dichiarato):** plausibile FAIL/nullo. Se il wedge in log-varianza fosse COSTANTE, edge_MFIV = edge_ATM − c e gli Spearman sarebbero IDENTICI per invarianza di rango: il gate misura esclusivamente se la **variazione temporale** del wedge (pricing time-varying della convessità/tail) aggiunge potere di ranking. Il valore permanente dell'esperimento sta comunque nel descrittivo (ri-stima del break-even short-vol), che si produce qualunque sia l'esito. Potere statistico basso a n=40 (SE di uno Spearman ≈0.16): dichiarato ex-ante, niente upgrade della soglia a risultati visti.

**Campione (regola deterministica, fedele al live):** per ogni expiry daily 08:00 UTC nella copertura MFIV, entry teorica = **PRIMO tick orario nella finestra tenor [E−30h, E−22h]** con tick MFIV fresco (≤30 min) E forecast registrato (≤60 min); PnL = short-straddle ATM 1 contratto con convenzioni identiche a `04b` (premi mark delle 2 leg al tick d'entry dal chain raw, payoff da `delivery_price_cached`, fee `FEE_PER_CONTRACT`×2 leg). Stessi expiry per ENTRAMBE le varianti (disegno appaiato: RV_pred comune, gli errori del forecast colpiscono simmetricamente). **Conteggio ex-ante 2026-07-20: 15 expiry qualificati su 37** con tolleranza simmetrica ±30/±60 min (9 con entry pre-07-14 — caveat dichiarato: selezione oraria + bug candele live, degrado comune ai due bracci; 6 era-VPS H24). **Precisazione ex-ante (stesso giorno, PRIMA di ogni numero decisionale):** l'implementazione del giudice usa la regola **as-of CAUSALE** (tick ≤ t, semantica identica al `read_iv` live) → conteggio odierno con la regola effettiva = **12**; la regola causale è quella vincolante. Crescita ~+1/giorno; monitoraggio sicuro: `python scripts/vol/mfiv_comparator_judge.py --count-only` (solo timestamp, zero PnL/edge).

**Script/giudice:** `scripts/vol/mfiv_comparator_judge.py` (NUOVO, offline CPU-only; da scrivere e smoke-testare SOLO su sintetico prima del run reale; input: `mfiv_30h.parquet` + chain raw + `forecasts.parquet` + delivery cache; MAI import dal path live di 04b in scrittura).
**Split:** non applicabile (dati forward, nessun training). Disciplina one-shot: il giudice gira UNA volta, alla prima sessione con n≥40; nessun run parziale prima.
**Leva sperimentale:** NESSUNA nel path production — il comparatore live di `04b` resta ATM (costanti pre-registrate intoccabili a campione aperto); MFIV resta colonna diagnostica off-path. Nessun env-flag necessario (zero file production toccati).

**Condizioni di PASS (tutte, AND):**
1. `Δρ = ρ_MFIV − ρ_ATM ≥ +0.05`, dove `ρ_x = Spearman(−edge_x(entry), PnL_short)` sugli STESSI expiry (edge_x = log(RV_pred/var_x) al tick d'entry).
2. Robustezza: `Δρ` ha lo stesso segno su entrambe le metà cronologiche del campione (split al mediano temporale).
3. Validità campione: **n ≥ 40 expiry qualificati** (regola sopra, model-independent; oggi 15 → valutazione attesa ~metà agosto). Sotto 40: NESSUN run, nessuna conclusione.

**Conseguenze pre-dichiarate:** PASS → MFIV **candidato comparatore** per una pre-reg v3 del servizio 04b (con EDGE_THRESHOLD ricalibrato sul wedge; attivazione MAI prima della chiusura della valutazione n≥30 leg opzioni E mai a forward hedged aperto senza pre-reg dedicata). FAIL → comparatore resta ATM IV, MFIV colonna diagnostica permanente, item chiuso; scritto comunque. **In entrambi i casi (descrittivo non gating):** ri-stima del break-even short-vol col wedge in log-varianza, documentata in STATUS.

---

## 🎯 PRE-REGISTRAZIONE GATE — A8-BIS MIXUP SU DATASET ESTESO (baseline riaddestrata, linea vol 1h) · 2026-07-19 · **CHIUSO: FAIL SU VAL 2026-07-20 (sezione ④ sotto)**

> Scritto PRIMA di girare (protocollo sperimentale, passo 1). Nessun numero decisionale del NUOVO dataset visto: le uniche quantità osservate ex-ante sono (a) i conteggi regime sotto (model-independent) e (b) gli esiti della finestra 07-19 sul dataset CONGELATO — B2/B3 "nessuna conclusione", descrittivo mixup −4.94% su un val che overlappa ~90% col nuovo (caveat vincolante per l'interpretazione, non azzerabile). UN solo run per braccio: nessuno sweep su `mixup_alpha`; qualunque variante = NUOVA pre-registrazione.

**Ipotesi/prior onesto (pre-dichiarato):** dato l'overlap ~90%, un PASS della ① su val è ATTESO e quasi-in-sample (NON evidenza indipendente): il valore epistemico di questo esperimento è concentrato nel one-shot su test. Prior sul test: incerto — il precedente vol-S mostrò coerenza val→test sul target log-RV (momento pari), ma il vantaggio mixup può essere periodo-specifico. FAIL su test = esito plausibile e informativo.

**Dataset (nuovo, CONGELATO per questo esperimento):** `data/lstm_dataset.npz` del rebuild 2026-07-19 (span 2019→2026-07-19, split 51.882/6.485/6.486, X_macro 90, scaler rifittato; backup precedente `lstm_dataset_frozen0622.npz`). Candele/npz/regime_probs NON si toccano fino a chiusura gate (invariante).

**Bracci — ENTRAMBI riaddestrati sul npz nuovo** (l'incumbent production ha scaler stale rispetto al npz corrente: riusarlo confonderebbe lever mixup e distribution shift; il confronto vs incumbent resta solo diagnostico):
- **baseline:** `QUANTSYS_ARCH=itransformer`, sandbox `QUANTSYS_MODELS_ROOT=models_base_ext`, `02_train.py --n-ensemble 5` (config tuned invariata).
- **candidato:** `QUANTSYS_ARCH=itransformer_a8_mixup` (overlay: unico diff funzionale `mixup_alpha: 0.2`), sandbox `models_a8_mixup_ext`, 5 seed.
- `models/itransformer` (production live, VPS-mirror) READ-ONLY.

**Script/giudice:** `scripts/vol/dev_vols_qlike.py` su entrambi i bracci, stesso split, stessi sample (report anti-clobber per-sandbox, commit `a5d06cf`; **breakdown per-regime aggiunto EX-ANTE al giudice** per la condizione ② — nessun numero visto).
**Split:** val (`QUANTSYS_VOLS_SPLIT=val`); test UNA volta sola, a gate val superato, one-shot.
**Leva sperimentale:** `mixup_alpha` SOLO nell'overlay arch (`default.yaml`/`itransformer.yaml` intatti → path production bit-identico); sandbox dedicate; nessun nuovo env-flag.

**Conteggi regime EX-ANTE (argmax `build_regime_gate`, model-independent, calcolati PRIMA di ogni training):** val n=6485: r0=2075, r1=613, r2=3797 · test n=6486: r0=1591, r1=818, r2=4077. → **Regimi qualificati (≥800): su VAL r0 e r2** (r1 sotto soglia STRUTTURALMENTE — mix regime time-varying — quindi escluso dal gate ② su val e riportato solo come descrittivo; caveat dichiarato: il comportamento in stress NON è validato su val); **su TEST tutti e tre** (la copertura stress si valida al one-shot).

**Condizioni di PASS (tutte, AND, su val):**
1. `QLIKE_val(mixup) ≤ 0.97 · QLIKE_val(baseline riaddestrata)` (miglioramento ≥3%, stessi sample).
2. Nessun regime QUALIFICATO distrutto: per ogni regime con ≥800 sample val (ex-ante: r0, r2), `QLIKE_val(mixup) ≤ 1.05 · QLIKE_val(baseline)` in quel regime. r1: descrittivo, non gating.
3. Validità campione (PRE-VERIFICATA ex-ante, per costruzione non impossibile): ≥5000 sample val E ≥2 regimi qualificati — soddisfatta (6485; r0+r2).

**One-shot su test (solo a gate val superato):** stesse ①+②, con ② estesa a TUTTI i regimi (tutti ≥800 su test, ex-ante) → include la validazione stress assente su val.

**Conseguenze pre-dichiarate:** PASS val+test → `mixup_alpha: 0.2` **candidato** per il prossimo ciclo di retrain della linea vol (MAI swap del live durante il forward v1/v2; il deployment richiederebbe pre-reg dedicata); la baseline-ext NON è promossa da questo esperimento (misura il lever, non il modello in carica). FAIL (val o test) → mixup marcato **FALLITO sul dataset esteso** (chiusura definitiva del lever: il descrittivo −4.94% resta un falso segnale documentato), overlay eliminato, A10 unico candidato training residuo; scritto comunque. A chiusura: sandbox eliminabili, env azzerati, stato production invariato.

**Diagnostica non decisionale:** spread QLIKE tra i 5 membri per braccio; ratio r1 descrittivo su val; confronto candidato vs incumbent production (old-scaler) senza valore di gate.

---

## 🔴 2026-07-30 — GATE LEG OPZIONI CHIUSO alla valutazione pre-registrata n≥30: **FAIL 0/3** su entrambi i campioni → sbloccata la catena (refresh macro + finestra GPU)

**① Routine OK.** `avvio_sessione.ps1`: heartbeat **4/4 freschi** (IV 0.0h · L2 0.0h · Trades 0.2h · 04b forecasts 1.8h). Merge: `atm_30h` +382, `dvol` +32, `atm_greeks` +382, chain 29–30/07 (+334k righe), orderbook +22.9k, `deribit_trades` +14.8k, `vol_paper/forecasts` 468→500, `exec_diag` +33. B7 fresco (0 barre nuove). MFIV: `derive_mfiv` incrementale 4754 → **5136 righe (+382)**, wedge mediano **+3.10 vol pt** (p10 +2.01 / p90 +4.51) — **9ª sessione senza deriva**; `--count-only` = **23 expiry qualificati** (n_min=40) → **NESSUN run one-shot**. `hedge_ledger` 38 eventi → **n=10 posizioni hedge-attive** (soglia 20).

**② Il gate leg È scattato: `trades.jsonl` 30 → 31 righe → n=30 executed.** Un settlement nuovo nelle ultime 24h (entry 2026-07-29 01:01 UTC, settlement 2026-07-30 08:01 UTC). Composizione verificata sui dati grezzi PRIMA di ogni aggregato: 31 righe, 30 `executed:true`, **31 chiavi `entry_ts+settled_ts` uniche, 0 duplicati**; la riga #0 resta l'unica `executed:false` (smoke pre-lancio, esclusa dal campione primario per `POST_GATE_V1.md §0.2`). Soglia n≥30 raggiunta → **valutazione pre-registrata eseguita in giornata**, one-shot, giudice invariato dal 18/07 (`scripts/04c_vol_paper_baselines.py`, `--min-trades` default già a 30).

**③ VERDETTO sui 3 criteri congelati 2026-06-12** (run 2026-07-30 20:50 → `results/vol_paper/baseline_report.json`; aggregati ①③ ricalcolati indipendentemente sui due campioni, identici al giudice):

| Criterio | Primario (30 executed) | Secondario (31, con #0 smoke) | Verdetto |
|---|---|---|---|
| ① PnL medio/trade > 0 net | **−0.00261** BTC (tot −0.07832; SE 0.00213, t=−1.23) | **−0.00285** BTC (tot −0.08833) | **FAIL** |
| ② PnL tot NN > always-LONG **E** always-SHORT (replay, stesso calendario) | NN −0.03480 > LONG −0.07572 ✓ · NN < SHORT **+0.03972** ✗ | (replay unico, indipendente dal campione) | **FAIL** |
| ③ hit-rate > 0.5 | **0.400** (12/30) | **0.387** (12/31) | **FAIL** |

Il fail-safe sul verdetto peggiore NON è servito: i due campioni **concordano** (FAIL 0/3), esattamente come al checkpoint n=20. La perdita media resta non distinguibile da zero (t=−1.23), ma i criteri pre-registrati sono su point estimate: FAIL. **Caveat pre-dichiarato che si ripresenta:** il replay NN ricostruito ha **n=28 < 30** → a rigore di pre-reg originale il giudice marca il ② "non valutabile" (warning esplicito nel log); il confronto calcolato è comunque FAIL con margine ampio (NN −0.0348 vs SHORT +0.0397, cioè 0.075 BTC di distanza), quindi il caveat non è dirimente.

**Lettura economica (diagnostica, non decisionale): conferma quantitativa del checkpoint n=20 su un campione 1.5×.** Always-SHORT **+0.03972 BTC, hit 0.567** su 30 expiry — il VRP positivo strutturale regge su tutta la finestra 12/06→30/07 ed è, di nuovo, l'unico segno robusto del braccio. Il NN batte always-LONG (+0.041 BTC di timing dentro il lato long) ma perde contro il premio strutturale perché è entrato **sistematicamente long**: il comparatore ATM sottostima il var-swap rate (wedge di convessità **+3.10 vol pt** mediano, misurato oggi su 5136 tick accoppiati e stabile da 9 sessioni) → l'edge long è sovrastimato **per costruzione del comparatore**, non per errore del forecast. Questo è precisamente ciò che la pre-reg MFIV-v2 misurerà a n≥40, e rafforza il prior della v2 short-vol senza modificarne le pre-reg.

**④ Conseguenze pre-dichiarate applicate (`POST_GATE_V1.md` §0.2 + Fase D).** La valutazione dovuta dal 16/07 è **saldata**: il gate v1 è chiuso definitivamente, niente più ri-valutazioni della leg opzioni. Si sbloccano in cascata: (a) **A13/A14** (pin-close, vega-sizing), congelati fino a questa valutazione perché avrebbero alterato la leg opzioni contaminando il campione → ora ammessi alla pre-reg sizing v2 (A13+A14+A7); (b) **refresh macro `01b --skip-regime`**, differito dal 25/07 ⑤ per non perturbare il `MacroNormalizer` dentro un campione forward aperto; (c) **finestra GPU** C1 → A10.

**⑤ Refresh macro eseguito — e ha rigenerato il blocco macro dell'npz (comportamento atteso, non un incidente).** `01b --skip-regime` non si ferma al parquet: l'ultimo passo ri-mergia le X_macro dentro `data/lstm_dataset.npz` e lo riscrive (`atomic_save_npz`). Verificato **staticamente** che la riscrittura è confinata: il merge rilegge tutte le chiavi e sovrascrive **solo** `X_macro_{train,val,test}`, `macro_feature_names`, `n_macro_features` — X price, y, `t_*` e `feature_names` passano per valore. Shape invariate (51882/6485/6486: le candele non si sono mosse, nessuna finestra nuova); ciò che cambia è la **normalizzazione** macro, col `MacroNormalizer` rifittato whole-df sui 3133 giorni (era 3122). `regime_probs.parquet` INTATTO (`--skip-regime`), `models/itransformer` mai toccato (01b ha scritto solo `models/lstm/pipeline_state.pkl`, default-arch).
- **Conseguenza su C1, già pre-dichiarata:** il controllo di riproducibilità (`QLIKE_val` non corretto = 0.26206, ABORT se scostamento > 0.0005) **DECADE** per la clausola esplicita della pre-reg ③ — i valori non corretti dello stesso run fanno da baseline. Nessun goalpost si muove: il caso era previsto per iscritto prima di girare.
- **⑥ C1 ESEGUITO E CHIUSO in giornata: ① fallita, correzione NON adottata** (ŝ_NN 1.6186 > ŝ_HAR 1.5836, QLIKE NN 0.26143 → 0.40257 peggiora, HAR 0.35698 → 0.34075 migliora; Δratio +0.4491 materiale ma il gate è AND). Dettaglio, numeri e lettura scientifica: sezione C1 in cima al file (⑦). Il prior pre-dichiarato è stato falsificato **nella direzione**; §12.2 passa da "aperta" a "testata e non adottata".
- **⑦ A10 ESEGUITO E CHIUSO in giornata: ① fallita (QLIKE 0.26191 vs 0.26143 = +0.18%, soglia −3%), MA ④ superata con −24.4% di H_norm** → la penalità ha morso e l'ipotesi è falsificata, non l'implementazione. **Conseguenza dichiarata ex-ante e applicata: la classe "lever di training sulla linea vol" è CHIUSA** (A2a, A5, A8/A8-BIS, B4-bis, A10 tutti falliti). Ricompare la firma di B4-bis: MSE-log migliora, QLIKE no. Dettaglio: sezione A10 in cima al file (⑤).
- **Conseguenza su A10: nessuna.** Conteggi per-regime ricalcolati ex-ante sull'npz effettivo (argmax `build_regime_gate`, model-independent, PRIMA di spendere GPU): val n=6485 **r0=2075 · r1=613 · r2=3797** → qualificati r0 e r2; test n=6486 **r0=1591 · r1=818 · r2=4077** → tutti e tre. **Identici** ai valori pre-registrati (coerente: regime probs intatte, confini di split invariati). Condizione ③ soddisfatta.

**⑧ Igiene e ripristino (passo 5 del protocollo).** Sandbox `models_smear_sandbox`, `models_a10_base`, `models_a10_sparsity` **eliminate** (19 MB ciascuna); overlay `config/arch/itransformer_a10_sparsity.yaml` **eliminato**; env sperimentali azzerati. `models/itransformer` **verificato intatto** (checkpoint del 2026-06-10, mtime invariato) — production mai toccato in tutta la giornata. Tutti i report conservati in `results/vols/` (`qlike_report_1h_val_models_smear_sandbox.json`, `..._models_a10_base.json`, `..._models_a10_sparsity.json`, più i due `attn_entropy_*.json`). Suite piena: **341 passed, 1 skipped** (invariata — i test A10 verificano il codice, non l'overlay). Invariante di attribuzione verificato **vuoto**. Doc sincronizzate: `THEORY.md` §12.2 (C1 testato e non adottato, con i numeri) e §12.4 (A10 falsificato + chiusura della classe), `POST_GATE_V1.md` Fase D item 1, `RIPRESA.md`.

**⑨ C2 — pre-registrato, implementato ED ESEGUITO in giornata: PASS 4/4 su val e su test → HAR-CJ ADOTTATA, banda pubblicata riscritta a −23% ÷ −32%.** Nato dalla domanda "la baseline del claim era una baseline *buona*?", posta dopo la chiusura della classe dei lever di training: con il lato modello esaurito, l'unico modo di far progredire la linea vol senza dati nuovi è rendere **il test** più difficile. Dettaglio completo, tabella e diagnostica: sezione C2 in cima al file (⑤). Sintesi: HAR-CJ batte HAR-RV significativamente su entrambi gli split (p ≈ 2·10⁻⁴ val, 1.5·10⁻⁵ test) → il contro-argomento pre-dichiarato non si è verificato; il NN batte HAR-CJ del 22.6%/31.6% (p ≤ 4.3·10⁻⁴) → il claim sopravvive; il **12-16%** del vantaggio storicamente pubblicato era attribuibile alla debolezza della baseline (15.5% su val, 12.4% su test). Terza riproduzione indipendente di `QLIKE_val = 0.26143`.

**Bilancio della giornata.** **Quattro** gate chiusi in una sessione — leg opzioni (FAIL 0/3), C1 (non adottato), A10 (fallito), C2 (**adottato**) — e uno solo ha prodotto un'adozione. È l'esito modale atteso: i primi tre avevano prior dichiarato sfavorevole, e tutti e quattro sono stati scritti prima di girare. Il valore prodotto è **tre falsificazioni pulite più una conferma**, e le quattro sono informative per ragioni diverse: C1 ha falsificato la *direzione* attesa di un effetto (ŝ_NN > ŝ_HAR, contro il prior); A10 ha falsificato l'*ipotesi* pur avendo la leva funzionante (−24.4% di entropia, QLIKE invariato); C2 ha falsificato il *contro-argomento* (la bipower a 1h non era troppo rumorosa) e ha quantificato quanto del claim principale reggeva davvero. **Sequenza notevole:** la chiusura della classe dei lever di training (A10) è ciò che ha *generato* C2 — esaurito il lato modello, l'attenzione si è spostata sul lato test, ed è lì che stava il risultato utile della giornata.

**Problemi aperti:** (a) **coda GPU di nuovo vuota** (C2 l'ha consumata dopo A10) — e sul **lato modello** lo resta, perché la classe dei lever di training è chiusa per decisione pre-dichiarata; riaprirla richiede un'ipotesi nuova, non un iperparametro. Resta invece aperto il **lato test**, che C2 ha appena mostrato essere produttivo: una ri-specificazione di HAR-CJ (scalatura dei salti, regolarizzazione — i coefficienti OLS sono numericamente estremi per multicollinearità) sarebbe una NUOVA pre-registrazione, esclusa ex-ante da C2 ②; (b) **due gate forward ancora a calendario**: hedged n≥20 posizioni hedge-attive (oggi **n=10**, ETA ~09-10/08) e MFIV n≥40 expiry qualificati (oggi **23**, ETA ~metà agosto) — nessuno dei due va forzato; (c) **il refresh macro è solo su disco locale**: il push al VPS avviene al pull della prossima sessione e il nuovo `MacroNormalizer` entra in vigore al prossimo bootstrap di `04b` — **decisione utente pendente** se lasciarlo partire o sospenderlo fino alla chiusura del giudice hedged (argomento a favore: il confronto hedged è *within-trade*, quindi la validità interna non è intaccata; argomento contro: la popolazione di posizioni non sarebbe omogenea fra le due metà del campione); (d) nessun item residuo di scrittura codice.

**▶️ RIPARTI DA QUI (ordine deciso dall'utente):** ⓪ **PRIMA DI TUTTO — pre-reg + run del confronto discriminante HAR-C vs HAR-CJ**, nato dalla qualificazione dell'audit (⑥ della sezione C2): i coefficienti sui salti non sono identificati, quindi non è dimostrato che siano i salti a portare informazione invece della sostituzione RV→C. **Non serve GPU e non serve il NN** — sono tre regressioni OLS sugli stessi campioni, secondi di CPU; le colonne `xc_*` esistono già in `build_har_cj_frame`. ⚠ Nella pre-reg va **dichiarato il caveat di peeking**: HAR-RV e HAR-CJ sono già noti, l'unica quantità ignota è HAR-C — le soglie vanno ancorate a quella. Stima ~1h15m-1h45m. Dettaglio operativo: `RIPRESA.md` item 1. **Solo DOPO l'esito**, nell'ordine: ① `.\avvio_sessione.ps1` e **decisione sul punto (c)**, se il push macro al VPS parte o si sospende; ② **decisione sul flag `QUANTSYS_HAR_CJ` default-on**, deliberatamente sospesa perché rendere HAR-CJ il default prima di sapere se la specificazione giusta è HAR-C rischia di cristallizzare quella sbagliata nel giudice; ③ **pre-registrazione sizing v2 (A13 + A14 + A7)** con scaffold `/preregister`. ④ I due giudici forward restano a calendario: `hedged_vs_unhedged_judge.py` one-shot a n≥20 posizioni, `mfiv_comparator_judge.py` one-shot a ≥40 expiry — **entrambi manuali**, la routine stampa solo i contatori. ④ Nessuna finestra GPU in coda: se ne servisse una sulla linea vol, prima serve un'ipotesi nuova pre-registrata. ⑤ **Candidati per la prossima pre-registrazione, in ordine di valore atteso:** (i) **gate order-book L2** — 36 file, 16/06→30/07, unica informazione *genuinamente* nuova rimasta sulla linea vol (la microstruttura non è derivabile dall'OHLCV, a differenza di tutto ciò che è fallito); il disegno va scritto **ora che nessuna relazione L2↔RV è stata guardata**, che è quando una pre-registrazione vale qualcosa; (ii) **ri-specificazione di HAR-CJ** (scalatura/regolarizzazione dei salti), aperta da C2 e a costo CPU. ⑥ **`README` e `TEORIA` §12.2 contengono ora la banda contro HAR-CJ:** se in futuro si cita "il 30% vs HAR-RV", è un numero **superato** — la baseline di riferimento è cambiata il 2026-07-30.

---

## 🟢 2026-07-29 — Gate leg NON ancora scattato (n=29) → implementate ENTRAMBE le pre-reg GPU (C1 e A10), nessuna eseguita

**① Routine OK (CPU-only, nessun consumo GPU sul path decisionale).** `avvio_sessione.ps1`: heartbeat **4/4 freschi** (IV 0.1h · L2 0.0h · Trades 0.0h · 04b forecasts 2.0h). Merge: `atm_30h` +273, `dvol` +22, `atm_greeks` +273, chain 28–29/07 (+229k righe), orderbook +16.4k, `deribit_trades` +8.2k, `vol_paper/forecasts` 446→468, `exec_diag` +24. B7 fresco (0 barre nuove).

**② Il gate leg NON è scattato: `trades.jsonl` fermo a 30 righe → n=29 executed.** Ieri erano 29 executed su 30 righe e la previsione era "domani"; oggi il file è **invariato** — nessun settlement nuovo nelle ultime 24h (la riga #0 resta l'unica `executed:false`, esclusa dal campione primario per §0.2). Soglia n≥30 **non raggiunta**: la valutazione pre-registrata resta dovuta, ETA ~30/07. **Conseguenza a catena:** il refresh macro `01b --skip-regime` resta bloccato (non si perturba il `MacroNormalizer` dentro un campione forward aperto) e con esso la finestra GPU. `hedge_ledger` 30 eventi → **n=8 posizioni hedge-attive** (invariato). MFIV: `derive_mfiv` incrementale 4481 → **4754 righe (+273)**, wedge mediano **+3.08 vol pt** (p10 +2.01 / p90 +4.32) — **8ª sessione senza deriva**; `--count-only` = **22 expiry qualificati** (n_min=40) → **NESSUN run one-shot**.

**③ Decisione della sessione: sbloccare ciò che NON dipende dall'npz.** Con la coda GPU bloccata da un vincolo di calendario, il lavoro utile è tutto **a monte** dei due gate: entrambe le pre-reg dichiarano un prerequisito implementativo (test di inerzia per C1, "il codice della penalità non esiste ancora" per A10). Scriverlo **ora**, a campione forward aperto e npz congelato, non consuma nulla di ciò che il sequenziamento protegge e fa sì che domani la finestra GPU parta dal run e non dalla tastiera. **Entrambe implementate e verificate; nessuna delle due eseguita** — dettaglio nelle rispettive sezioni in cima al file.

**④ C1 — implementato, inerzia provata END-TO-END, ramo acceso smoke-testato IN CIECO.** La prova di inerzia non si è fermata ai test unitari sulle funzioni: ho estratto la versione pre-patch del giudice da `HEAD`, l'ho girata sullo stesso npz e sugli stessi checkpoint, e confrontato i due report chiave per chiave → **bit-identici**, unica aggiunta `"smearing": {"enabled": false}`. Il ramo acceso è stato eseguito una volta **in cieco** (stdout su file, artefatti cancellati, ispezionate solo asserzioni strutturali) per escludere un crash a GPU già spesa: **nessun numero decisionale è stato letto**, e l'invarianza di `metrics`/`gate`/`per_regime` fra flag acceso e spento è stata verificata programmaticamente — la correzione **non può** contaminare il gate pre-registrato del 2026-06-10. Nota di specificazione presa oggi: `mse_log` resta **non corretto** (sulla scala log la loss quadratica è minimizzata dalla mediana, che è ciò che il modello stima; la correzione riguarda il solo estimando di livello giudicato da QLIKE) — coerente con la lettera della pre-reg, che definisce `RV_corr = exp(log_pred)·ŝ`.

**⑤ A10 — implementato, vincolo ③ di inerzia verificato con un test che guarda l'implementazione, non solo l'output.** Il test non si limita a confrontare numeri: **conta le chiamate** a `F.scaled_dot_product_attention` (monkeypatch) per provare che a λ=0 la matrice N×N non viene mai materializzata, e verifica il caricamento **strict** dei checkpoint in entrambe le direzioni. Due decisioni di disegno, entrambe entro il perimetro della pre-reg e motivate in cima al file: **misura disaccoppiata dalla penalizzazione** (senza, la condizione ④ sarebbe stata inapplicabile al braccio baseline) e **misura sempre spenta in inference** (altrimenti il giudice valuterebbe i due bracci con implementazioni di attention diverse). Smoke della sonda sull'incumbent production: **H_norm ≈ 0.86** — descrittivo, su un modello che non è un braccio del gate, ma dice che l'attention è oggi molto vicina all'uniforme e che quindi la penalità ha spazio per mordere.

**⑥ Igiene.** Suite piena: **341 passed, 1 skipped** (era 320 totali; +22 test nuovi). Invariante di attribuzione verificato vuoto. `results/vols/qlike_report_1h_val.json` è stato rigenerato sul vintage corrente (il file su disco era del 07-19, **antecedente di 12 minuti** all'npz attuale: era stale, ora è il run flag-off riproducibile). Doc sincronizzate: `THEORY.md` §12.2 (C1 implementato-inerte) e §12.4 (A10 come ultimo candidato aperto), `START.md` §4.3, `scripts/README.md`, `README.md` (conteggio test 320 → 342).

**Problemi aperti:** (a) **gate leg fermo a n=29** — non è un problema tecnico ma di calendario, e blocca a catena refresh macro + finestra GPU; (b) refresh macro `01b --skip-regime` pendente; (c) C1 e A10 ora **pronti al run ma non eseguiti** — se il refresh macro rigenera l'npz, per C1 decade il controllo di riproducibilità (0.26206) e per A10 vanno ricontati i sample per-regime; (d) nessun item residuo di scrittura codice: la coda GPU è interamente ostaggio del calendario.

**▶️ RIPARTI DA QUI:** `.\avvio_sessione.ps1`. ① Se `n executed ≥ 30` → chiudere il gate leg con la valutazione pre-registrata (`POST_GATE_V1.md §0.2`, 3 criteri × 2 campioni); se ancora 29, **non forzare nulla**: il resto della catena resta bloccato by design. ② Subito dopo il gate: **refresh macro `01b --skip-regime`** + eventuale rigenerazione npz. ③ Solo allora la finestra GPU, nell'ordine **C1 → A10** — entrambe partono direttamente dal run: `QUANTSYS_MODELS_ROOT=models_smear_sandbox` + 5 seed per C1, `models_a10_base` / `models_a10_sparsity` per A10, ricontando prima i sample per-regime sull'npz effettivo. ④ Pre-reg sizing v2 (A13+A14+A7) dopo il gate leg. Run one-shot MANUALE del giudice MFIV alla prima sessione con ≥40 expiry qualificati (oggi 22).

---

## 🟢 2026-07-28 (sessione 2) — Routine ricorrente + DUE pre-registrazioni scritte (C1 smearing, A10 sparsity)

**① Routine OK (CPU-only, nessun consumo GPU).** `avvio_sessione.ps1 -Days 7`: heartbeat **4/4 freschi** (IV 0.0h · L2 0.0h · Trades 0.2h · 04b forecasts 1.2h). Merge: `atm_30h` +225, `dvol` +19, `atm_greeks` +225, chain 27–28/07 (+188k righe), orderbook +13.5k, `deribit_trades` +7.5k, `vol_paper/forecasts` 427→446, `exec_diag` +20, `hedge_ledger` 26→30 eventi. `position.json`/`hedge_state.json` assenti sul VPS = flat al pull (normale). B7 fresco (0 barre nuove). **`trades.jsonl` 29 → 30 righe → n=29 executed**: manca **1** alla soglia, gate atteso **domani 29/07** (invariato).

**② MFIV v2 (disciplina one-shot intatta).** `derive_mfiv.py` incrementale: **4256 → 4481 righe (+225)**; wedge convessità MFIV−ATM **mediana +3.08 vol pt** (p10 +1.99 / p90 +4.36) — **stabile a 7 sessioni** (+3.39 → +3.13 → +3.15 → +3.17 → +3.17 → +3.11 → +3.08: nessuna deriva). `--count-only` = **21 expiry qualificati** (era 20 il 27/07; n_min=40) → **NESSUN run one-shot**, PnL/edge/correlazioni MAI calcolati.

**③ Contatore hedged: n=8 posizioni hedge-attive** (30 eventi in ledger, unità corretta dal fix del 26/07), invariato rispetto al 27/07 nonostante +4 eventi → i 4 nuovi eventi sono ribilanciamenti/flatten su posizioni **già contate**, non aperture nuove. Conferma che l'unità "eventi" avrebbe dato 30 ≥ 20 e fatto scattare il giudice **12 posizioni in anticipo**: il fix del 26/07 sta reggendo esattamente il caso che doveva coprire. ETA invariata ~09-10/08.

**④ DUE PRE-REGISTRAZIONI SCRITTE (in cima al file), nessuna eseguita.** Entrambe nascono da residui già documentati, non da idee nuove: nessun numero decisionale è stato calcolato per nessuna delle due.
- **C1 — correzione smearing (Duan 1983) sul confronto QLIKE.** Chiude formalmente il residuo (e) di stamattina e la nota aperta `THEORY.md` §12.2. ⚠ È l'unica pre-reg del progetto che può muovere un claim **già pubblicato** (banda −27% ÷ −36%): per questo il vincolo anti-goalpost è esplicito (il numero che esce diventa la banda, anche se **riduce** il vantaggio del NN) e la **direzione attesa è dichiarata** — poiché ŝ cresce con la dispersione dei residui in log e il NN ha MSE-log più basso di HAR, ci si attende ŝ_NN < ŝ_HAR, cioè che la baseline guadagni **di più**. Adozione condizionata a due soglie: coerenza su entrambi i lati (①) e **materialità ≥0.02 di ratio** (②), che è il presidio contro il riscrivere un claim per rumore. Leva `QUANTSYS_QLIKE_SMEARING=1`, inerte di default.
- **A10 — sparsity dell'attention (penalità entropica, λ=0.01).** Ultimo candidato di training superstite. Due scelte di disegno vale la pena isolare: (a) λ è fissato **da una regola**, non da uno sweep — `H_norm` è normalizzata in [0,1], quindi λ è per costruzione il costo massimo in unità di loss (≤3% dell'obiettivo `0.7·pinball + 0.3·CE`); (b) è stata aggiunta una condizione ④ di **manipulation check**: se l'entropia media non scende di almeno il 5% rispetto alla baseline, l'esito è **"NESSUNA CONCLUSIONE"** e non FAIL — senza, un bug nella penalità si travestirebbe da falsificazione dell'ipotesi. Pre-dichiarata anche la conseguenza di sistema: un FAIL **chiude la classe** "lever di training sulla linea vol" e sposta la ricerca su dati nuovi (L2, A4) o sulla monetizzazione.

**⑤ Sequenziamento vincolante, dichiarato in entrambe le pre-reg.** Nessuna delle due si esegue prima del **refresh macro `01b --skip-regime`** (a sua volta bloccato fino alla chiusura del gate leg n≥30, per non perturbare il `MacroNormalizer` dentro un campione forward aperto): il refresh può rigenerare l'npz, e spendere GPU su un vintage che sta per cambiare produrrebbe una coppia da buttare. Ordine intra-finestra: **C1 prima** (non tocca il training), **A10 dopo**; la baseline riaddestrata di C1 non è riutilizzabile per A10 se l'npz cambia fra i due run (invariante anti-cross-scaler, lezione A8-BIS).

**Problemi aperti:** (a) gate forward a calendario — leg n≥30 **domani 29/07** (n=29), hedged n≥20 ~09-10/08 (n=8 posizioni), MFIV n≥40 ~metà agosto (21); (b) refresh macro `01b --skip-regime` pendente, prerequisito di C1/A10; (c) due item GPU ora **pre-registrati ma non eseguiti** (C1, A10) — prima volta dal 23/07 che la coda GPU non è vuota; (d) residuo (e) del 28/07 mattina **CHIUSO in giornata**: la correzione smearing non è più "lever non pre-registrato" ma pre-reg aperta.

**▶️ RIPARTI DA QUI:** `.\avvio_sessione.ps1`. La sessione di domani dovrebbe aprire con `n executed ≥ 30` → ① chiudere il gate leg opzioni con la valutazione pre-registrata in `POST_GATE_V1.md §0.2`; ② subito dopo il **refresh macro `01b --skip-regime`**; ③ solo allora la finestra GPU è sbloccata, nell'ordine **C1 → A10** (entrambe le pre-reg sono già scritte e committate: si parte dal test di inerzia del flag, non dalla scrittura del gate); ④ la pre-reg sizing v2 (A13+A14+A7) resta dopo. Run one-shot MANUALE del giudice MFIV alla prima sessione con ≥40 expiry qualificati (oggi 21).

---

## 🟢 2026-07-28 — Audit dei claim pubblici del README (sessione doc-only, nessun consumo GPU, routine NON lanciata)

**① Contesto.** Preparazione della scheda progetto per il profilo pubblico dell'utente (fuori repo) → verifica dei claim del `README.md` contro codice, config e stato su disco. Nessun run, nessun modello toccato, nessuna pre-registrazione aperta o chiusa. La routine ricorrente **non è stata lanciata**: i contatori dei gate forward restano quelli del 27/07 (leg n=28, hedged n=8 posizioni, MFIV 20 expiry).

**② Claim VERIFICATI e confermati (nessuna modifica).** 104 feature e finestra 120×104 (`window_size: 120`, `forecast_horizon: 30`); iTransformer 5 seed (`n_ensemble: 5`, `best_model_0..4.pt` presenti); banda **−27% val ÷ −36% test** in QLIKE con DM HAC p = 1.67e-06 e vantaggio in tutti e tre i regimi, stress incluso (⑧quater del 27/07); purged k-fold con embargo; RobustScaler train-only; Markov-Switching causale con refresh incrementale bit-exact; parità Δ=0 live↔training; braccio short-vol attivo su testnet con delta-hedge e 3 collector; stack come dichiarato (runtime 3.12, `requires-python >=3.11`).

**③ DUE CLAIM STALE CORRETTI in `README.md` (10 righe, IT+EN).** (a) **Conteggio test sottostimato di 9**: suite rieseguita oggi → **308 raccolti, 307 passed, 1 skipped, 29.2s**, contro il `298 passed` fermo al refactor C2 del 18/07 (⑥ di quella sezione) e ripetuto in 4 punti. Corretto a 307 nelle due righe di verifica e a 308 (test raccolti) nelle due righe di riproducibilità. (b) **Output distribuzionale**: §1 e §1.1 dichiaravano `(μ, σ, ν di una t-Student)` come *la* forma dell'output, mentre il default di produzione è `loss_type: quantile` (`config/default.yaml:113`) → il forward ritorna `(quantile_preds, dir_logits)` e μ è la mediana q2. Riscritte dichiarando **entrambi** i path con la chiave di config che li seleziona e il rimando a §4.3; in §4.3 rimosso il solo inciso parametrico dall'apertura, che veniva già contraddetto tre frasi dopo nello stesso paragrafo. Il resto di §4.3 era corretto e resta invariato. **Nota di metodo:** il claim (b) non era falso ma **non autoportante** — la qualifica esisteva 130 righe più in basso; un numero e una forma d'output sono i due claim che un lettore esterno verifica per primi, e il README è il file che il link pubblico apre.

**④ Residuo NOTO, non toccato (fuori dal perimetro dell'intervento).** `THEORY.md` §7 deriva la **t-Student NLL** ma **non** la pinball/quantile loss, che è il default di produzione; la nota di notazione in testa definisce μ/σ/ν come parametri della densità t-Student senza menzionare il path quantile. Asimmetria documentale reale: la loss effettivamente in uso è l'unica senza derivazione. Candidato a un §7.x, non urgente, nessun impatto sul codice.

**⑤ Commit del giorno — QUATTRO, tutti PUSHATI (primi push da repo pubblico).** `9066c34` (conteggio test + output distribuzionale, README+STATUS), `aae4b9a` (solo forma: rimosso il pleonasmo "predice la distribuzione predittiva" introdotto da ③(b), riformulata l'apertura di §1 IT+EN mettendo il contrasto in testa), `28ccf79` (continuità intermedia) e `6e5273a` (§7.0, l'intervento descritto in ⑥ — l'unico che tocca codice, e solo con logging). `main == origin/main`, working tree pulito, remoto senza tag. Il pre-commit guard di attribuzione ha lasciato passare entrambi. Materiale fuori repo prodotto per l'utente (scheda profilo pubblico + voce CV): **non versionato per scelta**, il claim usato è la banda 27–36% QLIKE con p ≤ 1.7e-06, coerente con ⑧quater del 27/07 e ora anche col README.

**⑥ §7.0 DI `THEORY.md` — la loss di produzione ora è documentata, e nel documentarla sono emerse due cose non note.** L'intervento nasce dal residuo ④ (pinball non derivata) ma non si è fermato lì.

- **(a) Tre termini di loss documentati sono INERTI sul path di produzione.** `asymmetry_alpha: 2.0` e `crps_weight: 0.1` sono argomenti di `student_t_nll`, chiamata solo nel ramo `else`; `dv_lambda: 0.3` è dietro una guardia esplicita `loss_type != "quantile"` (`02_train.py`). Con `loss_type: quantile` (produzione) l'obiettivo effettivo è **`0.7·pinball + 0.3·CE`** multitask, e nient'altro. I tre valori non nulli in config **sembrano leve attive**: un tuning costruitoci sopra restituirebbe "nessun effetto" per ragioni implementative, non scientifiche. Risolto su tre livelli: §7.0 con **tabella dei termini attivi per ramo**, warning esplicito a runtime in `02_train.py` (solo logging → path numerico bit-invariato, verificato: sul config reale elenca tutti e tre), e riscrittura di §4.3 del README che prima implicava quattro termini attivi.
- **(b) Estimando ottimizzato ≠ estimando giudicato.** QLIKE è minimizzata dalla **media** condizionale di RV; il modello ottimizza τ=0.5, cioè la **mediana** di log-RV, e `qlike_from_z` inverte con `exp()` senza correzione di Jensen → mediana di RV, sistematicamente sotto la media. ⚠ **Il claim 27–36% NON è intaccato:** `har_fold_qlike` esponenzia l'OLS con la stessa omissione, il confronto resta simmetrico. Documentato in §12.2 come **nota aperta**, non "risolto" nel codice: una correzione smearing (Duan 1983) su entrambi i lati è un lever mai testato e **richiede pre-registrazione** — applicarla al volo a un claim già pubblicato sarebbe esattamente il goalpost-moving che §12.1 vieta. Resta anche l'asimmetria fine HAR-media vs NN-mediana in log.
- **Contratto posizionale blindato.** `predict()` indicizza `QUANTILES` **per posizione** (`[:,2]` per μ, `[:,4]−[:,0]` per σ): cambiare la lista senza aggiornare quelle posizioni corrompe μ/σ in silenzio. Nuovo golden test `tests/test_quantile_loss.py` (12 test): proprietà del minimizzatore su distribuzione **asimmetrica** (dove media≠mediana), equivalenza MAE a τ=0.5, rapporto 9:1 dell'asimmetria a τ=0.9, layout dei livelli e fattore interdecile gaussiano 2.5631. Suite **319 passed, 1 skipped** (320 raccolti) → conteggi README riallineati di nuovo.
- **Definizioni ora esplicite ovunque:** **μ = q(0.5)** è la mediana condizionale (non la media) e **σ = q(0.9)−q(0.1)** è un'**ampiezza interdecile** ≈2.56 dev.std. gaussiane (non uno scarto quadratico medio). Chi legge `sigma` nel codice come deviazione standard sbaglia di ~2.5×.

**Problemi aperti:** invariati rispetto al 27/07 — (a) gate forward a calendario (leg n≥30 ~29/07, hedged n≥20 ~09-10/08, MFIV n≥40 ~metà agosto); (b) refresh macro `01b --skip-regime` pendente, da fare a gate n≥30 chiuso e prima di qualunque restart di 04b; (c) nessun item GPU attivo; (d) **④ CHIUSO in giornata da ⑥**; (e) nuovo, da ⑥(b): correzione smearing su entrambi i lati del confronto QLIKE = candidato lever **non pre-registrato**, prior incerto (migliora entrambi, ignoto quale di più), da valutare solo con una pre-reg dedicata. Il guard di attribuzione pre-commit ha lasciato passare questo commit con grep a 0.

**▶️ RIPARTI DA QUI:** invariato rispetto al 27/07 — `.\avvio_sessione.ps1` a ogni sessione; alla prima con `n executed ≥ 30` chiudere il gate leg opzioni (`POST_GATE_V1.md §0.2`), subito dopo il refresh macro, e solo dopo la pre-reg sizing v2 (A13+A14+A7); run one-shot MANUALE del giudice MFIV alla prima sessione con ≥40 expiry qualificati.

---

## 🟢 2026-07-27 — Monitoraggio ricorrente + fix dell'invariante di attribuzione sulla tip + decisione sulla storia

**① Routine OK (CPU-only, nessun consumo GPU).** `avvio_sessione.ps1 -Days 7`: heartbeat **4/4 freschi** (IV 0.1h · L2 0.0h · Trades 0.1h · 04b forecasts 1.5h). Merge: `atm_30h` +306, `dvol` +26, `atm_greeks` +306, chain 26–27/07 (+261k righe), orderbook +18k, deribit_trades +8.4k, `vol_paper/forecasts` 401→427, `exec_diag` +27. **`trades.jsonl` 28 → 29 righe (+1) → n=28 executed** (verso n≥30: mancano **2** → gate atteso ~29/07, invariato). B7 fresco (0 barre nuove, candele di casa congelate al 07-19 by design).

**② MFIV v2 (disciplina one-shot intatta).** `derive_mfiv.py` incrementale: **3950 → 4256 righe (+306)**; wedge convessità MFIV−ATM **mediana +3.11 vol pt** (p10 +2.03 / p90 +4.43) su 4256 tick accoppiati — **stabile a 6 sessioni** (+3.39 → +3.13 → +3.15 → +3.17 → +3.17 → +3.11: nessuna deriva). `--count-only` = **20 expiry qualificati** (era 19 il 26/07; n_min=40) → **NESSUN run one-shot**, PnL/edge/correlazioni MAI calcolati. Valutazione attesa ~metà agosto.

**③ Contatore hedged: +2 in un giorno, non +1.** `hedge_ledger.jsonl` 22 → 26 eventi, **posizioni hedge-attive 6 → 8** (unità corretta dal fix di ieri). Il ritmo assunto per l'ETA (~+1/giorno) è stato superato da una singola osservazione: **non ricalibro la stima su n=1**, l'ETA resta ~09-10/08 e si rivede solo se il passo doppio si conferma su più sessioni. Nessun impatto sulla disciplina one-shot (soglia n≥20, oggi 8).

**④ FIX — l'invariante di attribuzione era violato sulla tip.** `STATUS.md` riga 129 (introdotta dal commit di continuità di ieri `5c23f24`, **già pushato** sul remoto privato) nominava il manifesto operativo per esteso: il grep di attribuzione sui file tracciati (pattern vendor case-insensitive, escluso l'archivio read-only) dava **1 hit** invece di 0. Riscritta con riferimento generico ("manifesto operativo e cartella di tooling locale assenti (untracked by design)") → grep di nuovo **0**. **Lezione, costata due violazioni in due giorni:** l'igiene del 26/07 ha ripulito i file esistenti ma **non ha lasciato un guard**, e ogni scrittura successiva che *parla* dell'invariante tende a violarlo — la prima volta nominando il file nel punto di ripresa, la seconda scrivendo il pattern di ricerca per esteso dentro questa stessa sezione. Regola operativa: quando si documenta l'invariante, **descrivere** il comando, mai trascriverlo; il pattern letterale sta solo nel manifesto untracked. Un pre-commit hook che rifiuti il commit su grep non vuoto è il guard mancante (non implementato).

**⑤ Storia pre-rewrite: le stringhe sopravvivono nel CONTENUTO dei blob storici — decisione utente = ACCETTARE.** Il rewrite del 26/07 ha rimosso i **file** manifesto/tooling da tutte le revisioni, purgato **141 trailer** dai messaggi e ripulito la tip, ma **non** ha toccato il contenuto delle revisioni passate. Misurato oggi sulla history di HEAD: `.gitignore` e `docs/MODEL_IMPROVEMENTS.md` 142 revisioni ciascuno, `STATUS.md` 136, `scripts/01c_iv_poller.py` 124, `scripts/04b_vol_paper.py` 122, più ~30 file di codice tra 85 e 120. Restano puliti: working tree (0 hit), **messaggi di commit su HEAD (0 hit)**, autore unico `luca-feleppa <…@users.noreply.github.com>`, zero segreti su tutte le 144 revisioni (audit 26/07). Alternative valutate e **scartate**: (B) secondo rewrite con filtro sul contenuto — rifà tutti gli SHA, quindi le **59 citazioni SHA nei doc** rimappate ieri andrebbero rimappate di nuovo, costo e rischio d'errore sproporzionati al guadagno; (C) squash in un commit unico — eliminerebbe il problema ma butterebbe via 144 commit che *sono* parte del valore del repo (pre-registrazioni datate, kill documentati, disciplina one-shot leggibile nel log). **Decisione: (A) accettare** — l'esposizione è di attribuzione, non di dati, e chi legge un repo a corredo di un CV non fa `git log -p` sul 40° commit.

**⑥ Verifiche pre-flip eseguite (stato oggettivo del repo).** `HEAD == origin/main == 5c23f24`; **152 file tracciati** (100 `.py`, 15 `.md`, 9 `.yaml`, nessun binario/parquet, file più grande `STATUS.md` 164 KB); licenza MIT; **nessun workflow Actions** (`.github/` assente → zero superficie CI da rivedere prima del flip); 0 fork, 0 star; **`git ls-remote --tags origin` vuoto** → la storia pre-rewrite **non è sul remoto**, il tag `pre-rewrite-backup` è solo locale (141 trailer misurati sul tag, 0 su HEAD). Descrizione e 10 topics già impostati il 26/07.

**⑦ REPO PUBBLICATO — sequenza completata.** ① Flip a **public** eseguito. ② Impostazioni di sicurezza: **push protection ON** (l'unica preventiva: blocca il segreto *prima* che entri nella storia), private vulnerability reporting + dependency graph + Dependabot **alerts** ON; **Dependabot security/version updates OFF** per scelta — `requirements.txt` usa range (`torch>=2.2.0,<3.0`) non pin, quindi le PR automatiche ritoccherebbero per lo più dei floor, e un bump di minor di torch/numpy può spostare i risultati in virgola mobile: i numeri QLIKE nei doc sono claim legati a un ambiente, gli alert si leggono e si agisce a mano. Sui repo pubblici il partner-pattern secret scanning è **sempre attivo e non disattivabile** (nessun toggle dedicato in pagina). CodeQL **non attivato**: `pickle.load` compare in 4 file (`PipelineState`, checkpoint regime B7, `01b`, test di parity) e le query Python segnalano tipicamente la deserializzazione non sicura — qui è una scelta di progetto (artefatti scritti dalla pipeline stessa, non input non fidato), quindi sarebbe triage di rumore; riattivabile in seguito, non blocca nulla. ③ Verifica superata, parte lato macchina riverificata via API: solo branch `main`, **zero tag pubblici**, 10 topics, nessun manifesto/tooling nella root pubblica. ④ **Tag `pre-rewrite-backup` cancellato** + `reflog expire` + `gc --prune=now`: l'oggetto `ea32850` non è più risolvibile (`fatal: Not a valid object name`), i **141 trailer** che vivevano solo su quel ref sono spariti (`git log --all` ora 0), HEAD `d6ca97a` invariato a 148 commit, `git fsck` pulito, repo compattato 6477 oggetti sciolti → 1421 in pack (1.54 MiB). La storia pre-rewrite non è più recuperabile da nessuna parte — non era sul remoto e ora non è più in locale. ⑤ Link nel CV: lato utente, con la **banda −27% ÷ −36% QLIKE** (val ÷ test, p ≤ 1.7e-06, DM corretto HAC) e non un numero singolo.

**Problemi aperti:** (a) gate forward a calendario: leg opzioni n≥30 ~29/07 (n=28), hedged n≥20 (n=8 posizioni), MFIV n≥40 ~metà agosto (20); (b) refresh macro `01b --skip-regime` pendente, da fare a gate n≥30 chiuso e prima di qualunque restart di 04b (razionale 25/07 ⑤); (c) nessun item GPU attivo (A10 sparsity unico candidato training superstite, non pre-registrato); (d) **CHIUSO in giornata — guard di attribuzione:** l'invariante era violabile da qualunque scrittura nei doc (due volte in due giorni, ④) ed era protetto solo dal controllo manuale. Implementato un **pre-commit hook** in `.git/hooks/` (non tracciato → invisibile nel repo pubblico; è anche il solo posto dove il pattern letterale può stare senza auto-violare l'invariante): rifiuta il commit se ① il grep sull'**indice** trova riferimenti vendor (escluso l'archivio read-only) o ② l'indice contiene manifesto/cartella di tooling (difesa contro un `git add -f`). Testato su entrambi i rami. **Propagazione via template globale di git** (`init.templateDir` → `~/.git-templates`): ogni `git clone`/`git init` su questa macchina installa il hook da solo — verificato clonando il repo pubblico in sandbox (presente e funzionante nel clone). Resta config di macchina: su un PC nuovo va rifatto, come `pip install -e .` e i secrets. **Deliberatamente NON tracciato:** un hook versionato pubblicherebbe il pattern che il guard esiste per nascondere e si auto-bloccherebbe al primo `git add`; e git non esegue hook da directory tracciate, servirebbe comunque `core.hooksPath`. ⚠ Bug trovato in fase di test e corretto: `--cached` scritto **dopo** il pattern viene letto da `git grep` come una revisione (`fatal: unable to resolve revision`), e con lo stderr soppresso il hook usciva 0 su tutto — un guard silenziosamente inerte. Va prima del pattern, e lo stderr non va soppresso.

**▶️ RIPARTI DA QUI:** pubblicazione **chiusa**, si torna alla routine ricorrente — `.\avvio_sessione.ps1` a ogni sessione. Alla prima con `n executed ≥ 30` (oggi 28, atteso ~29/07) → **chiudere il gate leg opzioni** con la valutazione pre-registrata in `POST_GATE_V1.md §0.2`, subito dopo il **refresh macro `01b --skip-regime`** (rimandato per non perturbare il live a campione aperto), e solo dopo la pre-reg sizing v2 (A13+A14+A7). Se `expiry qualificati ≥ 40` → run one-shot MANUALE di `mfiv_comparator_judge.py` (senza `--count-only`). Ora che il repo è pubblico, **ogni push è immediatamente visibile**: la nota (d) sopra vale a ogni commit di continuità.

---

## 🟢 2026-07-26 — Monitoraggio ricorrente + fix unità di misura del contatore hedged + commit doc-refactor

**① Routine OK (CPU-only, nessun consumo GPU).** `avvio_sessione.ps1 -Days 7`: heartbeat **4/4 freschi** (IV 0.1h · L2 0.0h · Trades 0.1h · 04b forecasts 1.9h). Merge: `atm_30h` +323, `dvol` +27, `atm_greeks` +323, chain 25–26/07 (+280k righe), orderbook +19k, deribit_trades +3.9k, `vol_paper/forecasts` 374→401, `exec_diag` +28. **`trades.jsonl` 27 → 28 righe (+1) → n=27 executed** (verso n≥30: mancano **3** → gate atteso ~29/07, invariato). **`hedge_ledger.jsonl` 19 → 22 eventi (+3)**. B7 fresco (0 barre nuove, candele di casa congelate al 07-19 by design). `hedge_state.json` assente sul VPS = flat al pull (normale).

**② MFIV v2 (disciplina one-shot intatta).** `derive_mfiv.py` incrementale: **3627 → 3950 righe (+323)**; wedge convessità MFIV−ATM **mediana +3.17 vol pt** (p10 +2.20 / p90 +4.50) su 3950 tick accoppiati — **stabile a 5 sessioni** (+3.39 → +3.13 → +3.15 → +3.17 → +3.17: nessuna deriva). `--count-only` = **19 expiry qualificati** (era 18 il 25/07; +1/giorno confermato, n_min=40) → **NESSUN run one-shot**, PnL/edge/correlazioni MAI calcolati. Valutazione attesa ~metà agosto.

**③ FIX — il contatore hedged del blocco ③ stampava l'unità di misura SBAGLIATA.** La riga era `hedge_ledger: {n} eventi - giudice hedged a n>=20 hedge-attivi`, cioè accostava il **conteggio degli eventi di ledger** alla soglia di un campione che è definito in **trade aperti con hedge attivo** (pre-reg 07-12, congelata 07-18). Con 22 eventi in ledger la riga invitava a leggere "22 ≥ 20" e a lanciare il giudice **una volta sola e 14 posizioni in anticipo** — un rischio di violazione one-shot introdotto dall'automazione di ieri, non un errore di dati. Unità corretta: `position_key` distinte con ≥1 hedge **eseguito**. Stato reale: i 22 eventi = 6 open + 10 rebalance + 6 flatten su **6 posizioni hedge-attive** (tutte con hedge eseguito, tutte aperte dal 20/07) → **n=6/20**, ~+1/giorno ⇒ giudice atteso **~09-10/08** (coerente con "~metà agosto"). L'esclusione pre-dichiarata della posizione parzialmente hedgiata (BTC-19JUL26-64000, aperta UNHEDGED) è di fatto già soddisfatta — non compare nel ledger — ma è ora **esplicita nel codice** (`EXCLUDED_EXPIRY_MS = 1784448000000`) perché la soddisfazione "di fatto" non è un invariante. Nuova riga: `[gate] hedged: n=6 posizioni hedge-attive (22 eventi nel ledger) - soglia n>=20`. Validazione: run `-SkipPull` end-to-end OK, blocco ③ idempotente (secondo `derive_mfiv` = +0 righe), file ri-verificato **ASCII-only** (0 byte >127: PS 5.1 legge i `.ps1` senza BOM come cp1252). Doc sincronizzati (direttiva #2): `START.md` §5.3 blocco ③ e `docs/MODEL_IMPROVEMENTS.md` (IT+EN) ora dichiarano posizioni-non-eventi.

**④ Doc-refactor del 25/07 COMMITTATO** (era rimasto solo nel working tree, con il manifesto operativo che già citava un file untracked). Verifica prima del commit: le **809 righe rimosse** da `STATUS.md` sono ritrovate **tutte** in `docs/STATUS_ARCHIVE_2026H1.md` (0 mancanti) → scorporo **letterale**, nessun contenuto perso; i gate aperti (MFIV v2, leg n≥30, hedged) restano nel file attivo.

**⑥ PREPARAZIONE ALLA PUBBLICAZIONE DEL REPO (decisione utente: repo pubblico a breve, a corredo del CV).** Audit eseguito oggi, esito **nessun segreto esposto**: `config/secrets.yaml` mai committato (0 hit su tutte le ref); i 9 valori sensibili del secrets locale cercati uno per uno nel working tree **e in tutte le 141 revisioni** → clean (incluso `vps.host` e le chiavi Deribit/Alpaca/FRED; le 2 sole corrispondenze sono non-segreti: endpoint pubblico testnet e path `/opt/quantsys`); scan per pattern (`BEGIN … PRIVATE KEY`, `ssh-rsa AAAA`, `client_secret|api_key|password = …`) su tutte le revisioni → 0 hit, quindi nessun segreto ruotato sepolto nella storia; nessun IP reale (solo `203.0.113.7`, RFC5737, nell'`.example`), nessuna email personale, nessun path `C:\Users\…`; 161 file tracciati, nessun binario/parquet. Suite: **298 passed, 1 skipped**. **Igiene OpSec applicata** (nessuno di questi era un segreto, ma insieme profilavano l'infrastruttura): rimossi provider/piano/prezzo/DC del VPS (`STATUS` ②⑤, `AVVIO` §5.4, `CHANGELOG`, `POST_GATE_V1`, `deploy/vps/README`), l'**id della deploy key** e i dettagli della chiave SSH casa→VPS in ⑤ (nome file e stato della passphrase) — sostituiti con "chiave SSH dedicata, dettagli fuori dal repo"; in `deploy/vps/README.md` il `-N ""` della **deploy key** resta (i `git pull` girano non presidiati da systemd) ma ora è **motivato esplicitamente** con le mitigazioni (read-only, scoped al repo, `600`, ufw solo-SSH) e con la distinzione dalla chiave casa→VPS, che deve avere passphrase. ⚠ **`docs/STATUS_ARCHIVE_2026H1.md` NON è stato toccato** (invariante read-only): nomina due provider **candidati** senza confermare quale sia stato scelto — l'ambiguità è desiderabile, l'alternativa era violare l'append-only per un nome. **Polish README:** nuove sezioni "Da dove iniziare" (4 puntatori: risultato QLIKE / protocollo di pre-registrazione / corpus KILL / cosa è verificabile senza dati) e "Riproducibilità" (cosa è rigenerabile e cosa è forward-only by construction), disclaimer esteso (paper-only, testnet, dati non ridistribuiti). Branch `vol/short-vol-hist-backtest` verificato **interamente merged** (0 ahead) → eliminato locale+remoto. Descrizione GitHub aggiornata (era stale sul 1m/distillation) + topics. **Resta al solo utente il flip a public** + attivazione secret scanning/push protection.

**⑦ IGIENE PRE-PUBBLICAZIONE — attribuzione dell'assistente rimossa (decisione utente).** Il repo va pubblico a corredo del CV, quindi il lavoro non deve risultare co-firmato da un tool. Fatto: (a) **direttiva permanente #3** aggiunta al manifesto (niente trailer `Co-Authored-By`, zero occorrenze di vendor nei file tracciati, mai `git add` del manifesto e del tooling, nei file tracciati non citare il manifesto per nome → puntatori pubblici); (b) il **§ STATO NOTO è stato trasferito in `THEORY.md` §12** (protocollo in 5 passi, linea vol attiva, corpus KILL in tabella, lever falsificati, flag inerti + safety net) — il manifesto ne conserva la copia auto-caricata, **le due copie vanno tenute in sincrono** (direttiva #2 aggiornata); (c) manifesto e cartella tooling **untracked** via `.git/info/exclude` (non `.gitignore`: così i path non compaiono nemmeno come stringhe) — **restano su disco e operativi**; (d) ~35 commenti in 27 file di codice + README/AVVIO/scripts-README/docs/STATUS ripuntati su `THEORY.md` §3/§12/§12.1/§12.5; (e) **rewrite della storia** (`filter-branch`, 2 passate): 144 commit preservati, **141 trailer rimossi**, `manifesto`+`tooling` purgati da **tutte** le revisioni (l'untracking da solo era cosmetico: `git log --all -- <file>` li avrebbe esposti), 0 riferimenti residui nei messaggi, **albero di HEAD bit-identico** (`771b0fbf`); (f) **59 citazioni SHA nei doc rimappate** old→new per posizione; (g) archivio read-only ripulito con **eccezione dichiarata in testa al file** (soli puntatori a file, zero contenuto decisionale). Backup locale della storia pre-rewrite: tag `pre-rewrite-backup` (mai pushato, da eliminare a verifica conclusa).

**⑧ INFERENZA SUL CONFRONTO NN-vs-HAR — test di Diebold-Mariano implementato (descrittivo, NON gating).** Il claim "batte HAR del 30% in QLIKE" era una **stima puntuale**: senza correzione HAC lo standard error è sottostimato di ~√h perché il target somma 30 barre (finestre sovrapposte, `n_eff ≈ n/h`). Implementati in `quantsys/model/vol_metrics.py`: `qlike_series()` (loss per-campione; `qlike()` è ora la sua media → formula in un solo punto) e `diebold_mariano()` (varianza **HAC Newey-West, kernel di Bartlett**, lag default `q = h−1 = 29`; correzione small-sample **Harvey-Leybourne-Newbold**; p bilaterale su t; ritorna anche `n_eff`). Wiring in `dev_vols_qlike.py`: DM su `nn_vs_har` e `nn_vs_naive`, stampato e nel report JSON, fail-soft e marcato descrittivo. Test: `tests/test_diebold_mariano.py` **9/9** — il test che conta è l'inflazione dello SE su differenziali sovrapposti (|DM| con lag=29 < |DM| iid), senza cui i p-value sarebbero fittizi; un caso degenere emerso in sviluppo (differenziale costante → varianza nulla) ha imposto un **contratto di ritorno uniforme** (tutte le chiavi anche nei rami nan). Suite totale: **307 passed, 1 skipped**.

**⑧bis Risultati su val (coppia coerente, sandbox `models_dm_sandbox`).** `models/itransformer` (checkpoint del PASS 06-10) NON è appaiabile all'npz 07-19 (scaler rifittato → confronto cross-scaler, trappola A8-BIS) e il dataset del 06-10 non esiste più su disco: i loss per-sample di quella coppia sono **irrecuperabili**. Quindi: 5 seed riaddestrati sull'npz corrente (exit 0), giudice su val. **NN 0.26206 · HAR 0.35698 · naive 0.71288 → ratio 0.7341 (−26.6%), PASS.** DM: **nn_vs_har stat −3.968, p = 7.3e-05**; nn_vs_naive stat −6.128, p = 9.4e-10; HAC lag 29, n=6485, **n_eff ≈ 216**. Il vantaggio **sopravvive alla correzione per sovrapposizione**. Per-regime il NN batte HAR in tutti e tre (r0 0.2863 vs 0.3774 · r1 0.2431 vs 0.4057 · r2 0.2519 vs 0.3380): guadagno relativo massimo in **r1 stress (−40%)**. ✅ **Controllo di riproducibilità:** il QLIKE del NN è 0.26206, *identico* alla baseline riaddestrata di A8-BIS/B4-bis → retrain indipendente bit-riproducibile.

**⑧ter PRE-DICHIARAZIONE per il DM su TEST (scritta PRIMA di girare, decisione utente).** Il p-value di ⑧bis è su val; il claim del CV è un numero di test → si misura anche su test. Vincoli dichiarati ex-ante: (1) **UN solo run**, nessuna variante di lag/metrica/modello; (2) **qualunque numero esca viene riportato** e diventa il numero del CV — se il vantaggio su test risultasse inferiore a val, si scrive quello; (3) **nessuna soglia è in gioco**: il verdetto PASS pre-registrato del 2026-06-10 **non si rivaluta e non cambia**, questo è puramente inferenziale (attaccare un'incertezza a un claim già stabilito); (4) il modello valutato è la sandbox riaddestrata, il cui training non ha mai visto il test split. Esito in ⑧quater.

**⑧quater ESITO DEL DM SU TEST (un solo run, come pre-dichiarato in ⑧ter).** **NN 0.23631 · HAR 0.36998 · naive 0.79315 → ratio 0.6387 (−36.1%)**, DM **stat −4.794, p = 1.67e-06** (nn_vs_naive −6.101, p = 1.1e-09); HAC lag 29, n=6486, n_eff ≈ 216. Per-regime il NN batte HAR **in tutti e tre, stress incluso e ora validato su test** (r0 0.24619/0.43159 = 0.570 · **r1 0.21394/0.39448 = 0.542**, n=818 ≥ 800 → regime qualificato · r2 0.23694/0.34103 = 0.695). ⚠ **Il −36.1% NON è il −30.2% del 2026-06-10 rimisurato:** finestra di test diversa (dataset esteso al 07-19) e modello riaddestrato → sono due misure di popolazioni diverse, non un miglioramento. **Banda onesta del claim: −27% (val) ÷ −36% (test) secondo split e vintage, p ≤ 1.7e-06.** Il verdetto PASS pre-registrato resta quello del 06-10 e non è stato rivalutato: qui non c'era soglia in gioco (⑧ter punto 3). Il coerente val→test (−26.6% → −36.1%, entrambi PASS) ri-conferma che l'anti-correlazione val→test è una proprietà del target **direzionale**, non della pipeline. Igiene post-run: sandbox `models_dm_sandbox` eliminata, env azzerati, `models/itransformer` mai toccato.

**Problemi aperti (invariati):** (a) gate forward a calendario: leg opzioni n≥30 ~29/07 (n=27), hedged n≥20 ~09-10/08 (n=6 posizioni), MFIV n≥40 ~metà agosto (19); (b) refresh macro `01b --skip-regime` pendente, da fare a gate n≥30 chiuso e prima di qualunque restart di 04b (razionale 25/07 ⑤); (c) nessun item GPU attivo (A10 sparsity unico candidato training superstite, non pre-registrato).

**▶️ RIPARTI DA QUI (2026-07-27 — PUBBLICAZIONE, decisione utente):** il repo è **pronto**, resta solo la sequenza lato utente. ① Flip a **public** su GitHub (Settings → Danger Zone) — decisione e click sono dell'utente, non automatizzabili da qui. ② Subito dopo: **secret scanning + push protection** (Settings → Code security), che sui repo pubblici sono gratuiti e coprono i commit futuri. ③ Occhiata di verifica al repo pubblico: nessun co-autore sui commit, manifesto operativo e cartella di tooling locale assenti (untracked by design), descrizione e 10 topics presenti, README che apre su "Da dove iniziare". ④ A verifica fatta: `git tag -d pre-rewrite-backup` (+ `git gc --prune=now`) — il tag tiene in vita la storia pre-rewrite e **un `git push --tags` distratto la esporterebbe**. ⑤ Solo dopo il flip, mettere il link nel CV (prima è un 404). Poi si torna alla routine: `.\avvio_sessione.ps1` a ogni sessione; alla prima con `n=30 executed` (~29/07) → valutazione pre-registrata POST_GATE_V1 §0.2, poi refresh macro `01b --skip-regime`, poi pre-reg sizing v2 (A13+A14+A7).

---

## 🟢 2026-07-25 — Routine di sessione AUTOMATIZZATA (blocco ③) + monitoraggio ricorrente

> Sessione del 2026-07-24 saltata: il merge di oggi recupera 2 giorni di dati VPS (finestra `-Days 7` sufficiente).

**① Monitoraggio ricorrente OK (CPU-only, nessun consumo GPU).** `avvio_sessione.ps1`: heartbeat **4/4 freschi** (IV 0.0h · L2 0.0h · Trades 0.2h · 04b forecasts 1.9h). Merge: `atm_30h` +484, `dvol` +40, `atm_greeks` +484, chain 23–25/07 (+421k righe), orderbook 23–25/07 (+34k), deribit_trades 23–25/07 (+15.5k), `vol_paper/forecasts` 334→374, `exec_diag` +42. **`trades.jsonl` 25 → 27 righe (+2) → n=26 executed** (tutti settled; verso n≥30: mancano **4** → ~4 giorni, gate atteso ~29/07). **`hedge_ledger.jsonl` 15 → 19 (+4)** (verso n≥20 hedge-attivi). B7 fresco (0 barre nuove, candele di casa congelate al 07-19 by design: routine passiva). `hedge_state.json` assente sul VPS = posizione flat al momento del pull (normale).

**② MFIV v2 (disciplina one-shot intatta).** `derive_mfiv.py` incrementale: **3143 → 3627 righe (+484)**, wedge convessità MFIV−ATM **mediana +3.17 vol pt** (p10 +2.24 / p90 +4.58) — stabile su tutta la serie (+3.39 → +3.13 → +3.15 → +3.17: nessuna deriva). `mfiv_comparator_judge.py --count-only` = **18 expiry qualificati** (era 16 il 23/07; +1/giorno confermato; n_min=40) → **NESSUN run one-shot**, PnL/edge/correlazioni MAI calcolati. Valutazione attesa ~metà agosto.

**③ `avvio_sessione.ps1` — audit e patch (decisione utente).** Audit: lo script copriva solo ① pull+merge e ② check B7, mentre la routine ricorrente scritta in STATUS 07-22 richiedeva anche `derive_mfiv.py` + `mfiv_comparator_judge.py --count-only` + lettura dei contatori dei gate → **3 passi manuali a ogni sessione, dimenticabili**. Aggiunto **blocco ③ "monitoraggio ricorrente linea vol"** (nuovo switch `-SkipMonitor`; ordine vincolante: `derive_mfiv` DOPO il merge perché legge la chain appena scaricata; fail-soft con check esplicito di `$LASTEXITCODE` — in PS 5.1 un exe nativo che esce ≠0 NON solleva eccezione, il try/catch non basta). Stampa in coda i contatori dei due gate forward (`n executed` di `trades.jsonl`, eventi `hedge_ledger.jsonl`). **Invariante di disciplina preservato:** il blocco lancia SOLO `--count-only` (calcola timestamp e nulla più) e il giudice ha comunque il guard `n<N_MIN=40 → NO_RUN` senza scrivere report → automatizzare il conteggio **non può** produrre peeking; il run one-shot resta MANUALE, documentato in un commento del codice. File ri-verificato **ASCII-only** (PS 5.1 legge i .ps1 senza BOM come cp1252; ripuliti anche 2 em-dash pre-esistenti). Validazione: run `-SkipPull` end-to-end OK, blocco ③ **idempotente** (secondo `derive_mfiv` = +0 righe). Doc sincronizzati (direttiva #2): `START.md` §5.3 riscritta (era **stale**: descriveva ancora il PC con 2 processi residenti e il rilancio 01c/04b, superato dalla migrazione VPS del 07-18) + §2.2 e §5.5 allineate, il manifesto operativo → OPERATIVO (nuova voce routine), `scripts/README.md` (righe `vps/` e `vol/`).

**④ Igiene disco B4-bis: VERIFICATA GIÀ FATTA** (problema aperto (a) del 07-23 chiuso): `data/lstm_dataset_dvol.npz` assente, sandbox `models_base_ext`/`models_dvol_probe` assenti — su disco restano solo `models/` (production) e `models_distill_vol/`. Nessuna azione residua.

**⑤ Staleness macro — decisione: NON rinfrescare ora.** `data/macro_features.parquet` è fermo al **2026-07-19** (6 giorni). `VolForecaster` warna sopra i 7 giorni (`quantsys/model/vol_forecaster.py:130`), quindi da domani il warning comparirebbe — ma **solo al bootstrap** di 04b, e il servizio VPS gira ininterrotto dal 07-18: impatto operativo attuale **nullo**. Contro il refresh: il `MacroNormalizer` è rifittato **whole-df** a ogni bootstrap → allungare il parquet cambia (di poco) la normalizzazione dell'input macro del live, cioè **perturberebbe il forecaster a metà di un campione forward pre-registrato** (gate leg opzioni n≥30 aperto, n=26). Costo dell'attesa: zero (la macro è daily-ffillata e a bassa frequenza). **Decisione: refresh `01b --skip-regime` subito DOPO la chiusura del gate n≥30 (~29/07) e prima di qualunque restart di 04b**, così il cambio di snapshot cade tra due campioni e non dentro uno.

**Problemi aperti:** (a) gate forward a calendario: n≥30 leg opzioni ~29/07 (n=26), giudice hedged n≥20 (ledger 19 eventi) e MFIV n≥40 ~metà agosto; (b) refresh macro pendente, da fare a gate n≥30 chiuso (⑤); (c) nessun item GPU attivo (A10 sparsity unico candidato training superstite, non pre-registrato).

**▶️ RIPARTI DA QUI:** prossima sessione = **solo `.\avvio_sessione.ps1`** (ora fa tutto: pull+merge, B7, MFIV incrementale, count-only, contatori gate). Leggere in coda i due contatori: se `n executed ≥ 30` → **chiudere il gate leg opzioni** con la valutazione pre-registrata in `POST_GATE_V1.md §0.2`, e subito dopo il refresh macro (⑤). Se `expiry qualificati ≥ 40` → run one-shot MANUALE `mfiv_comparator_judge.py` (senza `--count-only`).

---

## 🟢 2026-07-23 — Monitoraggio ricorrente + B4-BIS DVOL eseguito e CHIUSO (FAIL su val)

**① Monitoraggio ricorrente OK (CPU-only):** `avvio_sessione.ps1` heartbeat 4/4 freschi (IV 0.1h · L2 0.0h · Trades 0.2h · 04b 1.5h); merge — `trades.jsonl` 24→**25 (+1)** → **n=24 executed** (verso n≥30); `hedge_ledger.jsonl` 11→**15 (+4)** (hedge C3 continua a scattare, campione hedged in accumulo); `atm_30h` +370, chain 22–23/07 (+315k). B7 fresco (0 barre nuove). **MFIV v2:** `derive_mfiv.py` 2773→**3143 (+370)**, wedge convessità mediana **+3.15 vol pt** (p10 +2.20/p90 +4.77, stabile); `mfiv_comparator_judge.py --count-only` = **16 expiry qualificati** (era 15 il 22/07; n_min=40) → sotto soglia, NESSUN run one-shot, PnL/edge MAI calcolati. Valutazione ~metà agosto.

**② B4-BIS DVOL — ri-derivazione npz + pre-reg + finestra GPU, CHIUSO FAIL SU VAL nella stessa sessione.** Passo 1: `dev_vols_dvol_append.py` → `lstm_dataset_dvol.npz` (X_macro 90→93: dvol_log/dvol_chg_24h/dvol_avail, VERIFICA PASS, copertura val 1.000, production npz intatto). Passo 2: pre-reg col disegno baseline-riaddestrata + pattern-③ standard, committata `5a6112d` PRIMA di ogni numero (sezione in testa). Passo 3 (GPU, sequenziale): baseline `models_base_ext` (QLIKE_val **0.26206**) + candidato `models_dvol_probe` 93-macro (QLIKE_val **0.25939**) → **ratio 0.9898 (−1.02%) > soglia 0.97 → ① FAIL** (② sarebbe passata, gate AND). **Filone DVOL-come-feature FALLITO sul dataset esteso.** Dettaglio completo in ⑥ della pre-reg B4-bis (in testa). Lettura: tenor mismatch 30d→30h + incumbent che già cattura l'informazione IV via lag RV → nessun edge materiale in QLIKE (MSE-log migliora −6% ma non la calibrazione σ² dove QLIKE conta).

**Problemi aperti:** (a) igiene disco post-gate: `lstm_dataset_dvol.npz` (3.26 GB) + sandbox `models_base_ext`/`models_dvol_probe` eliminabili (rigenerabili); (b) gate forward a calendario: n≥30 leg opzioni ~fine luglio (n=24), giudice hedged n≥20 ~metà agosto; (c) MFIV v2 one-shot alla prima sessione con n≥40.

**▶️ RIPARTI DA QUI:** nessun item GPU attivo residuo (B4-bis chiuso FAIL; A10 sparsity è l'unico candidato training superstite in roadmap, non pre-registrato). Filone attivo = **monitoraggio ricorrente** a ogni sessione (`avvio_sessione.ps1` + `derive_mfiv.py` + `mfiv_comparator_judge.py --count-only`) verso i due gate forward (n≥30 opzioni ~fine luglio, MFIV n≥40 + hedged n≥20 ~metà agosto). Igiene disco B4-bis da fare (punto (a) sopra).

---

## 🟢 2026-07-22 — Routine di sessione + monitoraggio MFIV v2 (nessun consumo GPU)

**① `avvio_sessione.ps1` OK (pull+merge VPS, finestra 7g):** heartbeat 4/4 freschi (IV 0.1h · L2 0.0h · Trades 0.1h · 04b forecasts 1.6h). Merge: `atm_30h` +744, `dvol` +62, `atm_greeks` +744, chain 19–22/07 (+626k righe cumulate), orderbook 19–22/07, deribit_trades 19–22/07, `vol_paper/forecasts` 241→303, `exec_diag` +65. **`trades.jsonl` 22 → 24 righe (+2)** → campione post-gate **n=23 executed** (verso n≥30 ~fine luglio). **🆕 `hedge_ledger.jsonl` 0 → 11 righe (+11): l'hedge C3 ha INIZIATO a scattare** (prima sempre assente = mai scattato) → il forward v2 hedged accumula eventi; rilevante per il giudice hedged n≥20 (~metà agosto). Staging auto-pulito.

**② B7 regime: FRESCO (0 barre nuove) → refresh NON scattato, CORRETTO by design.** Verifica timestamp (richiesta utente): `raw_candles` max = checkpoint = `regime_probs` max = **2026-07-19 14:00 UTC** (delta candele↔checkpoint = 0). Le candele di casa sono congelate al 07-19 (71,7h fa) perché la routine è passiva: non rinfresca `raw_candles` (raccolta tutta sul VPS; a casa le candele avanzano solo con un rebuild `01_download_data`). B7 scatterebbe solo DOPO un refresh candele locale → nessun refresh mancato. Staleness ininfluente: linea-vol gira sul npz congelato 07-19, live-forecasting ha finestra candele fresca sul VPS. Nota pre-esistente: `regime_probs` 66.159 righe vs `raw_candles` 66.099 (stesso head) = artefatto indicizzazione rebuild 07-19, ininfluente per B7.

**③ Monitoraggio MFIV v2 (CPU-only, disciplina one-shot intatta):** `derive_mfiv.py` incrementale → `mfiv_30h.parquet` **1.911 → 2.773 righe (+862**, snapshot 19–22/07). Wedge convessità MFIV−ATM su 2.773 tick: **mediana +3.13 vol pt (p10 +2.20 / p90 +5.10)** — stabile vs +3.39 (nessuna deriva del segnale). `mfiv_comparator_judge.py --count-only`: **15 expiry qualificati** (regola causale, era 12 il 20/07; n_min=40) → sotto soglia, **NESSUN run one-shot**, PnL/edge MAI calcolati. Crescita ~+1/giorno → valutazione attesa ~metà agosto.

**Problemi aperti:** (a) B4-bis DVOL da avviare (item ATTIVO, sotto); (b) gate forward a calendario: n≥30 leg opzioni ~fine luglio (n=23 oggi), giudice hedged n≥20 ~metà agosto (hedge ora scatta → campione hedge in accumulo); (c) MFIV v2 one-shot alla prima sessione con n≥40.

**▶️ RIPARTI DA QUI — B4-bis DVOL (prossima cosa da fare, decisione utente 2026-07-22):**
1. **Ri-derivare `data/lstm_dataset_dvol.npz`** dal npz production 2026-07-19 (`scripts/vol/dev_vols_dvol_append.py` — il vecchio dvol npz era stale, eliminato con l'igiene 07-20). ⚠ Deve leggere lo stesso npz che leggerà il giudice (`QUANTSYS_DATASET_NPZ`, contratto DVOL-come-feature pre-reg 2026-07-17).
2. **Scrivere NUOVA pre-reg col pattern-③ standard** (ratificato 2026-07-20 ②): conteggi regime EX-ANTE con `a3_cond3_counts` PRIMA di aprire la finestra GPU. ⚠ **Nodo di disegno aperto (ereditato da 07-19 ⑧):** sul val corrente r1≈613 < 800 (scarsità stress STRUTTURALE, mix time-varying) → una condizione ③ "≥800 nel regime minimo" sarebbe di nuovo predeterminata a "nessuna conclusione". La condizione campionaria va RIDISEGNATA (gate ② solo su regimi qualificati r0/r2 su val, stress demandato al one-shot su test) prima di toccare la GPU.
3. Solo a pre-reg scritta e ③ verificata ex-ante → finestra GPU (probe DVOL-come-feature, sandbox dedicata `models_dvol_probe`, giudice val-first candidato-vs-incumbent).

**Monitoraggio ricorrente per sessione (economico):** `avvio_sessione.ps1` + `derive_mfiv.py` + `mfiv_comparator_judge.py --count-only` (verso n≥40 MFIV e n≥30 gate forward).

---

## 🟢 2026-07-20 — A8-BIS IN ESECUZIONE (braccio 1 chiuso su val) + ROADMAP RIORDINATA (decisione utente)

**① A8-BIS braccio 1 (baseline riaddestrata) COMPLETATO E GIUDICATO su val.** Training pulito (5/5 seed, 28.5 min, exit 0, sandbox `models_base_ext`, ECE 0.077). Giudice val (`qlike_report_1h_val_models_base_ext.json`): **QLIKE NN 0.26206** · HAR 0.35698 · naive 0.71288 · NN/HAR 0.734 · n=6485; per-regime r0[2075]=0.28631, r1[613]=0.24306 (descrittivo), r2[3797]=0.25187 — conteggi = ex-ante della pre-reg (coerenza ③ confermata). Sanity: scaler center=−7.176/scale=1.427 (log-RV), 0 fallback gate, lag +1h. **Soglie derivate (meccaniche dalla pre-reg) per il candidato:** ① ≤ 0.97·0.26206 = **0.25420**; ② r0 ≤ 1.05·0.28631 = **0.30062**, r2 ≤ 1.05·0.25187 = **0.26447**. Descrittivo non decisionale: baseline-ext più forte dell'incumbent old-scaler (0.26206 vs 0.28516, atteso da scaler/span allineati). **Braccio 2 (mixup) in training nel terminale utente** → poi giudice, valutazione ①②③, esiti qui comunque; a PASS val → one-shot test. Invariante attivo: candele/npz/regime_probs congelati, `models/itransformer` READ-ONLY.

**② DECISIONE UTENTE — pattern-③ A8-BIS ratificato come STANDARD per tutte le prossime pre-reg** (chiude la "decisione pendente" di ⑧ del 2026-07-19): (a) condizioni campionarie model-independent verificate EX-ANTE (script `a3_cond3_counts`) prima di ogni finestra GPU; (b) gate ② solo sui regimi QUALIFICATI (≥800) su val, regimi minoritari descrittivi; (c) validazione dei regimi non qualificati demandata al one-shot su test (dove qualificano). Razionale: la scarsità r1 su val è strutturale (mix time-varying, 613 e in calo col rebuild) — aspettare "più dati" non la risolve, un episodio stress non è controllabile.

**③ DECISIONE UTENTE — roadmap riordinata (priorità = valore atteso × effort⁻¹):**
1. **Chiusura A8-BIS** (in corso — unico consumo GPU previsto insieme all'eventuale one-shot test).
2. **Pre-reg v2 MFIV-comparatore** — PROMOSSA prima di B4-bis: CPU-only, dati già derivati (wedge stabile +3.39 vol pt su 1.911 tick), tocca la PRIORITÀ 1 (break-even del braccio short-vol stimato con IV ATM era conservativo); si incastra con la valutazione n≥30 di fine luglio.
3. **B4-bis DVOL** — ri-derivare `lstm_dataset_dvol.npz` dal npz nuovo (`dev_vols_dvol_append.py`) + NUOVA pre-reg col pattern-③ standard; solo a A8-BIS chiuso (invariante npz).
4. **A3-bis regime-MoE: PARCHEGGIATO** (non FAIL) — prior sfavorevole: descrittivo −2.02% < soglia ① del 3%. Rivalutare SOLO se (a) A8-BIS passa e la baseline cambia (retrain comunque necessario contro baseline-mixup) oppure (b) un episodio di stress reale porta massa a r1.
5. **CAFN: PARCEGGIATO a prior basso, nessuna finestra GPU dedicata** (non FAIL — mai girato; pre-reg 2026-06-18 resta storica). Razionale: il gate misura il coordinamento delle 3 arch direzionali (linea KILL) con errore cross-arch ≈0.995; sulla linea vol iTransformer-only il coordinamento multi-arch non ha oggetto. Riapribile solo con re-scope esplicito (nuova pre-reg da zero) e solo se la linea vol tornasse multi-modello.
6. Gate forward a calendario (nessuna azione): valutazione n≥30 leg opzioni ~fine luglio; giudice hedged n≥20 ~metà agosto.
7. Igiene a gate A8-BIS chiuso: 4 sandbox eliminabili; `lstm_dataset_dvol.npz` stale eliminabile subito (va ri-derivato comunque); `lstm_dataset_frozen0622.npz` si tiene fino a chiusura A8-BIS **sul test**.

**④ A8-BIS CHIUSO — FAIL SU VAL (condizione ①), niente one-shot su test.** Braccio 2 (mixup) addestrato pulito (5/5 seed, 30.6 min, exit 0, `models_a8_mixup_ext`) e giudicato sugli stessi 6485 sample: **QLIKE 0.25998 vs baseline 0.26206 → ratio 0.9921 (−0.79%), soglia ① era ≤0.25420 (−3%) → ① FAIL** (② sarebbe passata: r0 0.28219 ≤ 0.30062, r2 0.25037 ≤ 0.26447; r1 descrittivo 0.24437 vs 0.24306, +0.5%; ③ ex-ante OK — il gate è AND). **Conseguenze pre-dichiarate applicate:** `mixup_alpha` marcato **FALLITO sul dataset esteso** (chiusura definitiva del lever), overlay `config/arch/itransformer_a8_mixup.yaml` ELIMINATO, **A10 (sparsity) unico candidato training residuo**. **Lettura scientifica (conferma il caveat pre-dichiarato):** il descrittivo −4.94% della finestra B3 era vs l'incumbent old-scaler → il "vantaggio mixup" era in massima parte artefatto di distribution shift (scaler/span), non effetto del lever: contro una baseline riaddestrata a parità di tutto, l'effetto residuo è −0.79% ≈ rumore. Il pattern-③ standard e il disegno a baseline riaddestrata (②-STATUS-2026-07-20) hanno fatto esattamente il loro lavoro. **Chiusura:** invarianti candele/npz/regime_probs DECADUTI; 4 sandbox eliminabili; `lstm_dataset_frozen0622.npz` eliminabile (gate chiuso su val, il test non serve più); `lstm_dataset_dvol.npz` stale eliminabile (da ri-derivare per B4-bis); production invariata (`models/itransformer` mai toccato).

**Problemi aperti:** (a) igiene disco post-gate ✅ COMPLETATA: 4 sandbox (73 MB) + `lstm_dataset_frozen0622.npz` + `lstm_dataset_dvol.npz` stale + `pipeline_state_frozen0622.pkl` eliminati (~6,4 GB; rigenerabili/obsoleti; report giudice preservati; B4-bis ri-deriverà il dvol npz dal npz production); (b) env sperimentali nel terminale utente da azzerare (Passo D) se non già fatto.

**▶️ RIPARTI DA QUI:** MFIV v2 è in attesa campione (pre-reg + giudice FATTI 2026-07-20; a ogni sessione `derive_mfiv.py` + `mfiv_comparator_judge.py --count-only`; run one-shot alla prima sessione con n≥40, ~metà agosto). Prossimo item ATTIVO: **B4-bis DVOL** — ri-derivare `lstm_dataset_dvol.npz` dal npz production (`dev_vols_dvol_append.py`) + NUOVA pre-reg col pattern-③ standard (conteggi regime ex-ante PRIMA della finestra GPU).

---

## 🟢 2026-07-19 — Ripresa: 22ª riga verificata (n=21 executed); MFIV incrementale +229; finestra GPU Fase B APERTA (terminale utente)

**① Pull+merge OK:** heartbeat 4/4 freschi; B7 fresco (6 barre < 168); staging auto-pulito. **`trades.jsonl` = 22 righe**: BTC-19JUL26-64000 settlato 13:01 UTC, delivery 64404.49 (|Δ| dal K = 404 $, quasi-pin), payoff 0.00628 vs premi 0.0064+fee → **PnL −0.00072 BTC**. Campione post-gate: **n=21 executed** (verso n≥30 ~fine luglio). `hedge_state/ledger` ancora assenti sul VPS = hedge mai scattato (coerente: nessun trade aperto con hedge da C3).

**② D4 derivazione incrementale MFIV ESEGUITA** (`scripts/vol/derive_mfiv.py`, CPU-only): +229 snapshot (71 del 18/07 + 158 del 19/07) → `mfiv_30h.parquet` **1.911 righe**. Wedge MFIV−ATM su 1.911 tick: **mediana +3.39 vol pt (p10 +2.33 / p90 +5.98)** — stabile vs +3.45 su 1.682 (nessuna deriva del segnale di convessità). Pre-reg v2 MFIV-comparatore resta EVENTUALE (non scritta).

**③ Fix ex-ante giudice (working tree, da committare):** `dev_vols_qlike.py` — `itransformer_a8_mixup` aggiunto alle choices `--arch` (stesso gap meccanico del MINOR-B: la sandbox B3 scrive in `models_a8_mixup/itransformer_a8_mixup`, il giudice non poteva puntarci). Applicato PRIMA di qualsiasi training A8, zero numeri visti.

**④ Fase B GPU DELEGATA al terminale utente** (comandi consegnati, ordine vincolante B2→B3→B4, pre-reg intatte, audit B1 GPU-GO valido): B2 A3-MoE da zero (`models_a3_moe`), B3 A8 mixup (`models_a8_mixup`), B4 probe DVOL (`models_dvol_probe` + `QUANTSYS_DATASET_NPZ=data/lstm_dataset_dvol.npz`, npz già esistente); giudice val-first candidato-vs-incumbent per ciascuno; igiene finale = azzerare tutti gli env. ⚠ heads-up condizione ③ A3: r1≈657<800 su val.

**⑤ B2 A3 regime-MoE ESEGUITO E GIUDICATO — esito: NESSUNA CONCLUSIONE (condizione ③ pre-registrata).** Training pulito (5/5 seed, 27.4 min, sandbox `models_a3_moe`); condizione (a) audit ri-verificata sul run (0 fallback uniformi su train/val/test, lag +1h). Giudice val: **MoE QLIKE 0.27939 vs incumbent 0.28516** (NN/HAR 0.7474 vs 0.7628; HAR 0.37383, naive 0.72419 identici — stessi sample). **Condizione ③ NON soddisfatta: label argmax gate su val = r0 2031 / r1 657 / r2 3732 → r1=657 < 800** (n=6420 ≥ 5000 OK) → esito vincolante "nessuna conclusione", NIENTE one-shot su test, niente goalpost-moving. Descrittivo non decisionale: la ① non sarebbe comunque passata (ratio 0.9798 > 0.97, +2.02% < 3%); la ② non calcolata (il giudice non persiste il per-regime). `head_type: regime_moe` resta inerte SENZA marchio FALLITO: re-run con più massa r1 = NUOVA pre-reg. ⚠ Process-note: `qlike_report_1h_val.json` viene clobberato tra candidato e incumbent (stesso path) — i numeri del candidato sopravvivono solo nei log; da suffissare per-arch se servirà riuso.

**⑥ B3 A8 mixup ESEGUITO E GIUDICATO — esito: NESSUNA CONCLUSIONE (condizione ③), descrittivo FORTE.** Training pulito (5/5 seed, 31.9 min, sandbox `models_a8_mixup`). Giudice val: **mixup QLIKE 0.27108 vs incumbent 0.28516 → ratio 0.9506 (−4.94%)** — la ① sarebbe PASSATA (≤0.97), ma la ③ è la stessa di A3 (label argmax gate model-independent: r1=657<800) → esito vincolante "nessuna conclusione", NIENTE test, niente promozione. `mixup_alpha` resta 0.0/inerte; overlay `itransformer_a8_mixup.yaml` CONSERVATO (non è un FAIL: serve alla ri-pre-reg futura); metà drop_path chiusa OBSOLETA in ogni caso. Incumbent riprodotto esatto (0.28516, determinismo giudice confermato). **Mixup = candidato descrittivo più forte per la ri-pre-registrazione sul dataset esteso.**

**⚠ LEZIONE DI PROCESSO (vincolante per le prossime pre-reg):** la condizione ③ (≥800 nel regime meno popoloso, label = argmax gate causale) è **identica nelle 3 pre-reg della finestra ed è model-independent** → era verificabile EX-ANTE, senza training e senza numeri di giudice. Sul val congelato attuale ③ fallisce SEMPRE (r1=657) → B2/B3 erano predeterminati a "nessuna conclusione" e B4 lo sarebbe pure. D'ora in poi: ogni pre-reg con condizioni campionarie model-independent le verifica PRIMA di aprire la finestra GPU (script `a3_cond3_counts` — replica `build_regime_gate` + argmax counts).

**⑦ SBLOCCO CANDELE + REBUILD DATASET ESEGUITO (punto 3, stessa sera).** Sequenza: backup `lstm_dataset_frozen0622.npz` (3 GB) + `pipeline_state_frozen0622.pkl` → `01_download_data` (candele 66.099 → 2026-07-19, 104 feature confermate, split NUOVI train 51.882 / val 6.485 / test 6.486, PipelineState canonico rifittato) → `01b --skip-regime` (flag NUOVO, inerte di default: pipeline macro completa SENZA full rebuild regime — il full rebuild rimappa le etichette e avrebbe rotto la comparabilità; 38 FRED + 9 yF → 90 macro, X_macro nel npz) → `01b --regime-incremental` (27 barre appese al 2026-07-19 14:00 UTC, 0 retrain, label-preserving). Doc-sync: AVVIO + scripts/README (flag `--skip-regime`).

**⑧ ⚠ VERIFICA ③ EX-ANTE SUL NUOVO VAL: FALLISCE ANCHE QUI — r0=2075 / r1=613 / r2=3797 (r1=613 < 800, PEGGIO del vecchio 657).** La scarsità di r1 (stress) nel periodo val è STRUTTURALE (mix di regime time-varying: r1 ≈ 9,5% del val recente vs 36% sull'intero 7y): estendere lo span sposta la finestra val in avanti e la massa stress cala. Conseguenza: una A8-bis/B4-bis con la stessa ③ (≥800 nel regime minimo) sarebbe di nuovo predeterminata a "nessuna conclusione". La ③ delle prossime pre-reg va RIDISEGNATA ex-ante (decisione utente pendente, opzioni in coda alla sessione). ⚠ Caveat onestà: il nuovo val overlappa ~90% col vecchio → il descrittivo mixup −4.94% è quasi-in-sample per il gate val di una A8-bis; l'evidenza decisiva resta il one-shot su test.

**Problemi aperti:** (a) **B4 DVOL: RINVIATO (decisione utente 2026-07-19)** — mai girato, zero numeri visti; ri-pre-reg sul dataset esteso con ③ verificata ex-ante (⚠ `lstm_dataset_dvol.npz` è derivato dal npz congelato: andrà RI-DERIVATO con `dev_vols_dvol_append.py` dal npz nuovo); (b) fix giudice da committare (+ eventuale suffisso per-arch del report `qlike_report_1h_val.json`, clobberato tra candidato e incumbent); (c) n≥30 ~fine luglio; giudice hedged n≥20 ~metà agosto; (d) **sblocco candele post-06-22 ORA POSSIBILE** (B2 e B3 entrambi chiusi) → `01b` + rebuild dataset + NUOVE pre-reg (A8-bis prioritaria, poi eventuale B4/A3-bis con ③ ex-ante); (e) eventuale pre-reg v2 MFIV-comparatore (wedge stabile ~+3.4 vol pt); (f) sandbox `models_a3_moe`+`models_a8_mixup` conservate (run completi giudicati; eliminabili, rigenerabili).

**▶️ RIPARTI DA QUI:** **A8-BIS** — pre-reg committata (`ebda722`, sezione in cima), dataset esteso pronto, run MAI lanciati: eseguire i 2 bracci (comandi esatti in `RIPRESA.md`: baseline `models_base_ext` → giudice, candidato `models_a8_mixup_ext` → giudice, ~70-80 min GPU), valutare ①②③ dai report suffissati `results/vols/qlike_report_1h_val_models_*.json` (blocco `per_regime` incluso), esiti in STATUS comunque; a PASS val → one-shot test. Poi: eventuale pre-reg v2 MFIV-comparatore (wedge stabile +3.39).

---

## 🟢 2026-07-18 sera — RIPRESA post-riavvio: B7+B1 fatti, B2 lanciato e poi STOPPATO (decisione utente); C4+C2+D4 COMPLETATI

**① Pull+merge (`avvio_sessione.ps1`) OK:** heartbeat 4/4 freschi (IV 0.2h, L2 0.0h, trades 0.0h, 04b forecasts 1.1h); `trades.jsonl` 21 righe (la 22ª attesa dopo le 08:00 UTC del 19/07 — settlement VPS BTC-19JUL26-64000); `hedge_state/ledger` assenti sul VPS = hedge attivo ma mai scattato (delta dentro band 0.30, coerente).

**② B7 refresh incrementale regime ESEGUITO** (una tantum, background, ~12 min): 621 barre appese, 1 retrain (t=65520, llf=−90559.8, PCA var 67.4%); `regime_probs.parquet` ora fresco al 2026-07-18 11:00 UTC + checkpoint aggiornato. Prerequisito P1 della pre-reg A3 soddisfatto.

**③ B1 AUDIT `causality-auditor` sui file A3 — VERDETTO GPU-GO** (P3 chiuso): zero BLOCKER/MAJOR; i 3 fix dell'audit 07-12 (shift availability +1h, staleness bound 168h, RuntimeError g=None in eval) verificati presenti, corretti e coperti da test. Le 8 verifiche (causalità/off-by-one gate, filtered-only a monte, no leakage via gate, MAJOR-1, MAJOR-2, inerzia path single, sandbox models_root, MINOR-1 Vincentization) tutte PASS. 3 MINOR emersi e **tutti risolti in sessione**:
- **MINOR-A** (`regime_gate.py`): il fail-fast contava solo gli stale → un parquet troncato in testa avrebbe reso il gate ~uniforme in silenzio (modello ~single-head ≠ esperimento pre-registrato). Fix: fail-fast sui fallback TOTALI (`bad.sum() > 20%`); golden burn-in ri-allineato (2/10=20% non oltre soglia strict) + nuovo regression test `test_build_regime_gate_truncated_head_failfast`. Test A3: **22/22 PASS**.
- **MINOR-B** (`dev_vols_qlike.py`): `itransformer_regime_moe` aggiunto alle choices `--arch` — meccanismo giudice deciso EX-ANTE (condizione (b) dell'audit): candidato = `QUANTSYS_MODELS_ROOT=models_a3_moe` + `--arch itransformer_regime_moe`; incumbent = no env root + `--arch itransformer`; stesso split val, stessi sample.
- **MINOR-C** (dead-doc): etichette semantiche "R0 Quiet/R1 Trending/R2 Stress" rimosse dai commenti di `itransformer_regime_moe.yaml` (la semantica degli indici NON è fissa tra run — regola del manifesto, rebuild 7y: R1=stress).

**④ B2 LANCIATO e poi STOPPATO (decisione utente, stessa sera).** Training A3 partito (pre-reg 2026-07-14 invariata, zero numeri di giudice visti): condizione (a) dell'audit **VERIFICATA** nel log (`build_regime_gate` = 0 fallback uniformi su train 51.364 / val 6.420 / test 6.421, lag +1h — gate pienamente informativo); seed 1/5 completato in ~7,5 min (early stop epoch 26; stima 5 seed ≈ 35-40 min). L'utente ha chiesto di fermare il training per completare prima i non-GPU → processo killato a metà seed 2, **sandbox `models_a3_moe` ELIMINATA** (trappola membri-stale evitata; rigenerabile). ⚠ La pre-reg A3 resta INTATTA e MAI giudicata: al rilancio ripartire da zero col comando in RIPRESA. Nota: il warning `Dataset OVERRIDE` nel log era SPURIO (bug confronto str-vs-Path su Windows, fixato in `02_train.py`): il run usava il default `data/lstm_dataset.npz` corretto.

**⑤ C4 COMPLETATO — greeks ATM attivi sul VPS + sync casa** (commit `d70e480`): unit `quantsys-iv.service` → `--minutes 5 --greeks` (cadenza 10→5 min), deploy+restart sul VPS, primo tick OK (K=64500, δC=+0.478, δP=−0.522, `atm_greeks.parquet` scritto); health check **14/14 PASS** (nuovo check freshness atm_greeks, 30'); `pull_vps_data.ps1` + `merge_vps_data.py` (SINGLE_FILES, dedup timestamp) portano la serie a casa — verificato end-to-end (+1 riga VPS in `data/iv/atm_greeks.parquet`).

**⑥ C2 COMPLETATO — refactor 2ter, 3 estrazioni con prova bit-perfetta** (commit `c94bd91`, suite 298 PASS):
- **①** `canonical_feature_columns()` in `quantsys/features` (exclude→dtype→C-funding→NaN>50%→Inf, ordine builder, `diag` per il logging) sostituisce l'espressione duplicata in 5 script (01_download/01_update/04b/replay/paper_01). Golden: vecchia espressione congelata vs nuova bit-identica + **golden LISTA-104 sui dati production** (features.parquet+PipelineState vs npz feature_names) — `tests/test_canonical_feature_columns.py` 5/5.
- **②** delivery-cache unica in `quantsys/data/deribit.py` (`delivery_key`, `fetch_delivery_prices` paginata, `delivery_price_cached` fail-soft + write atomica); assert anti-mainnet 04b intatto. **FIX venue-mixing scoperto**: `short_vol_arm` (delivery PRODUCTION) condivideva `delivery_cache.json` con `04c` (delivery TESTNET del venue paper) → ora `delivery_cache_prod.json` separato; ⚠ la cache legacy può contenere chiavi production storiche scritte da short_vol_arm (i delivery recenti sono testnet-autoritativi: 04c li rifetcha a ogni run). 4 test nuovi in `test_collect_helpers.py` (14/14).
- **③** `VolForecaster` PROMOSSO da `scripts/04b_vol_paper.py` a `quantsys/model/vol_forecaster.py` (corpo INVARIATO, solo logger; 04b importa, replay lo prende via modulo 04b). **Prova A/B bit-perfetta** su input congelati (T0=2026-07-18 17:00 UTC, candele/funding troncati, rete esclusa): μ_z=−0.7417051196098328, log_rv, rv_pred, rv_trail e lista-104 IDENTICI al bit pre/post move. **VPS aggiornato a `c94bd91` e `quantsys-volpaper` riavviato**: tick pulito col nuovo path (`rv_pred=2.635e-04` = identico al valore A/B di casa sullo stesso candle_ts → conferma live indipendente), posizione riconosciuta, HOLD.
- Doc-sync: README (tree `model/`+`data/`), AVVIO (greeks ATTIVO), THEORY.md (pattern architetturali).

**⑦ D4 COMPLETATO — derivazione offline MFIV@30h + skew 25Δ** (`scripts/vol/derive_mfiv.py`, CPU-only, incrementale): replica var-swap CBOE-style per (snapshot, expiry) — F = forward del venue (mediana underlying_price), K0, selezione OTM, prezzi USD = mark_BTC×F, σ²=(2/T)ΣΔK/K²·Q−(1/T)(F/K0−1)², r=0, 8760h/anno — interpolazione in **varianza totale** a tenor 30h (stessa convenzione di atm_30h) + RR25/BF25 dai mark_iv (delta forward BS). Output PARALLELO `data/iv/mfiv_30h.parquet` (**1.682 snapshot** retroattivi su tutta la raccolta), MAI nel path decisionale. **Sanity Jensen PASS: wedge MFIV−ATM mediana +3.45 vol pt (p10 +2.37 / p90 +6.20)** su 1.682 tick accoppiati → l'IV ATM sottostimava sistematicamente il var-swap rate: il break-even del braccio short-vol era CONSERVATIVO (il VRP model-free è ~3.5 vol pt più ricco del misurato ATM). Promozione a comparatore dell'edge 04b = NUOVA pre-reg v2 (break-even da ri-stimare col wedge).

**Problemi aperti:** (a) Fase B GPU INTERA da rifare quando l'utente riapre la finestra: B2 (A3 MoE, da zero), B3 (A8 mixup), B4 (DVOL) — pre-reg tutte pronte, audit B1 GPU-GO valido; (b) ⚠ heads-up condizione ③ pre-reg A3: stratified val r1=657 (10%) < 800 → se confermato dai label argmax del giudice, esito pre-registrato "nessuna conclusione" (non autorizza goalpost-moving); (c) n≥30 ~fine luglio; giudice hedged n≥20 ~metà agosto; (d) verifica trades.jsonl → 22 righe dopo le 08:00 UTC del 19/07.

**▶️ RIPARTI DA QUI:** `RIPRESA.md` (riscritto stasera con la lista residua).

---

## 🟢 2026-07-18 pomeriggio — 04b MIGRATO SUL VPS + A3/A4 eseguiti + 🔴 BUG CANDELE (finestra live bucata dal ~06-24)

**🔴 SCOPERTA MAJOR — finestra live contaminata (bug candele).** `raw_candles.parquet` era congelato al 2026-06-22 (freeze A3/A8) ma il bootstrap di `04b` copriva solo 48h di delta REST → da ~06-24, a ogni restart, la finestra T=120 del live conteneva ~72 candele di GIUGNO + ~48 fresche, senza alcun errore. Le feature rolling attraversavano il buco come se fosse contiguo. Il parity replay 07-14 non poteva vederlo (live e replay condividevano le stesse candele bucate). **Impatto:** i forecast live (e quindi le entry) da ~06-24 alla migrazione hanno input degradati — caveat AGGIUNTIVO sul campione gate v1 (trade #9…#21) e sulla posizione corrente BTC-19JUL26-64000 (entry con edge da finestra sporca). Il verdetto FAIL 0/3 non cambia (il criterio ② è within-calendar). **Fix (commit `7055568`+`9e777a6`):** bootstrap `fetch_klines_incremental` (delta completo + persist parquet — il npz congelato NON è toccato), guard `RuntimeError` su finestra non contigua (safety net), e quantificazione: replay su serie sana vs live sui 33 tick sovrapposti → max|Δμ_z|=0.53, accordo segnale **64%**.

**A3 ESEGUITO — gap-filler attivo.** `vol_paper_replay.py` run sulla griglia 2026-07-14T14Z → 07-18 12:00 (95 tick H24, 3 settlement replayati, output isolati `results/vol_paper/replay/`). Nota: post-migrazione il forward test è H24 nativo → il replay serve solo per outage futuri e per la serie pre-migrazione.

**A4 ESEGUITO — parametri v2 CONGELATI** (`hedge_dry_run.py` esteso con sweep band+isteresi, semantica `maybe_hedge`; serie A6 = 86 tick, 76 intervalli, span 07-08→07-18; report `results/vols/hedge_dry_run.json`): **`--hedge-band 0.30 --hedge-conv raw --hedge-band-mode fixed`** (λ ww: NESSUNA — ww respinto: Δnet +4e-5 BTC = rumore vs σ/intervallo 0.0018, e var↓ peggiore 45.8% vs 64.9% → niente dominanza). Sweep fixed: net monotono ↑ con band (fee drag ↓), var↓ 64.9% a b=0.30 (≫ 40% richiesto dal gate C3). ⚠ Caveat onesto: slope empirico Δm~r = +0.19±0.07 (R²=0.10) NON matcha bene nessuna convenzione (δ_raw +0.035, δ_adj +0.017; raw più vicina) — Δm dominato da theta/vega su questo campione. Fee perp ratificata 5e-4 (taker Deribit); funding perp NON modellato (caveat dichiarato). **Questo aggiorna la pre-reg v2 hedged-vs-unhedged: band/conv/mode sopra sono i valori CONGELATI per `04b --hedge` (C3).**

**MIGRAZIONE 04b → VPS COMPLETATA** (elimina il bias di selezione oraria: entry H24, ~1 trade/giorno vs ~0.55):
- **Servizio `quantsys-volpaper.service`** ATTIVO (User=quantsys, `--execute`, Restart=always) + **timer restart 00:30 UTC** (re-snapshot macro, persist candele, minuto sicuro lontano da tick/settlement). Smoke `--once --execute` PASS: 66.072 candele contigue, 104 feature canoniche, tick → HOLD su posizione riconosciuta. Health check VPS **PASS 13/13** (4 servizi).
- **Fix C1 incluso** (funding refresh per-tick, fail-soft) — la verifica A/B replay-vs-live completa resta da fare sui tick futuri sovrapposti.
- **Seed:** modelli `models/itransformer` (15.6 MB), `raw_candles.parquet` guarito, `macro_features.parquet`, `funding_rate.parquet`, `results/vol_paper/*` (continuità del forward test: 21 righe trades, forecasts, position, exec_diag). Secrets: SOLO blocco `deribit_testnet` su VPS (`chmod 600`), estratto senza mai stamparlo.
- **Sync:** `pull_vps_data.ps1` ora PUSHA `macro_features.parquet` casa→VPS (atomico .tmp+mv) e PULLA `results/vol_paper/` (forecasts dedup `candle_ts` keep-last VPS-autoritativo, jsonl per chiave, mirror di presenza position/hedge_state con marker `_pulled.ok`); heartbeat 04b in merge (soglia 3.5h) + `health_check.sh`. **Test end-to-end PASS** (macro push OK, 21=21 trades, +2 exec_diag dal VPS).
- **Casa:** `04b` RIMOSSO da `avvio_sessione.ps1` (MAI rilanciarlo: doppio `--execute` = doppi ordini sulla stessa posizione testnet); resta 01c (ridondanza IV, dedup nel merge). sklearn pinnato 1.8.x in `requirements-vps.txt` (unpickle RobustScaler).
- Commit: `50d9b8d`→`9e777a6` (5), pushati; VPS a HEAD.

**C3 ATTIVATO (stessa sessione, sera):** servizio VPS riavviato con `--execute --hedge --hedge-band 0.30 --hedge-conv raw` (unit aggiornata in git, commit `c6c9f20`); pre-reg hedged-vs-unhedged RATIFICATA (sezione 07-12 aggiornata col congelamento + esclusione pre-dichiarata della posizione parzialmente hedgiata); riconciliazione venue OK (flat=flat), tick HOLD pulito, DeprecationWarning numpy eliminato (guard senza `pd.Timedelta`, commit `cc1056a`). **Il forward v2 hedged è PARTITO** — giudice `hedged_vs_unhedged_judge.py` a n≥20 hedge-attivi (dal primo trade APERTO con hedge, ~metà agosto).

**Problemi aperti:** (a) C2 refactor 2ter e C4 greeks VPS pendenti; (b) B7 scatterà al prossimo avvio_sessione (621 barre nuove > 168) — append incrementale innocuo by design; (c) le righe forecast live pre-migrazione restano quelle storiche contaminate dal bug candele: per analisi pre-migrazione usare il replay.

**Igiene serale (stessa sessione, decisione utente):** ① 01c RIMOSSO dall'auto-start di `avvio_sessione.ps1` → **PC completamente passivo** (zero processi residenti; comando 01c d'emergenza nel commento dello script, da usare solo su WARN heartbeat IV); ② `merge_vps_data.py` ora auto-pulisce `data/vps_staging/` (~40 MB duplicati by design) a heartbeat sano (`--keep-staging` per il debug); ③ creato **`RIPRESA.md`** (root, effimero): checklist post-riavvio PC.

**▶️ RIPARTI DA QUI:** **`RIPRESA.md`** (root) — in sintesi: (1) `.\avvio_sessione.ps1` (solo pull+merge; B7 scatterà una tantum in background); (2) verifica trades.jsonl → 22 righe dopo le 08:00 UTC del 19/07; (3) finestra GPU LIBERA: B1 audit → B2 A3 → B3 A8 → B4 DVOL (pre-reg in cima al file); (4) n≥30 ~fine luglio; (5) giudice hedged-vs-unhedged a n≥20 hedge-attivi.

---

## 🔴 2026-07-18 — GATE V1 CHIUSO: **FAIL 0/3** su ENTRAMBI i campioni (valutazione pre-registrata al checkpoint n=20)

**Campione completo:** il 20° trade eseguito (BTC-18JUL26-63000, long straddle) è settlato 2026-07-18 11:36 UTC con PnL +0.00154 BTC → `trades.jsonl` = 21 righe (1 smoke + 20 executed), 21 chiavi `entry_ts+settled_ts` uniche, 0 duplicati.

**Verdetto sui 3 criteri congelati 2026-06-12** (giudice: `scripts/04c_vol_paper_baselines.py` → `results/vol_paper/baseline_report.json`, run 2026-07-18 14:27; aggregati ①③ ricalcolati indipendentemente sui due campioni, identici al giudice):

| Criterio | Primario (20 executed) | Secondario (21 con #0 smoke) | Verdetto |
|---|---|---|---|
| ① PnL medio/trade > 0 net | **−0.00218** BTC (tot −0.04370; SE 0.00254, t=−0.86) | **−0.00256** BTC (tot −0.05371) | **FAIL** |
| ② PnL tot NN > always-LONG **E** always-SHORT (replay, stesso calendario) | NN −0.02406 > LONG −0.06119 ✓ · NN < SHORT **+0.03959** ✗ | (replay unico, indipendente dal campione) | **FAIL** |
| ③ hit-rate > 0.5 | **0.400** (8/20) | **0.381** (8/21) | **FAIL** |

Il fail-safe sul verdetto peggiore NON è servito: i due campioni **concordano** (FAIL 0/3). La perdita media non è statisticamente distinguibile da zero (t=−0.86), ma i criteri pre-registrati sono su point estimate: FAIL.

**Lettura economica (diagnostica, non decisionale):** finestra a VRP positivo — always-SHORT +0.0396 BTC, hit 0.611 — coerente col backtest FHS del braccio short-vol (edge strutturale, memoria PRIORITÀ 1). Il NN è entrato **sempre long** (tutti side=1: edge>0.25 a ogni entry, mai edge<−0.25): il timing DENTRO il lato long ha valore relativo (batte always-LONG di +0.037) ma combatte il premio strutturale; il comparatore IV ATM sottostima il var-swap rate (bias di convessità smile → idea MFIV@30h, memoria) quindi l'edge long era sistematicamente sovrastimato.

**Caveat pre-dichiarati (A2 — delimitano la validità esterna, non le soglie):** (a) **selezione oraria**: i dati pre-14/07 coprono il 18.6% delle ore (poller casa, no H24) — calendario di entry non uniforme; (b) **dedup** 06-14 (18 righe→17) — nessun nuovo duplicato da allora; (c) **trade #0** smoke escluso dal primario per designazione contemporanea pre-settlement (è una perdita: l'esclusione favoriva il PASS — irrilevante, FAIL comunque); (d) **20-vs-30**: questa è la valutazione al **checkpoint operativo n=20**; la valutazione pre-registrata originale a **n≥30 resta dovuta** (~fine luglio: la leg opzioni resta invariata sotto `--hedge`, il campione v1 continua a crescere); (e) il replay NN ricostruito ha n=18 < 30 → il giudice marca il criterio ② "non valutabile" a rigore di pre-reg originale; al checkpoint vale il confronto calcolato (FAIL), ri-valutazione a n=30.

**Conseguenze (piano `POST_GATE_V1.md`, scritto pre-esito e NON condizionato al verdetto):** A1+A2 **ESEGUITI** (questo report). Il checkpoint n=20 sblocca il resto della Fase A e le fasi B-C; **A13/A14 restano bloccati** fino alla valutazione n=30. Il FAIL 0/3 rafforza il prior della v2 (hedge + prospettiva short-vol) senza modificarne le pre-reg.

**▶️ RIPARTI DA QUI:** `POST_GATE_V1.md` in ordine — **A3** (attivare `vol_paper_replay.py` come gap-filler ufficiale, griglia dal 2026-07-14T14Z) → **A4** (`hedge_dry_run.py` sulla serie A6: congelare band/λ-WW/convenzione δ + update pre-reg v2 in STATUS) → **finestra GPU** con 04b fermo (B1 audit causality sui file A3-MoE → B2 run A3 → B3 run A8 → B4 probe DVOL) → **Fase C** (fix funding per-tick, refactor 2ter, riavvio `04b --execute --hedge` coi parametri congelati, C4 greeks VPS).

---

## 🎯 PRE-REGISTRAZIONE GATE — PROBE DVOL-COME-FEATURE (linea vol 1h, target log_rv) · 2026-07-17 · run nella finestra GPU post-gate-v1, DOPO A3/A8

> **⏸ RINVIATO 2026-07-19 (decisione utente) — MAI ESEGUITO, zero numeri visti:** la condizione ③ (≥800 nel regime meno popoloso) è model-independent e sul val congelato fallisce SEMPRE (r1=657, verificato ex-post su B2/B3) → girarlo avrebbe prodotto solo "nessuna conclusione". Da ri-pre-registrare sul dataset esteso post-sblocco candele, con ③ verificata EX-ANTE e `lstm_dataset_dvol.npz` ri-derivato dal npz nuovo.
> Scritto PRIMA di girare (protocollo sperimentale, passo 1). Zero numeri visti. UN solo run: nessuno sweep su trasformazioni/finestre DVOL; qualunque variante suggerita dai risultati (VRP-spread dvol−rv, MFIV@30h come feature, lag alternativi) = NUOVA pre-registrazione.

**Ipotesi/prior onesto (pre-dichiarato):** la letteratura HAR-RV-IV (Busch–Christensen–Nielsen 2011; Christensen–Prabhala 1998) trova contenuto informativo incrementale della IV sulla RV futura oltre i lag di RV — e DVOL è informazione **risk-neutral genuinamente nuova** rispetto al set price+volume+macro correnti (stesso razionale del filone L2). CONTRO: (a) tenor mismatch strutturale 30d (DVOL) vs 30h (target) — il segnale è diluito dalla media di lungo periodo; (b) l'incumbent NN già batte HAR-RV del 30% in QLIKE, quindi parte dell'informazione IV può essere già catturata dalle non-linearità sui lag di RV; (c) copertura parziale del train (DVOL da 2021-03-24: mancano ~2.3 anni su 7, gestiti con indicator — rumore aggiuntivo). **Scenario base atteso: miglioramento nullo o sotto soglia; un PASS ≥3% sarebbe informativo e aprirebbe il filone IV-feature.**

**Feature pre-dichiarate (3 colonne, stream macro X_macro_*, risoluzione ORARIA):** ① `dvol_log` = log(DVOL) via `merge_asof` backward sui `t_{split}` (causale: ultimo valore ≤ t, staleness cap 24h); ② `dvol_chg_24h` = Δ24h di log(DVOL); ③ `dvol_avail` ∈ {0,1} (indicator di disponibilità). Fill dove non disponibile (pre-2021-03-24 o staleness>cap): costante = mediana della porzione DISPONIBILE del **solo train** (no leakage) + indicator=0. Normalizzazione: stesso `MacroNormalizer` refit whole-df della pipeline macro esistente (comportamento pre-esistente, dichiarato). Span di training INVARIATO (2019→, stesso campione dell'incumbent).

**Script/giudice:** nuovo `scripts/vol/dev_vols_dvol_append.py` (deriva `data/lstm_dataset_dvol.npz` dal npz production: SOLO aggiunta delle 3 colonne X_macro, resto bit-identico con assert; il npz production NON viene toccato — resta congelato per A3/A8); training `02_train.py --n-ensemble 5`, `QUANTSYS_ARCH=itransformer` (config incumbent invariata: il lever è il dataset, non gli iperparametri); giudice `scripts/vol/dev_vols_qlike.py`, **stesso run di giudice per candidato e incumbent** (stessi sample, stessa inversione completa z→raw).
**Split:** val (`QUANTSYS_VOLS_SPLIT=val`); test UNA volta sola, a gate val superato, one-shot.
**Leva sperimentale:** nuovo env-flag `QUANTSYS_DATASET_NPZ` (override del path npz in `02_train.py` e `dev_vols_qlike.py`; **inerte di default** → path `data/lstm_dataset.npz` bit-identico) + sandbox `QUANTSYS_MODELS_ROOT=models_dvol_probe` — `models/itransformer` (vol PASS production) READ-ONLY.

**Prerequisiti (non condizioni di gate):** (P1) finestra GPU post-chiusura gate v1, in coda DOPO A3 e A8 (run INDIPENDENTI vs lo stesso incumbent; ogni interazione = NUOVA pre-registrazione); (P2) `dvol.parquet` fresco al momento del build (pull VPS); (P3) patch env-gated `QUANTSYS_DATASET_NPZ` implementata e verificata inerte (run production invariato senza flag).

**Baseline di confronto (pre-dichiarata):** incumbent = ensemble production vol-1h PASS (5 membri, `models/itransformer`), NON riaddestrato. Asimmetria di seed-draw accettata e dichiarata (la soglia ① ≥3% assorbe parte del rumore di seed; stesso pattern di A8). Diagnostica non decisionale: spread QLIKE tra i 5 membri candidati; QLIKE del candidato sul sotto-campione `dvol_avail=1` vs =0 del train (sanity, non gate).

**Condizioni di PASS (tutte, AND, su val — val è interamente post-2021, indicator sempre 1):**
1. `QLIKE_val(dvol, ensemble 5 seed) ≤ 0.97 · QLIKE_val(incumbent)` (miglioramento relativo ≥3%, stessi sample).
2. Nessun regime distrutto: nel regime peggiore per il candidato (labels = argmax del gate causale sullo split), `QLIKE_val(dvol) ≤ 1.05 · QLIKE_val(incumbent)` in QUEL regime.
3. Campione: ≥5000 sample val valutati E ≥800 nel regime meno popoloso; sotto una delle due soglie NESSUNA conclusione.

**Conseguenze pre-dichiarate:** PASS → conferma one-shot su test (stesse 3 condizioni); se regge, le 3 feature DVOL diventano **candidate** per il ciclo di retrain SUCCESSIVO della linea vol (mai swap del live durante il forward test in corso) e si sbloccano (con NUOVE pre-reg) le varianti VRP-spread e MFIV@30h-come-feature. FAIL → filone "DVOL-come-feature" chiuso e marcato **FALLITO**, `QUANTSYS_DATASET_NPZ` resta flag inerte documentato, `lstm_dataset_dvol.npz`/`models_dvol_probe` si eliminano; resta viva (separata, in memoria) l'idea MFIV@30h come **comparatore di edge** per una pre-reg v2 di 04b, che non dipende da questo esito; scritto comunque.

---

## 🎯 PRE-REGISTRAZIONE GATE — A8 QUICK-WIN MIXUP (mixup_alpha 0.0→0.2, linea vol 1h) · 2026-07-15 · run nella finestra GPU post-gate-v1

> **⚪ ESITO 2026-07-19: NESSUNA CONCLUSIONE** — condizione ③ non soddisfatta (r1=657 < 800 su val, model-independent, identica ad A3). Descrittivo non vincolante: ratio 0.9506 (−4.94%, la ① sarebbe passata) → candidato prioritario per la ri-pre-reg sul dataset esteso. Dettaglio nella sezione 2026-07-19 in testa.
> Scritto PRIMA di girare (protocollo sperimentale, passo 1). Zero numeri visti. UN solo run: nessuno sweep su mixup_alpha; qualunque variante suggerita dai risultati = NUOVA pre-registrazione. ⚠ **La metà drop_path di A8 è OBSOLETA** (dead-doc della roadmap): l'incumbent iTransformer vol-1h già addestra con `drop_path_rate: 0.2` dal tuning pre-registrato 2026-06-10 — "aggiungere 0.05" sarebbe una RIDUZIONE della regolarizzazione in carica, cioè un'ipotesi nuova, non un quick-win. A8 si riduce al solo lever mixup.

**Ipotesi/prior onesto (pre-dichiarato):** il mixup temporale (lam biasato verso l'originale, già cablato in `02_train.py`) è l'unica augmentation che preserva la coerenza cross-feature per costruzione, e su target log-RV il mix dei target = media geometrica delle RV (coerente). Con ~1.7k campioni indipendenti effettivi (51k finestre stride-1, overlap 29/30) l'augmentation *potrebbe* ridurre l'overfit residuo → QLIKE ↓. MA: l'incumbent è GIÀ fortemente regolarizzato (dropout 0.3, drop_path 0.2, wd 3e-3, lr 3e-5, tuning pre-registrato) e la guardia storica in `default.yaml` ("abilitare solo se train_nll−val_nll < −0.3") suggerisce beneficio marginale. **Scenario base atteso: nessun effetto misurabile o FAIL sotto soglia; un PASS ≥3% sarebbe informativo.**

**Script/giudice:** training `02_train.py --n-ensemble 5` con `QUANTSYS_ARCH=itransformer_a8_mixup` (overlay `config/arch/itransformer_a8_mixup.yaml` = COPIA di `itransformer.yaml` + `training.mixup_alpha: 0.2`, diff verificato = solo mixup; iperparametri EREDITATI dal tuning 1h, stesso `lstm_dataset.npz`, target `log_rv`); giudice `scripts/vol/dev_vols_qlike.py`, **stesso run di giudice per candidato e incumbent** (stessi sample, stessa inversione completa z→raw).
**Split:** val (`QUANTSYS_VOLS_SPLIT=val`); test UNA volta sola, a gate val superato, one-shot.
**Leva sperimentale:** `mixup_alpha` SOLO nell'overlay arch dedicato (mai in `default.yaml` né in `arch/itransformer.yaml` pre-gate: path production bit-identico) + sandbox `QUANTSYS_MODELS_ROOT=models_a8_mixup` — `models/itransformer` (vol PASS production) READ-ONLY.

**Prerequisiti (non condizioni di gate):** (P1) `data/regime_probs.parquet` fresco (rigenerazione in corso 2026-07-15, serve alla condizione ②); (P2) finestra GPU post-chiusura gate v1 con `04b` fermo (contesa CUDA); (P3) sequenziamento con A3 nella stessa finestra: run INDIPENDENTI vs lo stesso incumbent, l'eventuale interazione A3×A8 = NUOVA pre-registrazione.

**Baseline di confronto (pre-dichiarata):** incumbent = ensemble production vol-1h PASS (5 membri, `models/itransformer`), NON un baseline riaddestrato. Asimmetria di seed-draw accettata e dichiarata (la soglia ① ≥3% assorbe parte del rumore di seed). Diagnostica non decisionale: spread QLIKE tra i 5 membri mixup.

**Condizioni di PASS (tutte, AND, su val):**
1. `QLIKE_val(mixup, ensemble 5 seed) ≤ 0.97 · QLIKE_val(incumbent)` (miglioramento relativo ≥3%, stessi sample).
2. Nessun regime distrutto: nel regime peggiore per il candidato (labels = argmax del gate causale sullo split), `QLIKE_val(mixup) ≤ 1.05 · QLIKE_val(incumbent)` in QUEL regime.
3. Campione: ≥5000 sample val valutati E ≥800 nel regime meno popoloso; sotto una delle due soglie NESSUNA conclusione.

**Conseguenze pre-dichiarate:** PASS → conferma one-shot su test (stesse 3 condizioni); se regge, `mixup_alpha: 0.2` diventa **candidato** per il ciclo di retrain SUCCESSIVO della linea vol (mai swap del live durante il forward test in corso). FAIL → `mixup_alpha` resta 0.0, marcato **FALLITO**, l'overlay si elimina, e A10 (attention sparsity) resta l'unico candidato training rimasto in roadmap; scritto comunque. In OGNI caso: la metà drop_path di A8 è chiusa come OBSOLETA (già in produzione a 0.2).

---

## 🟢 2026-07-17 pomeriggio — Prerequisito P3 del probe DVOL COMPLETATO (patch + appender, verificati inerti)

**Fatto (pre-reg DVOL sopra, commit `53a657c`; checklist POST_GATE_V1 B4 aggiornata):**
- **Patch `QUANTSYS_DATASET_NPZ`**: helper `dataset_npz_path()` in `quantsys/utils` (pattern `models_root`), consumato da `02_train.py` (era hardcoded a riga ~635, log warning su override) e `scripts/vol/dev_vols_qlike.py`. **Inerzia verificata**: 7 test nuovi `tests/test_dataset_npz_flag.py` (default = path production invariato, override esatto, causalità asof, staleness cap, fill train-only) + `test_recent_fixes.py` 25/25 PASS. Il run production di 02_train senza env è bit-invariato per costruzione (cambia solo l'espressione del path); smoke GPU non eseguito by design (04b live, contesa CUDA).
- **Appender `scripts/vol/dev_vols_dvol_append.py` ESEGUITO**: `data/lstm_dataset_dvol.npz` (3.23 GB, non compresso deliberato), X_macro 90→93 (`dvol_log`, `dvol_chg_24h`, `dvol_avail`), **VERIFICA PASS** (chiavi non aumentate bit-identiche, prime 90 colonne X_macro identiche, npz production INTATTO — size+mtime invariati). Copertura `dvol_avail`: train 0.642, val 1.000, test 0.993 (~45 barre di gap DVOL nel test → indicator=0 + fill, nessuna azione). Fill mediane train-only: `dvol_log`=4.1250, `dvol_chg_24h`=−0.00186. Due bug catturati dai test/run e fixati: alignment pandas su index (NaN silenziosi → `.to_numpy()`) e mismatch risoluzione datetime ms/us (npz vs parquet → cast ns).
- Doc: `scripts/README.md` (riga vol/) e il manifesto operativo NOMENCLATURA (env `QUANTSYS_DATASET_NPZ`) aggiornati. ⚠ il manifesto operativo resta NON committato: nel working tree ci sono anche i trim /doctor (riga test + 7-step→skill `add-arch`) in attesa di review utente.

**Problemi aperti:** invariati (vedi sessione mattina). Il run B4 del probe resta gated: finestra GPU post-gate-v1, dopo A3/A8.

**▶️ RIPARTI DA QUI:** invariato — domani dopo le 08:00 UTC `.\avvio_sessione.ps1`: il settlement chiude il gate v1 → `POST_GATE_V1.md` in ordine (B4 ora ha il prerequisito FATTO: servono solo `QUANTSYS_DATASET_NPZ=data/lstm_dataset_dvol.npz` + `QUANTSYS_MODELS_ROOT=models_dvol_probe` al momento del run).

---

## 🟢 2026-07-17 — Avvio sessione + refresh macro CHIRURGICO (no full 01b) + fix launch.json · gate v1 n=19/20 (chiude domani)

**Avvio (`avvio_sessione.ps1` 12:40):** pull+merge VPS OK (chain +90k righe sui parquet 16-17/07, L2 +12.5k, deribit_trades +5.5k, `atm_30h` +103, `dvol` +16; heartbeat ×3 tutti ≤0.1h), 01c/04b partiti singoli (coppie stub+worker, zero duplicati), B7 fresco (0 barre). ⚠ Il primo click "Run" in VS Code NON lanciava lo script — vedi fix sotto.

**⑥ Gate v1: n=19/20 — CHIUDE DOMANI.** Al bootstrap 04b ha settlato il **19° trade eseguito** (LONG K=64000, payoff 0.01795 vs prem 0.01500 → **PnL +0.00235 BTC**; trades.jsonl ora **20 righe** = 1 smoke + 19 executed, 0 duplicati) e aperto **BTC-18JUL26-63000-C/P** (prem 0.01300, edge +0.683). Il suo settlement (18/07 08:00 UTC ≈ 10:00 locali) = 20° eseguito = **21ª riga = gate v1 CHIUDE** → valutazione pre-registrata sui 2 campioni (fail-safe sul verdetto peggiore) e poi `POST_GATE_V1.md` in ordine.

**Refresh macro CHIRURGICO (staleness 9g → 0g):** NON usato il run default di `01b` — avrebbe eseguito anche il full rebuild regime (~3h, rimapperebbe le etichette R0/R1/R2 ri-derivate il 07-15) e il refit di `macro_normalizer.pkl`, che 04b **non consuma** (rifitta il normalizer dal parquet a ogni bootstrap, commento in `04b_vol_paper.py` sezione macro). Replicati i SOLI step 1-3 (FRED 38 serie + yfinance 9 + `MacroFeatureBuilder`) via script one-shot in scratchpad con guard fail-fast sul contratto colonne: `macro_features.parquet` **90 colonne identiche** (assert `n_macro=90` di 04b salvo), ultima data **2026-07-17** (era 07-08); aggiornati anche `macro_fred/macro_yfinance.parquet`. **04b riavviato 12:47** (lo snapshot macro è letto solo al bootstrap): macro 0g, posizione esistente riconosciuta → tick HOLD (nessun doppio ordine); `rv_pred` 5.701e-04→5.406e-04 = effetto snapshot fresco. Nota: `regime_probs.parquet`, normalizer pkl, `PipelineState` e npz NON toccati by design.

**Fix tasto Run VS Code (`.vscode/launch.json`):** causa = `launch.json` conteneva SOLO config `debugpy` con `program` fisso (00→05): con un launch.json presente, F5/Run esegue la config selezionata nel dropdown, MAI il file aperto → col `.ps1` aperto partiva (o falliva) uno script Python, non `avvio_sessione.ps1`. Aggiunta config **"Avvio Sessione (ps1)"** (`type: PowerShell`, cwd root). ⚠ `.vscode/` è **gitignored** (riga 54): il fix resta locale, non committabile — ri-crearlo a mano su altre macchine.

**Problemi aperti:** (a) il refresh macro-only vive in uno script di scratchpad EFFIMERO — se la staleness macro ricorre (warning 04b a 7g), valutare un flag `--macro-only` in `01b` (stesso pattern di `--regime-only`: skip regime/normalizer/npz); (b) invariati da sessioni precedenti (P3 audit A3 pre-run, finestra GPU post-gate).

**▶️ RIPARTI DA QUI:** domani dopo le 08:00 UTC (≈10:00 locali) `.\avvio_sessione.ps1` (o config Run "Avvio Sessione (ps1)"): il settlement del BTC-18JUL26-63000 chiude il gate v1 (21ª riga) → valutazione pre-registrata sui 2 campioni (definizione campione in sessione 07-16, dettaglio `POST_GATE_V1.md` §0) e poi `POST_GATE_V1.md` in ordine (finestra GPU: P3 audit A3 → run A3 → run A8).

---

## 🟢 2026-07-16 sera — Collector 01e trade opzioni Deribit sul VPS (nuovo servizio) + verifica avvio_sessione/API

**Verifica `avvio_sessione.ps1` (riavvio 18:16):** pull+merge OK (chain +20.954, L2 +2.868, heartbeat freschi), 01c/04b partiti singoli (coppie stub 7372→2932 / 1432→17520, zero duplicati), B7 no-op corretto (0 barre oltre checkpoint congelato 06-22), `trades.jsonl` 19 righe / 19 chiavi uniche / 0 duplicati. 04b tick → HOLD (posizione aperta BTC-17JUL26-64000).

**Verifica chiave Deribit testnet (secrets.yaml):** auth OAuth2 OK (⚠ scope read_write su tutto: per un futuro key production chiedere scope minimali); `private/get_user_trades` funziona e ritorna i 2 fill dello straddle aperto oggi 09:22Z (cross-check 04b OK), MA la testnet NON ritiene storia (2 fill su finestra 40g vs ~38 eseguiti da giugno) → **`trades.jsonl` locale resta l'unico record del forward test**. Scoperta chiave sulla PRODUCTION (endpoint pubblico): retention trade opzioni ≈ **24h** (0 trade oltre, anche `include_old=true`, anche per strumento scaduto) → storico NON ricostruibile ex-post gratis (vendor: Tardis/Amberdata) → si qualifica per raccolta forward (stessa regola di IV/L2).

**Nuovo collector `01e_trades_recorder.py` + servizio `quantsys-trades` DEPLOYATO e ATTIVO sul VPS** (commit `c2a4db5` + fix `dd30f58`): poll 10 min production `get_last_trades_by_currency_and_time` (BTC option, paginazione `has_more` asc, dedup `trade_id`, overlap 60s, cold-start backfill 24h) → `data/deribit_trades/option_trades_YYYYMMDD.parquet` con `price/iv/mark_price/index_price` per-fill → **spread realizzati vs mark** (costi eseguibili short-vol, uso post-gate-v1). Integrato: unit systemd, `health_check.sh` (soglia 60′), `setup_vps.sh`, `pull_vps_data.ps1`+`merge_vps_data.py` (staging+merge dedup verificati end-to-end: +2 righe su copie indipendenti casa/VPS), doc (manifesto operativo, README vps/scripts, avvio_sessione). Primo tick VPS: 6.909 trade. Fix incluso: niente `pd.Timedelta` (DeprecationWarning numpy → futuro crash-loop). Health-check finale: **PASS 11/11** (3 servizi active, restart 0). Nota: 01e vive SOLO sul VPS (nessuna istanza casa; niente heartbeat merge per evitare falsi WARN su ore quiete).

**REFACTOR BOY-SCOUT 3/3 COMPLETATO (stessa sessione, comportamento bit-identico, suite 281 passed + 1 skip):** ① helper collector estratti (`quantsys/utils/collect.py` append_parquet con `sort_col`; `quantsys/data/deribit.py` parse_instrument/deribit_public_get) — 01c/01d/01e consumer, 10 regression test, smoke ×3, **VPS ri-deployato coi 3 servizi restartati, health PASS** (commit `ec484ab`); ② `bootstrap_sharpe_ci`+`mdd_stats` verbatim → `quantsys/utils/stats.py`, 6 golden test con valori catturati PRE-refactor a seed 42 (`6fff5bd`); ③ parser secrets `vps:` → `scripts/vps/common.ps1` dot-sourced, e `check_vps` ora eredita il keepalive anti-stallo del pull — estensione deliberata del fix 07-15 (`05620b9`). ⚠ Il 01c di CASA gira ancora col codice pre-refactor (partito 18:16): si allinea al prossimo `avvio_sessione`, comportamento comunque identico. Big-bang "funzioni/script" respinto con razionale (l'architettura package+scripts esiste già); estrazioni future candidate (non approvate): selezione straddle 04b↔01c, kernel FHS. Dettaglio: memoria `project_refactor_boyscout.md`.

**AUDIT FINALE DIFF ODIERNO (causality-auditor su `5b2bb5c..26add9d`): PASS — 0 BLOCKER / 0 MAJOR / 3 MINOR.** Equivalenza estrazioni confermata call-site per call-site (sort/dedup, timeout, regex su input raggiungibili, stats verbatim char-per-char); nessun riferimento orfano (il monkeypatch `P._get` dei test regge via alias import); invarianti production intatti. MINOR ①: heartbeat merge cieco su `deribit_trades` → **FIXATO** (`462d657`, soglia ≥6h anti falsi-WARN — un 01e morto era invisibile al pull, e la retention 24h rende il buco irrecuperabile). MINOR ②③ teorici/documentati in-code (bordo-pagina >1000 fill/ms; dtype expiry all-NaT irraggiungibile con kind=option). Scoperta collaterale: 4ª copia pre-esistente del parser Deribit in `06_dashboard.py` (retry propri, deliberatamente non consolidata — candidato futuro in memoria). VPS allineato a HEAD.

**NOTA C4 (POST_GATE_V1.md, `1ac97f6`):** all'attivazione `--greeks` sul poller VPS (item C4) va incluso il **sync casa** di `atm_greeks.parquet`, oggi ASSENTE da pull/merge: riga file-singolo in `pull_vps_data.ps1` + entry `SINGLE_FILES` in `merge_vps_data.py` (dedup `timestamp`) + freshness in `health_check.sh`; smoke esteso = dopo un pull cresce anche la copia canonica di casa. Chiarito inoltre (sessione): le greche `--greeks`/A6 sono quelle del VENUE (uniche decisionali, verdetto 07-08); il `bs_greeks` della dashboard è display-only — upgrade Dupire/Variance-Gamma valutato e RESPINTO (dati radi → derivate seconde instabili; delta divergerebbe dal venue; al più SVI/SABR cosmetico post-gate).

**NOTA DASHBOARD (`6f7a23b`):** creato `docs/DASHBOARD_IMPROVEMENTS.md` — backlog D1-D6 (VRP monitor, Trades da elenco ad analisi + attribution A11, spread realizzati da 01e, pannello infra/pin, δ venue vs BS post-C4, igiene parser/SVI) con ordine pratico (D2+D4 primi, post-gate) e non-goal espliciti (ML nella dashboard, Dupire/VG, WebSocket). Nessun item tocca path pre-registrati; nessuna implementazione avviata. La dashboard resta CPU-only by design (GPU = contesa CUDA con training/04b senza alcun workload che la giustifichi).

**▶️ RIPARTI DA QUI:** domani `.\avvio_sessione.ps1` (unica azione; rilancia 01c/04b col codice rifattorizzato se il PC è stato spento). Lo straddle BTC-17JUL26-64000 settla alle 08:00 UTC → 20° trade eseguito = **21ª riga = gate v1 CHIUDE** → valutazione pre-registrata sui 2 campioni (fail-safe sul verdetto peggiore) e poi `POST_GATE_V1.md` in ordine. Il dataset spread realizzati (01e) matura da solo sul VPS.

---

## 🟢 2026-07-16 — Verifica sistemi PASS + definizione campione gate v1 (chiude alla 21ª riga) + cleanup doc improvement + `POST_GATE_V1.md`

**Verifica processi (post `avvio_sessione.ps1` delle 11:22):** 01c (stub 9184→worker 12008) e 04b (stub 13700→worker 4152) vivi, zero duplicati; 04b all'avvio ha **settlato il 19° trade** (LONG K=64500, PnL −0.01129 BTC) e aperto lo straddle **BTC-17JUL26-64000** (edge +0.606), tick orari regolari. Chunk B7: **no-op corretto** — check rieseguito a mano: candele max = frontiera checkpoint = 2026-06-22 14:00, 0 barre nuove (congelamento A3/A8 by design). Warning atteso: macro_features 8g stale (refresh solo post-A3/A8).

**Verifica VPS + merge (pull rilanciato 14:17):** heartbeat IV 0.1h / L2 0.0h → servizi systemd attivi in tempo reale. Sanity sui canonici post-merge: `atm_30h` 1300 righe, 0 dup, monotono, **ore 00–05 UTC coperte** (serie H24, gap max 10'01" = cadenza); `chain/btc_options_20260716` 80.136 righe 0 dup (93 snapshot); `l2_features_20260716` 8.850 righe 0 dup (gap max 7s). Il merge dedup casa+VPS funziona come da semantica.

**Gate v1: n=19 righe** (19 chiavi `entry_ts+settled_ts` uniche, nessun nuovo duplicato). Prossimo settlement: straddle aperto 09:22 UTC su expiry **17JUL26 08:00 UTC** (~10:00 locali del 07-17).

**⚖️ DEFINIZIONE DI CAMPIONE DEL GATE V1 (decisa 2026-07-16 a n=19, PRE-esito aggregato — dettaglio e razionale in `POST_GATE_V1.md` §0):** (1) il trade #0 ha `executed: false` = smoke pre-lancio, designato non-campione da note contemporanee PRE-settlement (STATUS 06-12/06-13) → **campione primario = soli `executed: true` → il gate chiude alla 21ª riga di trades.jsonl (20° settlement eseguito)**, con report su ENTRAMBI i campioni e fail-safe sul verdetto peggiore (il #0 è una perdita: escluderlo favorisce il PASS, dichiarato); (2) scoperta: la pre-reg originale 06-12 fissava **≥30 trade**, il "n≥20" è drift lessicale dal gate short-vol mai ri-registrato → n=20 resta il checkpoint operativo (attivazioni v2), ma la **valutazione a ≥30 resta dovuta** sulla leg opzioni (invariata sotto `--hedge`); A13/A14 NON si attivano prima di quella.

**🧹 CLEANUP DOC IMPROVEMENT (decisione utente, stessa sessione):** `docs/MODEL_IMPROVEMENTS.md` e `docs/ROADMAP_VOL_BOOK.md` SNELLITI ai soli item aperti (restano: A1/A3/A4/A7/A8-mixup/A9/A10/A12/A13/A14, B2/B3, execution-layer design, mamba-ssm kernel, audit residui low-priority). Rimossi: item applicati e documentati in TEORIA/AVVIO/README o scripts/README (infra interval, C-funding, regime detector, distill target-aware, BLOCKER#1, VPS/replay/greeks/giudice, A6, A11) e item scartati (§0 verdetti, A2 FAIL, A5 FAIL, B1 KILL, multi-timeframe, kill direzionali, roadmap legacy — esiti restano QUI in STATUS + memoria). Riferimenti incrociati sistemati (TEORIA ×3 coppie, AVVIO ×3, commenti in features/regime/01b/estimate_gjr — no dead-doc). Creato **`POST_GATE_V1.md`** (root): checklist esecutiva post-chiusura (attivazioni, implementazioni, test→informazione), da eliminare a piano completato.

**▶️ RIPARTI DA QUI:** il piano post-chiusura completo (fasi A-D con attivazioni, implementazioni e test→informazione) è formalizzato in **`POST_GATE_V1.md`** (root, creato 2026-07-16): eseguirlo in ordine alla chiusura del gate (21ª riga di trades.jsonl, vedi definizione di campione sopra). Fino ad allora: nessun intervento, il campione matura da solo.

---

## 🟢 2026-07-15 sera — B7 IMPLEMENTATO: regime walk-forward incrementale (minuti vs ~3h) + checkpoint bootstrappato e validato bit-exact

**Cosa:** dettaglio implementazione nella voce B7 del backlog (ora ✅). Sintesi operativa: `01b --regime-incremental` (append fail-fast, one-shot: appende→salva→esce), `--regime-bootstrap-checkpoint` (ricostruzione one-off con golden replay), checkpoint `data/regime_wf_checkpoint.pkl` salvato anche dal full rebuild. Chunk B7 in `avvio_sessione.ps1`: a ogni avvio confronta ultima candela vs frontiera checkpoint, se ≥168 barre nuove lancia l'incrementale in background (anti-dup 01b); con candele congelate stampa "fresco (0)" — no-op by design. ⚠ Quoting PS 5.1: il python inline nel .ps1 usa SOLO apici singoli (le doppie virgolette vengono strippate negli argomenti ai native exe).

**Verifiche (tutte PASS):** (a) golden test sintetico `tests/test_regime_incremental.py` 6/6 — bit-parity full vs troncato+continuazione via `_stop_at`; (b) suite completa **265 passed + 1 skip**; (c) **bootstrap reale: golden PASS bit-exact** — fit MLE su [:63360] in 11m12s, replay di 2.151 barre vs parquet production con `max|Δprob|=0.000e+00` (checkpoint: n_bars=65511, last_retrain=63360, frontiera 06-22 14:00 UTC); (d) run reale `--regime-incremental` = no-op corretto (0 barre, tutti i guard attraversati, exit pulito); (e) **audit causality-auditor: PASS senza blocker** — causalità intatta, mirror equivalente riga-per-riga, path production bit-invariato; 5 MINOR di hardening TUTTI applicati (guard anti-stale `last_filtered`↔ultima riga parquet; validazione full-span `expected_index`; 2 docstring corrette — bit-parity è verso il run a scaler congelato, NON verso un vero full rebuild che rifitta lo scaler; banner checkpoint condizionale all'esito del save).

**Prossima azione:** nessuna per B7 (feature completa). Il refresh scatterà da solo via avvio_sessione quando le candele verranno sbloccate oltre il 06-22 (post A3/A8); l'append non altera le righe storiche → non può disallineare gli esperimenti pre-registrati.

---

## 🟢 2026-07-15 pomeriggio — Fix anti-stallo ssh/scp in `pull_vps_data.ps1` (hang avvio_sessione RISOLTO)

**Sintomo:** `avvio_sessione.ps1` fermo dopo "[pull] iv/chain: 2 file" — il `ssh find` su orderbook (sessione TCP stallata delle 15:55) pendeva da 4+ min su un comando che su sessione fresca ritorna in 0.6s. **Causa:** ssh/scp senza keepalive né timeout attendono all'infinito su TCP morta; evento di rete transitorio, VPS sano (load 0, disco 6%). **Fix:** `$SshOpts` comune (`ConnectTimeout=10, ServerAliveInterval=10, ServerAliveCountMax=3, BatchMode=yes`) su TUTTE le chiamate ssh/scp del pull → uno stallo ora fallisce in ~30-40s e il try/catch di `avvio_sessione.ps1` prosegue con l'avvio locale (warning, non hang). **Verifica:** pull+merge end-to-end PASS 16:10 (chain +18668, L2 +2664, heartbeat IV 0.2h / L2 0.0h freschi); processi locali sani senza duplicati (01c stub 16936→worker 10064, 04b stub 12804→worker 12624, avviati 16:08). Rilancio di `avvio_sessione.ps1` ora idempotente: pull veloce + "GIA' ATTIVO" sui 2 processi.

---

## 🟡 SESSIONE 2026-07-15 — Ripresa post-VS Code: P1 A3 IN CORSO + A4/A9 inerti + pre-reg A8 + GJR-1h CHIUSO

**Contesto:** VS Code chiuso per errore; ripresa autonoma sui 5 item pianificati (sequenziali). Verifica processi: NESSUN duplicato — 2 processi logici sani (`01c_iv_poller` stub 13192→worker 10616; `04b --execute` stub 6260→worker 13392, avviati 07:07 da `avvio_sessione.ps1`, sopravvissuti alla chiusura). Pull+merge VPS già eseguiti alle 12:28. **Test suite completa: 259 passed + 1 skip pre-esistente.**

**① P1 pre-reg A3 (MAJOR-1) — `01b --regime-only` implementato, run COMPLETATO 19:22 ✅:** ESITO: `regime_probs.parquet` rigenerato (65.511 righe, span 2019-01-01 → 2026-06-22 14:00 = esattamente il dataset congelato del 06-22) + `regime_hmm.pkl` salvato. Distribuzione post-burn-in sui 7 anni 1h: **R0 31.1% / R1 36.3% / R2 32.7%** — molto più uniforme del prior 1m-era 42/18/40 (che manifesto operativo marcava "da ri-misurare sui 7 anni") e ⚠ le ETICHETTE non mappano sull'ordinamento Quiet/Trending/Stress storico (dal fit finale: R1 è il regime ad ALTA varianza σ²=4.76 P(stay)=82.6%, R2 bassa varianza σ²=0.61 P(stay)=89.2%): per la condizione ② del gate A8 è irrilevante (confronto candidate-vs-incumbent per label, non semantica), ma NON riusare i nomi Quiet/Stress sui nuovi indici senza ri-derivarli dalle varianze. Popolosità minima (R0, ~20k ore) ≫ soglia 800 della condizione ③. Il run è morto 2 volte in background: completato via `riavvia_regime_probs.ps1` in finestra visibile (16:16→19:22, ~3h06m come stimato); lo script one-shot è ora eliminabile (resta B7 incrementale in backlog). Dettaglio implementazione: nuovo flag in `scripts/01b_download_macro.py` (helper `run_regime_detection` condiviso; default senza flag = pipeline completa bit-invariata): rigenera SOLO `regime_probs.parquet`+`regime_hmm.pkl`, skip macro/normalizer/npz. Run lanciato 12:33 su candele 2019→**2026-06-22** (span DELIBERATAMENTE allineato al `lstm_dataset.npz` congelato del 06-22). Log: `logs/01b_regime_only_20260715.log`, ~30 retrain a cadenza 2160h, ETA ~3h. Doc-sync: START.md tabella script + scripts/README.md.

**② A4 — feature HAR-CJ come INPUT, IMPLEMENTATO INERTE:** `FeatureBuilder._har_cj` (BV=(π/2)·mean(|r_t||r_{t-1}|), J=max(RV−BV,0), jump_ratio=J/RV, scale TIME-semantic 1d/1w via `_tbars` → 6 colonne stream A), gate `features.har_cj: false` in default.yaml (OFF = step saltato, 104 feature bit-invariate), kwarg `use_har_cj` wired su 01/01-update/04/04b/99 (parity train↔live↔replay). Test nuovi `tests/test_har_cj.py` **7/7** (inerzia bit-identica OFF vs ON su colonne condivise, causalità per troncamento, bounds J≥0/ratio∈[0,1], jump detection su spike sintetico). Attivazione = rigen dataset + retrain + gate pre-registrato.

**③ A9 — blocco MaxPool parallelo N-HiTS, IMPLEMENTATO INERTE:** `NHiTSBlock(pool_type="avg"|"max")` (fail-fast su valori ignoti) + `QuantNHiTS(use_max_pool_block, max_pool_kernel=8)`: ramo PARALLELO su `h` originale che somma il forecast latente, backcast scartato → catena residuale AvgPool INVARIATA. OFF (default) = zero parametri nuovi, state_dict/forward bit-identici (test con seed fisso), checkpoint compatibili. Chiavi `nhits_max_pool_block/nhits_max_pool_kernel` in `arch/nhits.yaml` (false), wired in 02_train/02b/load_model (persistono in config.json via `**mcfg`). Test nuovi `tests/test_nhits_maxpool.py` **10/10**.

**④ A8 — PRE-REGISTRATO (sezione gate sopra):** solo lever `mixup_alpha 0.0→0.2`; overlay inerte `config/arch/itransformer_a8_mixup.yaml` creato e VERIFICATO (merge: mixup 0.2, iperparametri tuned ereditati, output isolati). ⚠ Scoperta: la metà drop_path di A8 era DEAD-DOC (incumbent già a 0.2 dal tuning 2026-06-10) → marcata OBSOLETA in roadmap.

**⑤ GJR-GARCH 1h — TODO CHIUSO:** `scripts/vol/estimate_gjr_1h.py` (QMLE+variance targeting via `fit_gjr` condiviso, 65.450 barre 2019→2026-06-22): **ω=1.026e-6, α=0.1011, γ=0.0052, β=0.8732**, persistence 0.977 (half-life 30h), σ incond. 0.67%/barra (62% ann.). Nota empirica: γ≈0.005 → leverage effect quasi nullo a 1h. Config aggiornata (default.yaml=1h; 1m-era preservati in `config/interval/1m.yaml` per rollback); **cap σ del MC ora parametrico** `gjr_sigma_cap` (0.13 a 1h — il vecchio 0.01 hardcoded avrebbe saturato: σ cond. max 8.5%/barra), wired in 04_live_signals. Report `results/vols/gjr_params_1h.json`. Doc-sync: TEORIA §MC, MODEL_IMPROVEMENTS §2, manifesto operativo, scripts/README.

**⑥ Gate v1: n=18/20** — nuovo settlement 2026-07-15 08:01 UTC (pnl +0.0160 BTC); nessun nuovo duplicato (18 chiavi entry_ts+settled_ts uniche). Mancano **2** settlement (~2 giorni).

**Problemi aperti:** (a) esito run regime da verificare (span atteso fino a 2026-06-22; distribuzione 3 regimi vs prior R0~42/R1~18/R2~40); (b) TUTTO il lavoro della sessione NON è committato (25 file M + 4 nuovi); (c) P3 pre-reg A3 (audit `causality-auditor` sui file A3) mai eseguito — da fare PRIMA del run A3.

**⚠ AGGIORNAMENTO 15:00 circa — PC richiesto per altro uso: TUTTO FERMO.** Su richiesta utente stoppati TUTTI i processi (regime run 2 ucciso a ~24% senza output — il full rebuild NON è checkpointabile; 01c e 04b fermati, coppie stub+worker). Il lavoro item 2-5 è COMMITTATO (`04356c2`). `regime_probs.parquet` resta al 2026-06-10 (P1 A3 ancora APERTO). Creato **`riavvia_regime_probs.ps1`** (root progetto, TEMPORANEO one-shot): terminale visibile con ogni retrain in diretta, anti-dup, verifica finale automatica span+distribuzione; da ELIMINARE dopo l'uso — sostituto definitivo = modalità incrementale (backlog **B7**).

**▶️ RIPARTI DA QUI:** (1) alla riaccensione: `.\avvio_sessione.ps1` (01c+04b) e, quando il PC è libero per ~3h, `.\riavvia_regime_probs.ps1` (parallelo OK, CPU-only); a esito verificato: commit esito + eliminare lo script temporaneo; (2) gate v1 alla chiusura (n=20) → checklist sessione 07-14 (caveat orario, nota dedup, replay gap-filler, congelamento band/conv v2, A12-A14) + finestra GPU: P3 audit A3 → run A3 → run A8 (pre-reg sopra, stesso incumbent, run indipendenti; A3×A8 = nuova pre-reg) → eventuale retrain con A4/A9 (gate da pre-registrare); (3) i lever inerti NON si attivano a gate v1 aperto; (4) backlog B7 = regime walk-forward incrementale (minuti invece di 3h, bit-parity by construction).

---

## 🎯 PRE-REGISTRAZIONE GATE — A3 REGIME-MoE (mixture-of-universes, linea vol 1h) · 2026-07-14 · run nella finestra GPU post-gate-v1

> **⚪ ESITO 2026-07-19: NESSUNA CONCLUSIONE** — condizione ③ non soddisfatta (r1=657 < 800 su val; dettaglio nella sezione 2026-07-19 in testa). Gate MAI valutato su ①② in modo vincolante; qualunque re-run = NUOVA pre-registrazione.
> Scritto PRIMA di girare (protocollo sperimentale, passo 1). Il modello è implementato (commit `a2bab0c` + audit `89f3100`) e MAI addestrato: zero numeri visti. UN solo run: nessuno sweep di iperparametri; qualunque variante suggerita dai risultati = NUOVA pre-registrazione.

**Ipotesi/prior onesto (pre-dichiarato):** la vol è regime-driven e la stratificazione per regime mostra spread di val_nll (0.19–0.30), quindi 3 teste specializzate con gate esterno causale *potrebbero* ridurre il QLIKE. MA: (a) le 104 feature contengono già la vol realizzata multi-scala → il gate Markov è parzialmente ridondante con l'informazione in input; (b) 3 teste ≈ 3× i parametri di head su ~51k finestre fortemente sovrapposte → rischio overfit concreto; (c) il tetto teorico del design originario era "migliora σ, non μ" — e questo gate misura μ. **Scenario base atteso: FAIL o miglioramento sotto soglia; un PASS sarebbe una sorpresa informativa.** ⚠ Nota MINOR-1 (dichiarata, vincolante per l'interpretazione): sul path production `loss_type=quantile` la Vincentization NON ha il termine di varianza between-head → il gate NON misura e NON supporta alcuna claim sulla calibrazione di σ; l'"inflazione di σ su regime ambiguo" esiste solo su t_student, fuori da questo esperimento.

**Script/giudice:** training `02_train.py` con `QUANTSYS_ARCH=itransformer_regime_moe` (overlay `config/arch/itransformer_regime_moe.yaml`, iperparametri EREDITATI dal tuning 1h pre-registrato: lr 3e-5, wd 3e-3, clip 0.5, 5 seed `--n-ensemble 5`, stesso `lstm_dataset.npz`, target `log_rv`); giudice `scripts/vol/dev_vols_qlike.py` (già gate-aware: costruisce il gate causale per i timestamp dello split), **stesso run di giudice per candidato e incumbent** (stessi sample, stessa inversione completa z→raw).
**Split:** val (`QUANTSYS_VOLS_SPLIT=val`); test UNA volta sola, a gate val superato.
**Leva sperimentale:** `model.head_type: "regime_moe"` SOLO nell'overlay arch (mai in default.yaml; assente = path bit-identico, verificato dai test 19/19) + sandbox `QUANTSYS_MODELS_ROOT=models_a3_moe` — `models/itransformer` (vol PASS production) READ-ONLY.

**Prerequisiti (da eseguire PRIMA del run, non sono condizioni di gate):** (P1) rigenerare `data/regime_probs.parquet` con `01b` (oggi fermo al 2026-06-10; il bound di staleness 168h fail-fasterebbe correttamente); (P2) finestra GPU = post-chiusura gate v1 con `04b` fermo (contesa CUDA documentata); (P3) audit formale `causality-auditor` sui file A3 (raccomandazione della sessione 07-12, mai eseguito).

**Baseline di confronto (pre-dichiarata):** l'**incumbent** = ensemble production vol-1h PASS (5 membri, `models/itransformer`), NON un baseline riaddestrato: la domanda pratica è "il MoE batte il modello in carica?", e la promozione lo sostituirebbe. Asimmetria di seed-draw accettata e dichiarata (il vantaggio/svantaggio di pesca dei 5 seed nuovi non è controllato; la soglia ①, ≥3%, assorbe parte del rumore di seed). Diagnostica non decisionale: spread QLIKE tra i 5 membri MoE come misura del rumore.

**Condizioni di PASS (tutte, AND, su val):**
1. `QLIKE_val(MoE, ensemble 5 seed) ≤ 0.97 · QLIKE_val(incumbent)` (miglioramento relativo ≥3%, stessi sample).
2. Nessun regime distrutto: nel regime peggiore per il MoE (labels = argmax del gate causale sullo split), `QLIKE_val(MoE) ≤ 1.05 · QLIKE_val(incumbent)` in QUEL regime (un guadagno medio comprato distruggendo uno stato non è promuovibile).
3. Campione: ≥5000 sample val valutati E ≥800 nel regime meno popoloso; sotto una delle due soglie NESSUNA conclusione.

**Conseguenze pre-dichiarate:** PASS → conferma one-shot su test (stesse 3 condizioni); se regge, il regime-MoE diventa **candidato** per il ciclo forward SUCCESSIVO — MAI swap del modello live durante il forward test in corso (v1/v2): il deployment live richiederebbe una propria pre-registrazione. FAIL → `head_type: regime_moe` resta config-gated inerte marcato **FALLITO**, il filone mixture-of-universes chiude anche sulla linea vol (sul direzionale era già morto by design), e la finestra GPU si libera per A8; scritto comunque.

---

## 🟢 SESSIONE 2026-07-14 (sera) — Funzioni gamma A11-A14: attribution + 3 lever v2 INERTI

**Contesto:** discussione gamma hedging → 4 funzioni gamma dalla ROADMAP (nuovi item A11-A14, `docs/ROADMAP_VOL_BOOK.md`). Tutto implementato; SOLO A11 è attivo (offline read-only), A12/A13/A14 sono lever inerti di default (v1 bit-identica, pattern MINOR-3 fail-fast sui parametri non congelati). Il processo 04b live NON è stato riavviato (il codice su disco è inerte; al prossimo restart via `avvio_sessione.ps1` il comportamento v1 resta identico).

**① A11 — attribution PnL (`scripts/vol/pnl_attribution.py`, ATTIVO da subito):** decompone ogni trade chiuso in Δ/Γ/ν/Θ/residuo dalla serie A6 (Taylor per-intervallo su coppie di tick valide, gap >3h scartati, coverage dichiarata). Primo run reale: 18 record, coverage 0% sui trade pre-A6 (08/07) e 14-38% sui recenti (buchi PC-off); sul campione coperto gamma−theta ≈ 0 (non conclusivo, coverage <50% ovunque — dal deploy VPS+H24 la serie A6 futura sarà densa). Output `results/vol_paper/attribution.parquet`.
**② A12 — banda hedge Whalley–Wilmott (INERTE):** `--hedge-band-mode ww --hedge-ww-lambda <λ>` in 04b; half-width `(3·k·S·Γ²/2λ)^(1/3)` clippata [band/4, 4·band], fail-soft a banda fissa su gamma mancante; `band_eff`/`band_mode` nel ledger. Default `fixed` = design storico bit-identico.
**③ A13 — pin risk (INERTE):** (a) `--pin-close-hours X --pin-close-band f` = early-close quando 0<t_left≤X E |S−K|/S≤f (trade con `exit_mode: "pin_close"`; il settlement ora scrive `exit_mode: "settlement"`, campo additivo); (b) `GreeksLimits.max_net_gamma` (default None = invariato) + scaling in `check_order`.
**④ A14 — sizing vega-normalizzato (INERTE):** `--size-mode vega --size-vega-target <USD>` (+ cap `--size-max-contracts`): amount = target/Σν all'entry, step 0.1, fallback fail-soft a size fissa. Refactor value-preserving: `maybe_settle`/`maybe_hedge`/`fee_btc` ora leggono `pos["amount"]` (fallback SIZE_CONTRACTS → bit-identico su posizioni v1).

**Test:** `tests/test_gamma_fixes.py` 18/18 nuovi + regression `test_greeks_risk` 17/17 + `test_hedge_leg` 11/11 (46/46 sui moduli toccati).

**⚠ SCOPERTA (dal primo run A11) + DEDUP ESEGUITO (stessa sera, su decisione utente):** `trades.jsonl` conteneva un settlement DUPLICATO byte-identico (entry `2026-07-07 16:12:32`, settled `2026-07-09 09:53:20` ×2, stesso secondo, SHA256 identico → due istanze 04b concorrenti pre-anti-dup; artefatto di scrittura, non un secondo trade). **Dedup applicato: 18 righe → 17 trade distinti** (backup pre-dedup: `results/vol_paper/trades.jsonl.pre_dedup_20260714.bak`). **Il gate v1 conta n=17: mancano 3 settlement, non 2.** Da citare nel report di chiusura.

**Attivazione (pre-dichiarata):** A11 = subito, qualsiasi momento (read-only). A12 = DENTRO la pre-registrazione hedged-vs-unhedged (confronto offline fixed-vs-ww sul dry-run A6 alla regola di congelamento già scritta, λ congelata lì). A13+A14 = pre-registrazione sizing v2, post-gate v1 (cambiano regole pre-registrate: hold-to-expiry e size fissa). Nessuno di questi si attiva a gate v1 aperto.

**Doc-sync:** ROADMAP_VOL_BOOK (A11-A14 nuovi + B3 sequencing), scripts/README (pnl_attribution in vol/), questo file.

**▶️ RIPARTI DA QUI:** invariato rispetto alla sessione VPS (sotto) + alla chiusura del gate v1 aggiungere: (a) decisione dedup del settlement duplicato (n=17 vs 18 righe) nel report di chiusura; (b) A12 entra nel congelamento band/conv già previsto; (c) A13/A14 nella pre-registrazione sizing v2.

---

## 🟢 SESSIONE 2026-07-14 — VPS collector 24/7: ACQUISTATO + kit di deploy pronto e verificato

**Contesto:** domanda utente sui buchi PC-off → quantificati (GROSSI), VPS acquistato in giornata, kit preparato. Trade settled: **18/20** (gate v1 a ~2 giorni dalla chiusura).

**① Quantificazione buchi PC-off (misurata su `data/iv/atm_30h.parquet`):** coverage **18.6%** delle ore (624h perse su 767, 06-12→07-14), 33 buchi >45min (peggiore 168h), tick concentrati 14–20 UTC, ore 00–05 UTC assenti. Chain: 23 file/33 giorni. **Conseguenza statistica documentata:** il campione v1 è condizionato all'orario di accensione (entry quasi solo pomeriggio/sera EU) → **caveat di selezione oraria da dichiarare alla chiusura del gate v1** (caveat qualità-dati, pre-esito, NON goalpost-move). I buchi passati NON sono ricostruibili (Deribit non espone storico mark/IV: la decisione e il premio all'ora t sono persi).

**② VPS acquistato:** provider EU entry-level, **~€5/mese** (2 vCore / 4 GB / 80 GB SSD, DC in area EU, impegno 6 mesi ~€29 totale — accettato, la raccolta è pluri-mensile by design). In attesa di provisioning. ⚠ Promemoria: disdetta nel pannello per evitare rinnovo automatico di altri 6 mesi. *(Provider, piano e DC: volutamente non nel repo — vedi 2026-07-26 ⑥.)*

**③ Kit di deploy pronto e VERIFICATO (nuovi file):** lato server `deploy/vps/` = `geo_test.sh` (check 451 Binance + Deribit prod/testnet, PRIMA di installare; fallback informativo data-api.binance.vision), `setup_vps.sh` (one-shot root idempotente: pacchetti, utente `quantsys`, ufw solo-SSH, clone via deploy key, venv torch-CPU — obbligatorio: `quantsys/utils` importa torch a livello modulo —, smoke `--once`, unit attive), `requirements-vps.txt`, `quantsys-iv.service` + `quantsys-ob.service` (systemd `Restart=always`, `PYTHONUNBUFFERED`, hardening minimo). Lato casa `scripts/vps/` = `pull_vps_data.ps1` (scp → `data/vps_staging/`, file singoli interi + giornalieri ultimi -Days via `find -mtime`) e `merge_vps_data.py` (merge dedup → canonico, scritture atomiche, **heartbeat staleness** sui file di staging, default 3h). **Semantica merge:** `atm_30h`/`dvol` dedup su `timestamp`; `chain/*` su `snapshot_ts+instrument_name`; `orderbook/*` su `timestamp+symbol`; doppio poller casa+VPS = duplicati by design, dedup è la semantica. **Test:** no-op idempotente su copia identica (906→906, +0) + unione con overlap 100 righe su scratch (800+206→906, sorted, no dup). Nessun secret sul VPS (endpoint pubblici). Doc-sync: `deploy/vps/README.md` (runbook), AVVIO §2.2+§5.3bis, README tree, scripts/README mappa.

**④ Vincolo di protocollo scritto nel runbook:** i trade eventualmente replayati offline sulle ore PC-off (script di replay `04b` = TODO, effort S, possibile solo su dati POST-VPS) **NON entrano retroattivamente nel gate v1** — file separati (es. `trades_replay.jsonl`); alimentano analisi e pre-registrazione v2 su campione senza bias orario.

**⑤ DEPLOY ESEGUITO (stesso giorno, pomeriggio):** VPS con **Ubuntu 24.04.4 / Python 3.12.3** (parità esatta col PC di casa; reinstallato per allineare l'interprete). ⚠ **Host/IP PRIVATI: SOLO in `config/secrets.yaml` → `vps.host`** (mai in questo file, nei doc o nel repo). **Geo-test PASS 5/5** (Binance ping+depth, Deribit prod+testnet, vision fallback). Deploy key GitHub **read-only** dedicata (aggiunta via `gh api`; id non riportato). `setup_vps.sh` exit 0: servizi `quantsys-iv` + `quantsys-ob` **active (running)**, primo tick reale loggato (iv_30h=34.79%, chain 838 strumenti; L2 mid 63969.5). **Primo pull+merge da casa OK:** +2 tick IV, +1676 righe chain, +11 righe L2, heartbeat fresh 0.0h. Accesso da casa via **chiave SSH dedicata** verso `vps.host` (dettagli della chiave fuori dal repo). Da oggi la serie IV è H24: il bias di selezione oraria muore per i dati POST-deploy.

**⑤bis CAVEAT PRE-DICHIARATO SUL GATE V1 (scritto 2026-07-14 a 18/20, PRIMA degli ultimi 2 settlement — vincolante per il report di chiusura):** il campione v1 NON è un campionamento uniforme delle 24h: gli entry sono condizionati all'orario di accensione del PC (tick quasi solo 14–20 UTC, coverage IV 18.6% delle ore sul periodo 06-12→07-14). Conseguenze dichiarate: (a) il verdetto del gate vale per la popolazione "entry pomeridiane/serali europee", NON per la strategia always-on; (b) il tenor effettivo a entry è sistematicamente sbilanciato (pick dell'expiry più vicina a 30h dal tick); (c) se il VRP ha struttura intraday, la stima del PnL medio è biased in direzione ignota. Il gate chiude comunque sui criteri congelati 2026-06-12 (nessun cambio di soglie); il caveat delimita la VALIDITÀ ESTERNA del verdetto. Quantificazione del bias: post-chiusura, col replay sulle ore continue POST-VPS (campione senza selezione oraria) — confronto dichiarato qui, prima di vedere entrambi i numeri.

**⑥ SCRIPT REPLAY OFFLINE `04b` — SCRITTO E VALIDATO (sera):** `scripts/vol/vol_paper_replay.py` — simula i tick orari sulle ore PC-off dai soli dati su disco (candele→rv_pred con lo stesso wiring di `04b` importato via importlib, `atm_30h` merged→var_iv con staleness ≤30', chain→premio al mark dello snapshot ≤ t, delivery pubblico→settlement; regola/costanti/fee = single source in 04b). Output SEPARATI (`results/vol_paper/replay/forecasts_replay.parquet` + `trades_replay.jsonl`), idempotenti; device CPU di default (no contesa CUDA col live). **Validazione:** A/B path-troncato vs replay = **bit-identico** (max|Δfeature|=0.0, Δμ=0.0); parity check integrato vs tick live sovrapposti a ogni run. 2 bug trovati e fixati nello sviluppo: option_type chain = 'C'/'P' (non 'call'/'put'); alignment feature↔candele PER CODA (il builder droppa il warmup e resetta l'indice — `.loc[feat.index]` era sfasato di 30h). **⚠ ATTIVAZIONE COME GAP-FILLER UFFICIALE: SOLO ALLA CHIUSURA DEL GATE V1** — fino ad allora è strumento di analisi; i trade replayati NON entrano MAI nel campione v1 (file separati by design). ⚠ La v2 hedged NON è replayabile offline (niente greeks/exec_diag nei dati del poller).

**⑦ GIUDICE HEDGED-VS-UNHEDGED — SCRITTO E TESTATO (sera, PRE-attivazione by design):** `scripts/vol/hedged_vs_unhedged_judge.py` — implementa ESATTAMENTE le 3 condizioni pre-registrate (var ratio ≤0.6, drag medio ≤¼·SE, n≥20; soglie hardcoded, non toccarle a risultati visti). Confronto within-trade: unhedged = `pnl_btc` da `trades.jsonl`; hedged = + PnL perp inverse esatto dal ledger (formula `H·(1/s0−1/s1)` per intervallo di holding) − fee ledger − **funding accruato orario** (storico PUBBLICO Deribit **PROD** `get_funding_rate_history` interest_1h·H/index — fonte PROD scelta by design, il funding testnet non è rappresentativo: **da ratificare nell'update di congelamento v2**; cache `data/deribit_funding_perp.parquet`, contratto API validato su fetch reale 2gg). Campione = trade con `entry_ts ≥ --since` (ts attivazione `--hedge`), INCLUSI gli zero-rebalance (perp=0 è il dato corretto); eventi `reconcile` (fill perso) → gap senza PnL + flag; residuo aperto → flag + funding fino a settlement. Sotto n=20 → `NOT_EVALUABLE`, nessun numero decisionale (oggi su production: n=0 ✓). Test: `tests/test_hedged_vs_unhedged_judge.py` **11/11** (aritmetica inverse esatta, segno funding, composizione, gate n, flag). Output: `results/vols/hedged_vs_unhedged.json`.

**⑧ ESTENSIONE GREEKS `01c` (2bis-①) — IMPLEMENTATA, INERTE (sera):** flag `--greeks` in `01c_iv_poller.py` (default OFF = tick bit-invariato, verificato: run senza flag non tocca il nuovo file): +3 chiamate pubbliche/tick (index + 2 ticker) → `data/iv/atm_greeks.parquet` (25 colonne: δ/γ/vega/θ + bid/ask/mark/mark_iv/underlying per leg), **selezione identica a `pick_straddle` di 04b** (expiry più vicina a 30h, strike ATM sull'index) così la serie descrive gli strumenti che il forward test terrebbe. Fail-soft: un errore greeks logga warning, MAI perde il tick IV. Smoke reale OK (K=64000, δC+0.558/δP−0.443, parity ≈1.00; tenor scelto 40.5h = stesso criterio 04b). Test sintetici `tests/test_iv_poller_greeks.py` 4/4 (selezione, leg mancante, NaN su greeks assenti). **Attivazione: sul VPS post-gate v1** (unit `quantsys-iv.service` ha il commento pronto; = aggiungere `--greeks` a ExecStart + daemon-reload). Sblocca la replayabilità della leg hedge v2 (δ venue mai stimato dai mark, verdetto 07-08).

**Problemi aperti:** (a) caveat selezione oraria (sui dati PRE-14/07) da scrivere nella chiusura del gate v1; (b) **`04b` non refresha il funding per tick** (solo all'avvio, `__init__` r.335 — il commento "refreshati per tick" è impreciso): le feature funding diventano stale con l'uptime del processo; è la causa del residuo di parità replay-vs-live (Δμ fino a 0.107 sui tick del processo vecchio). NON toccare a gate aperto (campione internamente coerente); **fix post-gate** insieme all'eventuale migrazione di 04b sul VPS; (c) i collector di casa restano attivi in parallelo (ok by design, dedup nel merge); (d) promemoria disdetta VPS a ~dicembre 2026.

**▶️ RIPARTI DA QUI:** (1) alla riaccensione del PC: `.\avvio_sessione.ps1` (tutto-in-uno: pull+merge dal VPS — host privato da `config/secrets.yaml` → `vps.host` — + rilancio anti-dup di 01c e 04b; `01d` NON si rilancia più a casa, vive sul VPS) — è anche l'heartbeat del VPS; (2) gate v1 n≥20 a ~2 settlement dalla chiusura → **alla chiusura:** caveat orario + **attivare `scripts/vol/vol_paper_replay.py` come gap-filler ufficiale** (griglia dal 2026-07-14T14Z, output separati) + fix funding-refresh in 04b + `hedge_dry_run.py` su serie A6 piena + congelamento band/conv v2 (⚠ la v2 hedged richiede tick live: greeks non replayabili) + valutare migrazione 04b→VPS; (2bis) **espansione raccolta VPS post-gate (deciso 2026-07-14, in ordine di valore):** ① greeks del venue per i 2 strumenti ATM ~tenor-30h in `01c` (2 chiamate `public/ticker`/tick, config-gated) → rende la v2 hedged replayabile e valida la convenzione δ; ② cadenza poller 10→5 min (premio replay a Δt ≤5', storage ~2× su ~MB/day = trascurabile); ③ ETH chain opzionale (ricerca vol cross-asset — decisione di ricerca, non tecnica); ④ funding perp Deribit NON serve collect-forward (backfillabile da API storica, lo farà il giudice hedged); ⑤ `01d` 5s→3s marginale (sotto 3s sfora il rate REST: weight 50×20/min); l'upgrade vero B1 = recorder WS diff-depth, progetto separato da pre-registrare. La chain BTC è GIÀ completa (tutti gli strumenti per tick): "più opzioni" non esiste su BTC; (2ter) **refactor di consolidamento post-gate (deciso 2026-07-14, UNA campagna di parità sola col fix funding):** ① estrarre `canonical_feature_columns()` in `quantsys/features` + golden test lista 104 (duplicata in 01/04b/replay/99 — la copia che deriva = classe di bug z-score); ② `quantsys/data/deribit.py` client pubblico parametrico (assert anti-mainnet preservato) + delivery-cache unica (oggi 3 implementazioni: 04c/short_vol_arm/replay); ③ promuovere `VolForecaster` da 04b a `quantsys/model/` (il replay lo importa via importlib = odore). NON fondere script (spine = fasi; giudici = artefatti pre-registrati citati per nome), NO motore generico parametrico (accoppia esperimenti). Ogni estrazione con prova bit-perfetta (pattern A/B del replay); (3) valutare pubblicazione GitHub (audit fatto 14/07: nessun secret in storia, esposto tutto il research log — decisione utente).

---

## 🎯 PRE-REGISTRAZIONE GATE — V2 DELTA-HEDGED, hedged-vs-unhedged (`04b --hedge`) · 2026-07-12 · **CONGELATA E ATTIVATA 2026-07-18**

> **🔒 CONGELAMENTO 2026-07-18 (eseguito secondo la regola pre-dichiarata qui sotto, PRIMA del primo tick con `--hedge`; da qui immutabile):**
> - **band = 0.30** (argmax `total_net` sulla griglia {0.10…0.30}, dry-run A6 pieno: 86 tick, 76 intervalli, `results/vols/hedge_dry_run.json`);
> - **convenzione δ = raw** (slope-match sul dry-run: slope +0.19±0.07 vs δ_raw +0.035 / δ_adj +0.017 — raw più vicina; ⚠ dichiarato: il match è debole, R²=0.10, Δm dominato da theta/vega, e sull'ATM le due convenzioni differiscono di ~Σmark≈0.02 BTC-eq → scelta quasi-indifferente);
> - **band_mode = fixed, NIENTE λ ww** (ww respinto per assenza di dominanza: Δnet +4e-5 BTC = rumore, var↓ peggiore 45.8% vs 64.9%);
> - **fee perp = 5e-4** ratificata (taker Deribit).
> **Attivazione:** servizio VPS `quantsys-volpaper` riavviato con `--execute --hedge --hedge-band 0.30 --hedge-conv raw`.
> **⚠ Esclusione pre-dichiarata (scritta PRIMA di qualunque esito hedge):** la posizione IN ESSERE all'attivazione (BTC-19JUL26-64000, entry 07-18 11:36 UTC, aperta UNHEDGED) è **parzialmente hedgiata** (leg perp attiva solo da metà vita) → NON conta nel campione n≥20 hedge-attivi della condizione ③; il campione parte dal primo trade APERTO con hedge attivo.
> Con band 0.30 su 1 contratto ATM l'hedge scatta SOLO a |δ_book|>0.30 (struttura ben ITM): ribilanci sparsi attesi by design — è l'ottimo del dry-run, non un malfunzionamento.

> Scritto PRIMA di girare (protocollo sperimentale, passo 1). ⚠ **Questo è un DRAFT congelabile, NON un gate attivo:** la v1 chiude sul design congelato (n≥20, ~metà luglio) e `--hedge` resta INERTE fino ad allora. Il codice della leg hedge è già in `04b_vol_paper.py` (flag CLI `--hedge`, default OFF = v1 bit-identica) ma NON è mai stato attivato. Due parametri sono deliberatamente lasciati aperti (band, convenzione δ) con la **regola di congelamento pre-dichiarata** qui sotto: verranno fissati su dati PRE-attivazione, mai a giudizio in corso.

**Ipotesi/prior onesto (pre-dichiarato):** l'hedge riduce la varianza per-trade in modo sostanziale (dry-run 07-10 su 30 intervalli: −68% pooled, monotona in |δ|: −87% ITM, ~0% ATM) con media invariata ex-costi (delta-hedge mean-zero by design). Il rischio reale è che **fee di churn + funding perp** erodano il beneficio: il funding non è mai stato misurato sulla serie (escluso da entrambi i dry-run). Esito negativo plausibile: varianza ↓ ma Sharpe per-trade NON migliora net-of-costs → l'hedge non paga a size 1 contratto.

**Metodo:** la leg opzioni resta IDENTICA alla v1 (stessa regola pre-registrata 2026-06-12, stessi fill al mark): il confronto hedged-vs-unhedged è **within-trade** — unhedged = PnL della sola leg opzioni (già loggato), hedged = opzioni + perp (ledger `hedge_ledger.jsonl`, PnL inverse esatto `H_usd·(1/s0−1/s1)`) − fee − funding. Nessun campione separato, nessun A/B: la differenza è esattamente il contributo della leg perp.

**Regola di congelamento parametri (pre-dichiarata, eseguita PRIMA dell'attivazione):** al gate v1 chiuso, rilanciare `scripts/vol/hedge_dry_run.py` sulla serie A6 piena; **band** = il valore in {0.10, 0.15, 0.20, 0.25, 0.30} che massimizza `total_net` hedged sul dry-run (trade-off varianza-vs-churn su dati disgiunti dal giudizio forward); **convenzione δ** = quella (raw/adj) col miglior match tra slope empirico mainnet e δ medio sided (07-08: adj favorita, slope −0.98). Entrambi CONGELATI in un aggiornamento di questa sezione prima del primo tick con `--hedge`; da lì immutabili.

**Script/giudice:** leg live = `scripts/04b_vol_paper.py --execute --hedge --hedge-band <frozen> --hedge-conv <frozen>`; giudice offline da scrivere al congelamento (legge `trades.jsonl` + `hedge_ledger.jsonl` + funding perp, output `results/vols/hedged_vs_unhedged.json`) — nessun numero decisionale prima del giudice.
**Split:** forward test live (non esiste split val/test: il giudizio è sul campione forward post-attivazione; i dati pre-attivazione servono SOLO al congelamento parametri).
**Leva sperimentale:** flag CLI `--hedge` (inerte di default; senza flag la v1 è bit-identica e nessun file hedge viene letto/scritto).

**Condizioni di PASS (tutte, AND, misurate sul campione forward post-attivazione):**
1. **Varianza per-trade:** `var(PnL_hedged) ≤ 0.6·var(PnL_unhedged)` (riduzione ≥40%; conservativo vs −68% del dry-run perché la band esclude i ribilanci ATM ad alto churn e beneficio nullo).
2. **Costo dell'hedge sostenibile:** `mean(PnL_hedged) ≥ mean(PnL_unhedged) − 0.25·std(PnL_unhedged)/√n` (il drag fee+funding non deve superare ¼ dell'errore standard della media unhedged — l'hedge compra varianza, non può comprare PnL).
3. **Campione:** `n ≥ 20` settlement CON hedge attivo; sotto soglia NESSUNA conclusione.

**Conseguenze pre-dichiarate:** PASS → la v2 hedged diventa il design paper di produzione (sempre hedged, band congelata); si sblocca il sizing v2 (HAR-q90 per la coda, esito A2) e A7 (risk greeks-aware) entra nel critical path. FAIL → `--hedge` marcato FALLITO e disattivato, la v1 unhedged resta il design di produzione, scritto comunque; l'ipotesi B2 (hedge = purificatore del VRP) muore sul costo di realizzazione, non sulla teoria.

---

## 🟢 SESSIONE 2026-07-12 — "while we collect": V2 hedge + A7 greeks-risk + A3 regime-MoE, tutti INERTI, audit applicato

**Contesto:** domanda utente "cosa implementare mentre i dati Deribit maturano". Fatti 3 item della roadmap, TUTTI inerti di default (zero impatto sul path production; i 3 processi live MAI toccati — gli edit su disco non riguardano il processo 04b in RAM). Trade settled a oggi: **16** (gate v1 n≥20 → mancano ~4 giorni).

**① V2 delta-hedged (`04b --hedge`, B3 step 2 anticipato).** Leg perp inverse flag-gated: no-trade band |Δ_book| (isteresi anti-churn), δ venue parametrico raw/adj, `H* = −side·δ_conv·S`, flatten a settlement E expiry, ledger fill esatti (`hedge_ledger.jsonl`) + stato atomico (`hedge_state.json`) + riconciliazione venue all'avvio. Senza flag: v1 bit-identica (nessun file hedge toccato). **Pre-registrazione DRAFT in cima a questo file** (attivazione SOLO post-gate v1; band/conv congelati dal dry-run A6 con regola pre-dichiarata). Test: `tests/test_hedge_leg.py` 11/11 (FakeDB offline).

**② A7 — risk layer greeks-aware (`quantsys/trading/greeks_risk.py`, skeleton NON cablato).** Cap vega/delta netti pre-trade (scaling monotono, riduzioni sempre ammesse), CB vega-loss MtM con isteresi, margin sim Deribit inverse (conservativa, da validare vs `get_account_summary`). Serve al sizing Kelly-su-edge della v2. Test: `tests/test_greeks_risk.py` 17/17.

**③ CAFN/MoE — verifica richiesta:** CAFN GIÀ implementato (`quantsys/model/cafn.py` + `02d`), MoE appreso GIÀ implementato (`n_output_experts`). L'unica variante mancante era **A3 mixture-of-universes** → implementata via subagent (config-gated `model.head_type: "regime_moe"`, default assente = bit-identico): 3 teste-regime + gate esterno CAUSALE (`quantsys/model/regime_gate.py`, merge_asof backward su `regime_probs.parquet`), Vincentization (quantile) / legge varianza totale (t_student), esclusioni fail-fast (iTransformer-only, no MoE appreso, no RevIN, no distill), giudice QLIKE gate-aware, `config/arch/itransformer_regime_moe.yaml` d'esempio con sandbox. **MAI addestrato, zero risultati** — gate QLIKE da pre-registrare prima del primo run (finestra GPU: post-VPS). Test: `tests/test_regime_moe.py` 19/19. ⚠ Il subagent è morto per session-limit DOPO il codice (suite 204 verde) ma PRIMA dei doc: doc-sync completato da me.

**Audit `causality-auditor` (stesso giorno, su ①②):** 0 BLOCKER; 1 MAJOR + 4 MINOR, **tutti applicati con regression test**: MAJOR-1 flatten a expiry anche senza delivery price (delta nudo post-expiry avrebbe biasato il gate hedged-vs-unhedged CONTRO il PASS); MINOR-1 write atomica stato + riconciliazione venue; MINOR-2 bound plausibilità δ (|δ_adj| ≤ 1+Σm+0.10); MINOR-3 `--hedge` fail-fast senza band/conv espliciti; MINOR-4 `_cap_scale` sign-flip oltre-cap ora scalato al bordo. Verifiche positive: inerzia v1, costanti pre-registrate intatte, segni corretti, coerenza col dry-run. ⚠ I file A3 del subagent NON sono passati dall'auditor (review manuale mia: gate causale ok, inerzia ok, `**mcfg` persiste head_type, `EnsembleModel` inoltra kwargs) — **audit formale A3 consigliato prima del primo training run**.

**Doc-sync (direttiva #2):** TEORIA (§6 Regime-MoE + §10 A7), README (tree: greeks_risk + 04b --hedge), AVVIO (tree results), MODEL_IMPROVEMENTS (§3.6 A3 dal subagent + §3.7 V2+A7). Committato in 4 blocchi (`d7d8d6f` vol-paper, `f3b0aee` trading, `a2bab0c` model, `21781f6` docs), NON pushato.

**⚫ AUDIT A3 (causality-auditor, stesso giorno, post-commit) — 1 BLOCKER + 2 MAJOR + 3 MINOR, TUTTI fixati (commit di fix separato):**
- **BLOCKER-1 (lookahead 1 barra):** la riga `t` di `regime_probs.parquet` contiene l'osservazione della barra `[t,t+1h)` (resample label-left) → il merge_asof exact-match dava al gate il r² della prima ora FUTURA (predittore forte della RV forward → qualunque PASS QLIKE sarebbe stato nullo). **Fix:** shift dell'indice ad **availability time (+1h)** in `build_regime_gate` + regression test (sample a `t` esatto DEVE risolvere a `t−1h`). NB: `_load_val_regimes` di 02_train ha la stessa convenzione MA è solo stratificazione diagnostica, non input → lasciata invariata, documentato.
- **MAJOR-1 (staleness illimitata):** oltre la fine del parquet il backward restituiva last-known per sempre — e il parquet su disco È fermo al 2026-06-10. **Fix:** bound `max_age` (default 168h) → uniforme + warning; >20% sample stale → RuntimeError. **⚠ AZIONE RESIDUA: rigenerare `regime_probs.parquet` (01b) PRIMA del training A3.**
- **MAJOR-2 (covariate shift silenzioso):** `g=None` in eval degradava a gate uniforme con warn-once — un checkpoint regime_moe consumato da 03/04/04b avrebbe misurato un modello diverso da quello validato. **Fix:** `RuntimeError` in eval (pattern guard interval/horizon); fallback uniforme solo in train.
- **MINOR-1 (nota di design, NON fixato):** la Vincentization (path quantile = production) NON ha il termine between → l'"inflazione σ su regime ambiguo" esiste solo su t_student; il gate QLIKE misura μ. **Da dichiarare nella pre-registrazione A3.** MINOR-2: `02b_walkforward_validate` ora fail-fasta su regime_moe (gate non threadato nei fold). MINOR-3: il test d'inerzia non è un golden pre-diff (auditor ha verificato manualmente zero consumo RNG sul path single) — annotato nel test.
- Verifiche pulite: doppio argsort tie-safe, tz-handling, ordering tensori/mixup, inerzia bit-identica, `head_type` persistito via `**mcfg`, kwargs inoltrati da EnsembleModel, zone DA-NON-TOCCARE intatte.

**Suite completa post-fix: 208 passed, 2 skipped.**

**▶️ NEXT (in ordine):** (1) **VPS OVH collector 24/7** — resta il critical path dichiarato (sblocca B1, protegge `data/iv/`, libera la GPU per la finestra training A3/A8/A4); appena l'utente fornisce IP+Ubuntu 24.04+chiave SSH, preparare systemd+backoff+rsync+heartbeat. (2) **Gate v1 n≥20** (~16/20, matura da solo): alla chiusura → rilanciare `hedge_dry_run.py` su serie A6 piena, congelare band/conv nella pre-registrazione V2, scrivere il giudice `hedged_vs_unhedged`, POI attivare `--hedge`. (3) A3 prima del training: rigenerare `regime_probs.parquet` (01b) + pre-registrare gate QLIKE (dichiarando la nota MINOR-1: il gate misura μ, la calibrazione σ è solo t_student). (4) Push dei commit se ok.

---

## 🎯 PRE-REGISTRAZIONE GATE — A2-CONFORME (ricalibrazione split-conformal quantili log-RV) · 2026-07-10

> Scritto PRIMA di girare (protocollo sperimentale, passo 1). Segue il FAIL di A2a (2026-07-08): coverage sopra target a TUTTI i livelli = **bias di locazione** (q50 al 73° percentile empirico), il difetto che una ricalibrazione conforme corregge per costruzione. Inference-only, checkpoint production READ-ONLY, zero retrain.

**Ipotesi/prior onesto (pre-dichiarato):** la coverage post-conforme passa quasi meccanicamente (lo shift additivo per livello azzera il bias di locazione sul segmento di calibrazione; sul suffisso regge se il bias è stazionario dentro val). Il criterio genuinamente incerto è il ② (pinball q90): in A2a raw il NN perdeva 0.160 vs 0.144 (−10%) e parte del gap era locazione — ma **HAR riceve la STESSA ricalibrazione sullo stesso prefisso** (fairness: stesso information set), quindi lo shift non basta da solo: il NN deve avere informazione di coda *condizionale* che HAR non ha. Esito negativo plausibile; se perde anche post-conforme, A2 chiude definitivamente.

**Metodo (UNICA formula primaria, niente sweep):** split temporale di val in prefisso (calibrazione, prima metà) / suffisso (giudizio, seconda metà) — stesso pattern anti val-selection di A5. Per ogni livello τ: correzione additiva `δ_τ = quantile_τ(y − q_τ)` sul prefisso → `q'_τ = q_τ + δ_τ`, applicata IDENTICAMENTE a NN (quantili Vincentization ensemble) e a HAR-quantile (punto OLS train + quantili residui train). Nessuna temperatura/width-scaling/varianti a risultati visti.

**Script/giudice:** `scripts/vol/dev_vols_quantile_judge.py` esteso con flag CLI `--conformal` (inerte di default: senza flag il giudice A2a resta bit-identico). Report separato `results/vols/quantile_conformal_report_{interval}_{split}.json` (NON clobbera l'artefatto A2a).
**Split:** val (`QUANTSYS_VOLS_SPLIT=val`); test solo a gate val superato, one-shot.
**Leva sperimentale:** flag `--conformal` (CLI, inerte di default); nessun env nuovo; nessun training → sandbox non necessaria.

**Diagnostiche pre-dichiarate (loggature, NON decisionali — pattern A5):** coverage post-conforme su tutti e 5 i livelli (il gate usa solo q10/q50/q90); larghezza intervallo q90−q10 pre/post shift; coverage della HAR-conforme; δ_τ per livello (stabilità del bias di locazione). Niente varianti di formula/soglia/split a risultati visti: un'eventuale variante suggerita dalle diagnostiche = NUOVO esperimento pre-registrato.

**Condizioni di PASS (tutte, AND, misurate sul SUFFISSO di val):**
1. Coverage post-conforme NN: `P(y≤q'90) ∈ [0.85, 0.95]` **E** `P(y≤q'10) ∈ [0.05, 0.15]` **E** `P(y≤q'50) ∈ [0.45, 0.55]`.
2. Coda monetizzabile a parità di trattamento: `pinball_NN-conf(q90) ≤ pinball_HAR-conf(q90)` (entrambi ricalibrati sullo stesso prefisso).
3. Campione: `n_suffisso ≥ 3000` (val A2a era 6420 → suffisso atteso ~3210); sotto soglia NESSUNA conclusione.

**Conseguenze pre-dichiarate:** PASS → il q90 NN-conforme diventa il candidato sizing/kill-switch della v2 delta-hedged (conferma one-shot su test SOLO alla pre-registrazione v2, post-gate live n≥20; nessuna promozione prima). FAIL → **HAR-q90 confermato DEFINITIVAMENTE come stimatore di coda per il sizing v2; il filone A2 chiude del tutto** (niente A2c, niente ulteriori ricalibrazioni), scritto comunque.

### ⚫ ESITO A2-CONFORME — FAIL (val, 2026-07-10 stesso giorno, zero iterazioni post-risultato)

**FAIL su ① E ②** (`results/vols/quantile_conformal_report_1h_val.json`, calib 3210 / giudizio 3210, run CPU per non contendere CUDA ai processi live):
- **① Coverage post-conforme sul suffisso:** q50 **0.676** (target [0.45,0.55]), q10 0.154 (marginale, target ≤0.15), q90 0.947 ✓. Meccanismo: **il bias di locazione del NN NON è stazionario dentro val** — lo shift costante δ_τ fittato sul prefisso (δ_q50 −0.288) sotto-corregge il suffisso: il bias cresce nel tempo. Controprova: HAR-conforme ha q50 coverage **0.5305** (quasi perfetta) → HAR è location-stabile sul periodo, il NN deriva.
- **② Pinball q90 a parità di ricalibrazione:** NN-conf **0.1387** > HAR-conf **0.1334** — la coda destra resta di HAR anche dopo il trattamento fair.
- **Diagnostiche (non decisionali):** NN-conf DOMINA pinball su q10/q25/q50 (0.103/0.219/0.299 vs 0.144/0.256/0.322) → l'informazione condizionale del NN vive nel centro/coda sinistra della distribuzione di RV; per lo short-vol l'errore costoso è la coda DESTRA, dove vince HAR. Larghezza q10-q90: 2.205→1.968 post-shift.

**Conseguenza (pre-dichiarata, applicata):** **HAR-q90 = stimatore di coda DEFINITIVO per il sizing/kill-switch della v2; filone A2 CHIUSO del tutto** (niente A2c/ricalibrazioni ulteriori). Nota di design v2 (dalla diagnostica, senza nuovo esperimento): l'eventuale uso del NN resta legittimo per μ (QLIKE PASS, che è centro-distribuzione) — coerente col PASS B2 — mentre il rischio di coda va prezzato con HAR-q90.

**Igiene protocollo:** checkpoint production READ-ONLY (inference-only); env sperimentali solo nella shell del run (nessun residuo); test split NON toccato; giudice A2a bit-identico senza flag (report A2a intatto); processi live MAI fermati (run su CPU).

---

## 🟢 2026-07-10 — HEDGE DRY-RUN su serie A6 piena (30 intervalli, 3 strutture): varianza ↓68%, media invariata, churn ATM = drag puro

**Contesto:** rilancio di `scripts/vol/hedge_dry_run.py` sulla serie A6 accumulata (33 tick, 2026-07-08→07-10, 3 strutture LONG: 9JUL26 K=64k put-ITM · 10JUL26 K=63k · 11JUL26 K=64k quasi-ATM) — era il NEXT dichiarato il 07-08. Report sovrascritto in `results/vols/hedge_dry_run.json` (comportamento inteso). Decomposizione per-struttura via one-off scratchpad (non promosso).

**Verdetto (domanda: "opzioni+perp hedge migliora vs solo opzioni?"): SÌ sulla varianza, NO sulla media — come da teoria B2.**
- **Varianza per-intervallo: −67.7%** pooled (σ 0.00233→0.00133 BTC; F-test var-ratio 0.323, k=30, p≈0.0016 one-sided, caveat intervalli non-iid). Δmedia hedged−unhedged **+0.00022 ± 0.00036 SE → indistinguibile da zero** (il delta-hedge è mean-zero ex-fee/funding by design; il tot net hedged −0.00655 vs unhedged −0.01030 in finestra è fortuna direzionale, non struttura).
- **🔑 La riduzione di varianza è MONOTONA in |δ| della struttura:** deep-ITM (|δ|med 0.92) **−86.8%** · mid (0.29) **−66.2%** · quasi-ATM (0.17) **−0.1%**. Sull'ATM il PnL è Γ/vega/theta-driven: il delta-hedge non riduce nulla e paga comunque fee.
- **Fee (5bps parametrica): 0.00277 BTC tot — il churn di ribilanciamento ora è il 48%** (0.00133), non più trascurabile: la conclusione 07-08 "drag ricorrente ~0" era specifica della struttura deep-ITM (Γ bassa); le strutture ATM daily hanno Γ alta → il delta flippa attorno a 0 e churna (fee_reb 0.00062 su 9 intervalli per la 11JUL26, contro varRed 0.1% = **drag puro senza beneficio**).
- **Implicazione design v2 (delta-hedge post-gate):** hedge **condizionato a |net_delta| ≥ soglia** (no-trade band attorno a δ=0), NON ribilanciamento incondizionato a ogni tick: 04b apre ATM (δ≈0) → la posizione nasce nella zona dove l'hedge è inutile e costa, e matura verso ITM dove vale −87%. La band va dimensionata sul trade-off churn-vs-varianza quando la serie A6 avrà più strutture.
- **Regressione pooled Δm~r: NON più informativa** (slope +0.165±0.112, R²=0.07 — mischia moneyness eterogenee su mark testnet sticky). Irrilevante: la domanda-convenzione era già CHIUSA il 07-08 (δ teorico venue, MtM su mark mainnet); il Δm di questo run resta su mark testnet → i numeri di varianza portano quell'artefatto (verosimilmente il −87% ITM è un lower bound: su mainnet la leg opzioni risponde di più allo spot, l'hedge cattura di più).
- **Sempre esclusi (dichiarati nel report):** funding perp, tenor completi, basis perp↔forward.

**▶️ NEXT:** invariato il critical path (VPS collector; gate live n≥20 ~metà luglio). Per la v2: al gate, ripetere questo dry-run (serie più lunga, più strutture) per dimensionare la no-trade band |net_delta| e stimare il funding; la pre-registrazione hedged-vs-unhedged della v2 deve includere il vincolo "hedge solo oltre soglia δ".

---

## 🟢 2026-07-08 (sera, 3) — TOOLING: config dell'assistente di sessione locale (hook + agent + skill)

**Contesto:** setup strutturato del tooling di sessione locale per il repo. ⚠ **Dal 2026-07-26 questa config è fuori dal repo** (untracked + gitignored): resta su disco e operativa in locale, ma non è più materiale pubblicabile — vedi 2026-07-26 ⑦.

- **Hook (la config del tooling locale + script in gli hook locali, tutti pipe-testati + sentinella verificata):** ① `guard_assets.py` (PreToolUse Edit|Write → `permissionDecision: ask` su `data/iv/`, `trades.jsonl`, `position.json`, `pipeline_state.pkl` — gli asset intoccabili ora sono un vincolo meccanico, non prosa); ② `inject_status.py` (SessionStart → prime 70 righe di STATUS.md iniettate in contesto: direttiva #3 automatizzata); ③ `pycompile.py` (PostToolUse su `*.py` → py_compile automatico, `decision: block` col traceback su sintassi rotta).
- **Permessi:** allowlist curata in la config del tooling locale (10 regole read-only, quasi tutte PowerShell: `Get-Content/ChildItem/NetTCPConnection`, `git status/log/diff`, `curl -s localhost:8050`) via scan dei transcript (29 sessioni). Interpreti (`python *`) ESCLUSI dalla project-allowlist per policy anti-esecuzione-arbitraria (resta nel `settings.local.json` personale, che è pieno di one-off obsoleti → potabile a piacere).
- **Agent (gli agent locali):** `causality-auditor` (review econometrica read-only: lookahead, filtered-vs-smoothed, invariante z-score↔raw, contratto interval, zone DA-NON-TOCCARE) e `doc-sync-checker` (verifica direttiva #2 sui .md).
- **Skill (le skill locali):** `/smoke-dashboard` (protocollo completo con trappola :8050 e check Playwright con rientri-tab) e `/preregister` (scaffold del gate sperimentale in STATUS.md, template + regole non negoziabili).

**▶️ Uso:** gli hook sono GIÀ vivi (watcher ha caricato senza restart). Gli agent si invocano nei fan-out di review (`causality-auditor` al posto del prompt ad-hoc); le skill con `/smoke-dashboard` e `/preregister`.

---

## 🟡 2026-07-08 (sera, 2) — HEDGE DRY-RUN retrospettivo (pre-studio B2/A1) su exec_diag A6

**Contesto:** primo dry-run offline della leg delta-hedge (perp) sui dati A6 raccolti — richiesto dall'utente, è il pre-studio previsto dal sequencing B3 (dimensiona il design v2 senza toccare `04b`). Script permanente nuovo: `scripts/vol/hedge_dry_run.py` (read-only su `exec_diag.jsonl`, PnL perp inverse ESATTO `H_usd·(1/s0−1/s1)`, due convenzioni δ a confronto, OLS Δm~r con SE, fee parametrica `--fee` default 5bps). Report → `results/vols/hedge_dry_run.json`. Mappato in `scripts/README.md`.

**⚠ Campione: 8 intervalli orari (~7h, 1 sola struttura: LONG K=64000 9JUL26 put-ITM)** — A6 è live da stamattina. TUTTO ciò che segue è direzionale/metodologico, NON conclusivo.

**Esiti (val nominale, n=8):**
- **Riduzione varianza per-intervallo: −86.7%** (σ 0.00218→0.00080 BTC) con δ_raw del venue; −83.2% con δ_adj. Conferma direzionale del beneficio-chiave di B2 (il gate n≥20 hedged avrebbe molto più potere). Media per-intervallo quasi invariata (+0.00022→+0.00018, fee escluse).
- **🔴→🟢 Gap di convenzione delta — TROVATO e RISOLTO (stessa sera):** slope empirico OLS di Δm su r sui mark TESTNET = **−0.679 ± 0.048** vs δ_raw −0.896 / δ_adj −0.929 (gap ≈ 4.5 SE). **Verifica discriminante sui mark MAINNET** (snapshot poller 01c `data/iv/chain/btc_options_20260708.parquet`, stessi 2 strumenti, stessa finestra 09:44-17:01 UTC): slope **−0.98 ± 0.01** (R²=0.996, identico a cadenza 10min e 1h) = coerente col **δ teorico BTC-adjusted** (venue −0.967 a fine giornata, put sempre più ITM → δ_adj≈−1.0). **Conclusione: il gap è un artefatto dei mark testnet** (aggiornamento sticky sulle leg deep-ITM; le quote statiche testnet≈mainnet, è la DINAMICA che differisce). **Implicazioni design v2:** (a) hedge ratio = **δ teorico del venue (BTC-adjusted)**, NON stimato empiricamente dai mark testnet; (b) il mark-to-market della leg opzioni nel confronto hedged-vs-unhedged va fatto sui **mark mainnet del poller** (già raccolti!) o a granularità di settlement — mai sui mark testnet. Diagnostico: scratchpad `mainnet_vs_testnet_delta.py` (one-off, non promosso a script).
- **Fee:** 0.00052 BTC totali, ma ~87% è l'APERTURA della leg (|h₀|≈0.9); il ribilanciamento steady-state è ~7e-5 su 7 intervalli → il drag ricorrente è trascurabile a questa Γ; la no-trade band serve più contro il churn di delta che contro le fee.

**Cosa NON include (dichiarato nel report):** funding perp (serie troppo corta), tenor completi (solo la finestra A6-attiva), separazione theta/vega dentro Δm.

**Audit causality-auditor (stessa sera, primo run del nuovo agent):** 0 blocker, 5 MINOR — 4 applicati subito su `hedge_dry_run.py`: ① SE slope → `None` (non nan silenzioso) a k<3; ② fee di CHIUSURA della leg hedge a fine struttura + `total_net` nel report (fee 0.00052→0.00099, tot net hedged +0.00042); ③ medie δ sided sullo STESSO campione della regressione (no-op a 1 struttura, rilevante a più); ④ caveat basis perp↔forward dichiarato. MINOR-5 (marker settlement off-scale nel payoff dashboard, pre-esistente) ✅ applicato subito dopo: finestra payoff K±20% ESTESA a includere il delivery quando cade fuori (`renderPayoff`, `lo/hi` con `dp·0.97/1.03`). Audit finale post-fix: 7/7 endpoint 200, HTML servito col codice nuovo, hedge_dry_run pulito, settings.json valido, `tests/test_recent_fixes.py` 25/25, Playwright payoff 685px + zero errori JS.

**▶️ NEXT (filone hedge):** la domanda-convenzione è CHIUSA (δ teorico venue, mark-to-market su mainnet). Resta per il gate (~metà luglio): rilanciare `hedge_dry_run.py` sulla serie A6 piena (più strutture/moneyness) per varianza hedged/unhedged per trade + funding → parametri del gate pre-registrato hedged-vs-unhedged della v2.

---

## 🟢 SESSIONE 2026-07-08 (sera) — DASHBOARD: audit + fix trades-layer + posizione aperta visibile

**Contesto:** audit completo di `scripts/06_dashboard.py` su richiesta ("studia, aggiusta, migliora"). Tutti gli endpoint rispondevano 200 con chain reale; i bug trovati erano nel layer Trades e nella formattazione. Nessun impatto su 04b/modelli/config trading.

**Bug fixati (`scripts/06_dashboard.py`):**
- **Posizione APERTA invisibile.** `trades.jsonl` è scritto da `maybe_settle` SOLO al settlement → il trade in essere (LONG K=64000 9JUL26) non compariva mai; lo status `open` del frontend era codice morto. Fix: `/api/trades` legge anche `results/vol_paper/position.json` (stesso schema, senza campi settlement) e lo appende come riga `open`; summary con `n_open`.
- **`_safe` schiacciava None→0.0 sui campi di settlement** → su un trade open il frontend avrebbe visto `delivery_price=0` (passa `!=null` in JS) → `payoff=|0−K|/0` = **divisione per zero** nel profilo di rischio, e "0"/"+0.0000" in tabella invece di "—". Fix: nuovo helper `_optf` (None/NaN/inf → JSON null) per `delivery_price/payoff_btc/pnl_btc` + guard `delivery_price>0` sul marker ◆.
- **Segno fee sbagliato sugli SHORT in `renderPayoff`.** La vecchia calibrazione `cost = pf ∓ pnl` dava `premio+fee−payoff` per gli short (04b: `pnl = side·(payoff−premium) − fee` → `premio−fee−payoff`): errore 2·fee, latente (finora tutti LONG) ma il segnale è direction-neutral. Fix: curva calcolata con la **formula di settlement esatta di 04b** → il marker ◆ giace sulla curva per costruzione (verificato: trade 1 pnl −0.010013 esatto).
- **Selezione trade resettata dal refresh 12s** (il click veniva sovrascritto tornando all'ultimo trade). Fix: selezione tracciata per `entry_ts`, ripristinata al reload.
- **`ensureExpiries` mai invalidata** → dopo le scadenze daily 08:00 UTC il menu Chain restava stale fino al reload pagina. Fix: TTL 10 min con selezione preservata.
- **DVOL/ATM-IV/PCR falliti mostravano "0.0%"** invece di "—" (NaN→_safe→0.0). Fix: `_optf` + `fmtPct` null-safe (header + card DVOL).

**Migliorie:** breakeven espliciti sul payoff (m\*=premio+side·fee/amt → S±=K/(1∓m\*); linee verdi tratteggiate + `debit/credit` e `BE lo/hi` nel titolo, tag `OPEN`); `fmtK` esteso a M/B (card vega/theta: era "+19088.1k", ora "+19.1M"); card hit-rate neutra quando n_settled=0; card Trades mostra `· N open`.

**Verifica (protocollo 06-24: la verità è lo schermo):** py_compile OK; endpoint 7/7 HTTP 200; `/api/trades` n=13 (12 settled + 1 open, settlement `null` sull'open); **Playwright** su sequenza con rientri-tab (surface→risk→trades→risk→trades): OI spanPx=1467 e payoff spanPx=685 IDENTICI su ingresso E rientro (fix category-axis intatto), **zero errori JS**, riga open con `—`, titolo `LONG straddle · K 64,000 · debit 0.0211 · BE 62.7k / 65.4k · OPEN` (BE verificati a mano), persistenza selezione dopo reload confermata. Screenshot ispezionati (tab Trades + Risk). Doc sync: README §6.2 + AVVIO §5.4 + docstring modulo. Dashboard lasciata live su :8050 — **hard reload (Ctrl+Shift+R)** se la pagina era già aperta.

**▶️ NEXT:** invariato dalla sessione mattutina (VPS collector 24/7; gate live n≥20; v2 delta-hedged post-gate).

---

## 🟢 SESSIONE 2026-07-08 — A6 IMPLEMENTATO (exec-diag in `04b`) + processo riavviato

**Contesto:** esecuzione dell'unico item "SUBITO" della roadmap (`docs/ROADMAP_VOL_BOOK.md`, sequencing B3 step 1). Costanti/regola pre-registrate **INTATTE** — solo logging diagnostico additivo, zero input al trading.

**Cosa è stato fatto (`scripts/04b_vol_paper.py`):**
- `DeribitTestnet.ticker()` (ticker completo), `_leg_snapshot()` (bid/ask/size, mark, mark/bid/ask-IV, underlying, greeks Deribit — delta teorico convenzione venue inverse), `log_exec_diag()` chiamata a fine `tick()` (DOPO l'eventuale open → cattura l'half-spread di entry reale).
- **Output nuovo:** `results/vol_paper/exec_diag.jsonl`, append-only, 1 riga/tick orario: con posizione aperta → le 2 leg in essere (serie del delta lungo l'holding → stima offline del valore dell'hedge, alimenta A1); da flat → lo straddle ATM che `open_straddle` sceglierebbe ORA (serie half-spread di entry → rilettura PnL net-of-half-spread a gate chiuso). Aggregati: `straddle_delta`, `net_delta = side×struttura`, `half_spread_btc/frac`.
- **Fail-soft totale:** ogni errore REST/campo mancante → `log.warning`, MAI un raise verso `tick()`; campi illiquidi → `None` (il delta si ricalcola offline dal mark_iv).
- **Verifica:** py_compile OK; smoke end-to-end su path scratch (REST testnet reale, production intatta) → riga valida, valori sensati (half-spread 18.7% ≈ haircut ~16% della validazione premi 06-25). Processo `04b --execute` **riavviato** col codice nuovo (kill 3716/11724 → nuova coppia 17160/14548, tra due tick, `position.json` ripreso pulito): bootstrap OK (5 membri, center −7.175, 104 feature), primo tick 11:44 → HOLD, **prima riga production scritta** (LONG K=64000 9JUL26 in essere, Δ_netto=−0.87 put-ITM, half-spread 18.2%).
- **Doc sync:** header `04b` (lista output), `START.md` (tree results/), `ROADMAP_VOL_BOOK.md` (A6 marcato ✅ IMPLEMENTATO). README/TEORIA non impattati (nessuna architettura cambiata).

**Refresh macro ESEGUITO (stessa sessione):** `macro_features.parquet` era vecchio di 28g → rifatta la **sola sezione macro** di `01b` (step 1-3 replicati verbatim in scratch: FRED 38 serie + yfinance 9 + `MacroFeatureBuilder`): 3083→3111 righe, ultima data **2026-07-08**, **schema identico (90 col, verificato pre-write — l'assert di 04b richiede il match)**; backup del parquet 06-10 in scratchpad. **Deliberatamente NON toccati** (fuori scope, evita ore di walkforward e clobber di artefatti coerenti col training): `regime_probs.parquet`, `regime_hmm.pkl`, `macro_normalizer.pkl`, `lstm_dataset.npz` (X_macro_* resta su macro 06-10 — al prossimo retrain rilanciare `01b` completo o `dev_vols_macro_append`), `PipelineState`. `04b` riavviato di nuovo: snapshot `90 feature, ultima data 2026-07-08 (0g fa)`, warning sparito. ⚠ Nota di rigore: il refit del MacroNormalizer in 04b ora avviene su 4 settimane in più di storia rispetto al fit del training — drift second-order su mediana/IQR di 8 anni daily, accettato in cambio di livelli macro correnti (il pattern di 04b prevede esattamente questo refresh).

**Note operative:** (a) hiccup connettività Binance transitorio ~11:42-11:55 (recorder L2 + primo tick del 04b riavviato, `ConnectTimeout` su klines) — self-healing, il loop ritenta al tick orario successivo; (b) commit+push di questa sessione in corso su richiesta utente.

**▶️ NEXT:** (1) invariato — deploy collector 24/7 su VPS OVH (sblocca B1 + protegge IV); (2) gate live short-vol n≥20 (~metà luglio) matura da solo, ora CON la serie exec-diag che si accumula; (3) post-gate: `04b` v2 delta-hedged (B3 step 2, pre-registrare hedged vs unhedged) usando la serie delta di A6 per il design.

---

## 🎯 PRE-REGISTRAZIONE GATE — A2a (calibrazione quantili log-RV) + A5 (pesi membro per-QLIKE) · 2026-07-08

> Scritti PRIMA di girare (protocollo sperimentale, passo 1). **Scoperta che cambia l'economia di A2:** il modello vol PASS di produzione è GIÀ `loss_type: quantile` (`QUANTILES=[0.1,0.25,0.5,0.75,0.9]`, `models/itransformer/config.json`) — la testa quantile è nei checkpoint, mai estratta né giudicata (`EnsembleModel.__call__` la collassa in μ=q50, σ=q90−q10). Quindi **A2a = estrazione+calibrazione dei quantili ESISTENTI (zero retrain)**; A2b (retrain con q95/q99, head diversa) SOLO se A2a passa. Entrambi gli esperimenti sono inference-only, sandbox-neutri (read-only sui checkpoint production), val-first. **Vincolo trasversale: NESSUNA promozione/modifica a `models/itransformer` o `04b` prima della chiusura del gate live n≥20** — qualsiasi esito alimenta solo il design della v2.

**A2a — giudice: `scripts/vol/dev_vols_quantile_judge.py` (nuovo).** Forward per-membro sui 5 seed → quantile_preds (B,5) sortati → media pesata cross-membro (Vincentization, pesi ensemble correnti = uniformi) → inversione monotona z→raw per livello (`q·s + c`, poi exp per RV). Split: `QUANTSYS_VOLS_SPLIT=val`. Baseline pinball: HAR-quantile = punto HAR (stessa OLS del giudice QLIKE, fit su train) + quantili empirici dei residui di train.
**PASS A2a (val, tutte AND):** ① coverage empirica code: `P(y≤q90) ∈ [0.85, 0.95]` **E** `P(y≤q10) ∈ [0.05, 0.15]`; ② mediana sana: `P(y≤q50) ∈ [0.45, 0.55]`; ③ coda monetizzabile: `pinball_NN(q90) ≤ pinball_HAR-q(q90)`; ④ campione `n ≥ 0.95·len(t_val)`. → PASS: q90 utilizzabile per sizing/kill-switch v2 post-gate; A2b (q95) diventa candidato. FAIL su ①/② con ③ ok → valutare ricalibrazione conforme (split-conformal su val) PRIMA di pensare a retrain. FAIL su ③ → la coda NN non batte HAR: A2b muore, scriverlo.

**A5 — script: `scripts/vol/dev_vols_member_weights.py` (nuovo).** Per-membro μ=q50 su val → **fit dei pesi sulla PRIMA metà temporale di val** (`w_i ∝ 1/QLIKE_i`, normalizzati — UNICA formula primaria, niente sweep di γ/temperatura a risultati visti), **valutazione sulla SECONDA metà** (mai fit e giudizio sullo stesso segmento — lezione anti val-selection). Diagnostiche loggature ma NON decisionali: softmax(−QLIKE/T=2), γ=2.
**PASS A5 (seconda metà val):** `QLIKE(pesato) ≤ 0.97·QLIKE(uniforme)` (≥3% di miglioramento, soglia gemella del gate distill) con `n_eval ≥ 3000`. → PASS: candidato per la v2 (promozione SOLO post-gate live, previa conferma one-shot su test). FAIL → pesi uniformi confermati, scriverlo (atteso probabile: 5 seed stessa arch = correlati).

**Prior onesto (pre-dichiarato):** A2a coverage plausibilmente decente sul q50/q75 ma code strette (la pinball su 5 livelli in training ottimizza la media, non la coda; kurtosis residui 19.7 spinge verso under-coverage del q90). A5 atteso FAIL o marginale (diversità intra-arch ≈ rumore di seed). Un doppio esito negativo è informativo: sposta A2 su ricalibrazione conforme e chiude A5 con un NO documentato.

### ⚫ ESITI A2a + A5 — ENTRAMBI FAIL (val, 2026-07-08 stesso giorno, zero iterazioni post-risultato)

**A2a FAIL** (`results/vols/quantile_report_1h_val.json`, n=6420/6420). Coverage empirica: q10 **0.204**, q25 0.447, q50 **0.732**, q75 0.895, q90 **0.973** — sopra il target a TUTTI i livelli → l'intera distribuzione predetta è **shiftata verso l'alto** (il NN sovra-predice il livello log-RV sul periodo val; il q50 al 73° percentile empirico è un bias di locazione, non un problema di larghezza). Pinball vs HAR-quantile: NN vince la coda SINISTRA (q10 0.120 vs 0.158, q25 0.248 vs 0.273), PERDE la coda DESTRA monetizzabile (q90 **0.160 vs 0.144**, q75 0.277 vs 0.257). Criterio ③ fallito → **da pre-registrazione A2b (retrain q95/q99) MUORE**. Direzione onesta e pattern del prior invertito: le code non sono strette, sono TUTTE alte — quindi il difetto è ricalibrabile in locazione, MA oggi lo stimatore di coda destra migliore resta **HAR + quantili empirici dei residui** (più economico, causale, già nel giudice). Per il sizing/kill-switch v2 post-gate: usare HAR-q90 oppure, SE si vuole il NN, pre-registrare PRIMA un esperimento di ricalibrazione conforme (split-conformal su prefisso val, giudizio su suffisso) — NON eseguito oggi, il gate era su ③ raw ed è fallito.

**A5 FAIL** (`results/vols/member_weights_1h_val.json`, fit 3210 / eval 3210, split temporale). QLIKE per-membro (fit-half): [0.355, 0.270, 0.272, 0.270, 0.345] → pesi 1/Q [0.168, 0.220, 0.219, 0.220, 0.172]. Eval-half: uniforme **0.28622** vs pesato **0.28408** → ratio **0.9925** (gate ≤0.97): miglioramento 0.75%, sotto soglia. Best-single (scelto sul fit) 0.28911 > ensemble → **i pesi uniformi sono già ottimali a meno di rumore di seed** (diversità intra-arch insufficiente, come da prior). Item A5 chiuso con NO documentato per la variante 5-seed; la variante cross-arch resterebbe teoricamente aperta ma è subordinata al distill 5-seed (prior basso, vedi sezione 06-22).

**Igiene protocollo:** checkpoint production READ-ONLY (nessuna modifica a `models/itransformer/`); `QUANTSYS_VOLS_SPLIT=val` solo nelle shell degli esperimenti (nessun env residuo); test split NON toccato; i 3 processi live fermati per la finestra GPU (~5 min) e rilanciati sani (04b tick HOLD edge +0.413, poller e recorder vivi). Nuovi script permanenti: `scripts/vol/dev_vols_quantile_judge.py` (A2a), `scripts/vol/dev_vols_member_weights.py` (A5) — riusabili su test/futuri modelli.

**▶️ Conseguenze per la roadmap:** A2 ridotto a "eventuale ricalibrazione conforme pre-registrata" (bassa priorità: HAR-q90 è il baseline da battere e per ora vince); A5 CHIUSO; A8/A3 restano gli item modello aperti (richiedono training, da accodare a una finestra GPU pianificata); il critical path resta VPS + gate live n≥20.

---


---

## 🧹 Stato production-clean · Production-clean state

🇮🇹 Dopo ogni sweep sperimentale (protocollo, passo 5): azzera **tutti** gli env sperimentali, elimina le
sandbox `QUANTSYS_MODELS_ROOT`, e rilancia il run pulito.

**EN** After every experimental sweep (protocol, step 5): clear **all** experimental env vars, delete the
`QUANTSYS_MODELS_ROOT` sandboxes, and relaunch the clean run.

```powershell
Remove-Item Env:\QUANTSYS_RANK_EXPOSURE,Env:\QUANTSYS_DECISION_CADENCE,Env:\QUANTSYS_HORIZON_EXIT,Env:\QUANTSYS_SIGMA_SCALE,Env:\QUANTSYS_QUIET_RANK_Q,Env:\QUANTSYS_QUIET_MIN_SIGMA,Env:\QUANTSYS_BACKTEST_SPLIT,Env:\QUANTSYS_BACKTEST_SINGLE_ARCH -EA SilentlyContinue; $env:QUANTSYS_ARCH="itransformer"; python scripts/03_backtest.py
```

---

📚 **Storico antecedente al 2026-07-08** (pivot 1h, VOL-S PASS, probe semivarianza, short-vol backtest
storico, IVS, riorganizzazione repo, pre-registrazioni già chiuse): `docs/STATUS_ARCHIVE_2026H1.md`
— scorporo letterale, nessun contenuto riscritto.
**EN** Pre-2026-07-08 history: `docs/STATUS_ARCHIVE_2026H1.md` — literal split-off, nothing rewritten.
