🇮🇹 Italiano · [🇬🇧 English](DASHBOARD_IMPROVEMENTS.md)

# Miglioramenti della dashboard — proposte aperte

Perimetro: `scripts/06_dashboard.py`, il terminale di rischio Deribit a quattro tab (Surface, Chain, Risk & Greeks, Trades). Non usa la GPU ed è separato per scelta dai modelli di previsione. Le voci qui sotto sono proposte, nessuna implementata: leggono soltanto dati già su disco e non sono pre-registrazioni.

⚠ **Due vincoli.** I dati dal 2026-10-22 in poi sono un campione riservato: nessuna vista può calcolarci statistiche. I collector si fermano con il VPS a metà gennaio 2027: da allora ogni pannello mostra una serie chiusa.

| # | Proposta | Lavoro |
|---|---|---|
| D1 | **Premio di rischio sulla varianza**: `iv_30h` contro la volatilità realizzata delle 30 ore successive, con le operazioni paper sovrapposte (ingresso, edge, esito) | M |
| D2 | **Trades, da elenco ad analisi**: curva del capitale cumulata in BTC; edge all'ingresso contro PnL realizzato; attribuzione per operazione (Δ, Γ, ν, Θ, residuo) dal parquet scritto da `scripts/vol/pnl_attribution.py` | M |
| D3 | **Spread realizzati** da `data/deribit_trades/`: distribuzione di \|prezzo − mark\| per moneyness, scadenza e ora del giorno | M |
| D4 | **Stato di dati e posizione**: età dei parquet canonici e dell'ultimo pull; per la posizione aperta, tempo alla scadenza e distanza dal pin \|S−K\|/S | S |
| D5 | **Delta della piattaforma contro delta locale** sullo straddle ATM (`atm_greeks.parquet` contro `bs_greeks`), per controllare a occhio la convenzione del delta | S |
| D6 | **Smile interpolato** (SVI o SABR), solo per la visualizzazione. L'altra parte di D6, un solo parser degli strumenti, è stata fatta il 2026-09-17 | S |

## Scartate, con il motivo

- **Collegare i modelli di previsione alla dashboard.** La separazione evita la contesa della GPU e ogni rischio di contaminare il percorso di produzione.
- **Dupire, Variance-Gamma o modelli misti per le greche locali.** Con quattro scadenze corte e ali illiquide le derivate seconde sono instabili, e il delta sarebbe diverso da quello della piattaforma, l'unico usato per decidere.
- **WebSocket al posto del polling REST.** Più complessità senza benefici alla cadenza attuale.
