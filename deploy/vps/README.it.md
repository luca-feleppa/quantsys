🇮🇹 Italiano · [🇬🇧 English](README.md)

# Deploy collector 24/7 su VPS

Kit per i tre collector leggeri (`01c_iv_poller`, `01d_orderbook_recorder`, `01e_trades_recorder`) su un VPS Linux always-on (Ubuntu 24.04 o Debian 12+) (decisione 2026-06-24; acquisto VPS EU entry-level 2026-07-14; 01e aggiunto 2026-07-16). Obiettivo: eliminare i buchi PC-off nella serie IV (dato non rigenerabile), sbloccare B1 (book L2 continuo), rendere replayabile offline il forward test `04b` e accumulare i trade opzioni per gli spread realizzati (retention API ~24h: anche questo non ricostruibile ex-post). I collector usano solo endpoint pubblici non autenticati; il forward test `04b`, sul server dal 18/07/2026, usa invece la chiave API del testnet in `config/secrets.yaml`. Training/GPU restano a casa.

## Sequenza di deploy

**0. Geo-test — PRIMA di installare qualsiasi cosa.** Se Binance risponde 451 l'IP è geo-bloccato: rendi il VPS nella finestra di recesso, non c'è workaround.

```bash
# sul VPS appena provisionato / on the freshly provisioned VPS
curl -sO https://raw.githubusercontent.com/luca-feleppa/quantsys/main/deploy/vps/geo_test.sh \
  || scp deploy/vps/geo_test.sh root@<ip>:   # se il repo è privato / if the repo is private
bash geo_test.sh          # atteso/expected: VERDETTO PASS
```

**1. Deploy key (repo privato).** Genera sul VPS una chiave dedicata e aggiungila su GitHub → repo → Settings → Deploy keys (read-only):

```bash
ssh-keygen -t ed25519 -N "" -f ~/.ssh/id_ed25519 -C "quantsys-vps"
cat ~/.ssh/id_ed25519.pub   # → incolla su GitHub / paste into GitHub
```

⚠ La chiave è **senza passphrase per necessità**: i `git pull` girano non presidiati da systemd, una passphrase li bloccherebbe. Mitigazioni: deploy key **read-only** e **scoped a questo solo repo** (non una user key), permessi `600`, `ufw` solo-SSH. La chiave usata **da casa verso il VPS** è un'altra cosa: quella è interattiva e **deve** avere una passphrase.

**2. Setup one-shot** (da root; fa pacchetti, utente `quantsys`, ufw, clone, venv con torch-CPU, smoke `--once`, unit systemd attive):

```bash
git clone git@github.com:luca-feleppa/quantsys.git /opt/quantsys   # solo la prima volta / first time only
bash /opt/quantsys/deploy/vps/setup_vps.sh
```

**3. Verifica.** Log live e presenza dei parquet:

```bash
journalctl -u quantsys-iv -u quantsys-ob -u quantsys-trades -f
find /opt/quantsys/data -name '*.parquet' -newermt '-1 hour'
```

**4. Sync verso casa** (Windows, dalla root di progetto; scarica in `data/vps_staging/` e fa merge+heartbeat nella copia canonica):

```powershell
.\scripts\vps\pull_vps_data.ps1   # host letto da config/secrets.yaml → vps.host (privato, gitignored)
```

## Semantica dei dati

Il doppio poller (casa accesa + VPS) produce tick duplicati **by design**: il merge deduplica (`atm_30h`/`dvol` su `timestamp`; `chain/*` su `snapshot_ts+instrument_name`; `orderbook/*` su `timestamp+symbol`; `deribit_trades/*` su `trade_id`) e ordina, con scritture atomiche. La copia canonica resta quella di casa (`data/iv/`, `data/orderbook/`, `data/deribit_trades/`); il VPS è la sorgente di continuità e la seconda copia di ridondanza dell'asset IV. `01d` e `01e` vivono SOLO sul VPS (nessuna istanza casa). `04b` gira solo sul VPS (dal 18/07/2026). A parità di chiave resta la riga di casa, tranne in `dvol.parquet` e nei registri di `04b`, dove vale quella del server: il poller riscrive l'ora in corso finché non si chiude. ⚠ I trade eventualmente replayati offline sulle ore PC-off NON entrano retroattivamente nel gate v1 (campione pre-registrato): vanno in file separati.

## Spegnimento prima della fine del contratto

**Anticipato al 02/01/2027 su istruzione dell'autore (D-78):** `04b`, il suo timer e i tre raccoglitori sono fermi e disabilitati dalle 12:14 UTC. Restano, nell'ordine, pull e verifica, regolazione dell'ultima posizione (scade il 03/01 alle 08:00 UTC) e cancellazione. La tabella sotto è il calendario previsto in origine; l'ordine dei passi non cambia.

Contratto disdetto il 29/12/2026: finisce il **13/02/2027** e quel giorno il fornitore cancella i dati; l'ultimo giorno utile è il 12 (D-70). Un passo per volta, da casa, dalla root di progetto. Senza opzioni `shutdown_vps.ps1` legge soltanto: servizi, posizione aperta, file che esistono solo sul server.

| Quando (UTC) | Comando | Esito atteso |
|---|---|---|
| 07/01/2027, 07:10-07:50 | `shutdown_vps.ps1 -StopForwardTest` | servizio e timer `inactive disabled` |
| 07/01/2027, dopo le 08:05 | `shutdown_vps.ps1 -Settle` | `SETTLED` o `FLAT`, poi `book flat`. `NOT EXPIRED` o `WAIT`: ripetere più tardi |
| subito dopo | `pull_vps_data.ps1 -Days 400`, poi `python scripts/archive_data.py data/iv data/orderbook data/deribit_trades data/vps_staging results/vol_paper --to D:/quantsys_archive/server_20270107` | l'ultimo settlement è a casa (l'avviso sulle previsioni ferme è atteso) e `VERIFIED`: se il 12 qualcosa va storto, mancano al massimo cinque giorni |
| 07/01/2027 | `shutdown_vps.ps1` senza opzioni | leggere l'elenco `untracked files no pull covers`: ciò che serve si copia a mano entro il 12. `COMPLETE` **non** riguarda quei file. `LIST FAILED`: non cancellare nulla |
| 12/01/2027 | `shutdown_vps.ps1 -StopCollectors` | cinque unit `inactive disabled` |
| 12/01/2027 | `pull_vps_data.ps1 -Days 400`, poi di nuovo con `-NoMerge` | circa 25 minuti ciascuno |
| 12/01/2027 | `python scripts/archive_data.py data/iv data/orderbook data/deribit_trades data/vps_staging results/vol_paper --to D:/quantsys_archive/server_final` | `VERIFIED`. Nessun raccoglitore deve girare a casa; per ripetere serve un nome di cartella nuovo |
| 12/01/2027 | `python scripts/vps/verify_vps_pull.py --archived D:/quantsys_archive/server_final` (circa 3 minuti) | `COMPLETE`, exit 0. Richiede servizi fermi, nessuna posizione aperta ed elenco del server più recente di 24 ore; confronta i valori di ogni riga. Una riga con la stessa chiave e valori diversi passa solo se il file del server è nell'archivio, byte per byte (nota: una del book, 16/07/2026 17:14:25) |
| entro il 10/02/2027, solo con exit 0 | rilanciare `pull_vps_data.ps1 -Days 400 -NoMerge` e `verify_vps_pull.py`; poi a mano, nell'ordine: revocare la chiave API del testnet e la deploy key; cancellare dati, log, journal di systemd, `config/secrets.yaml`, chiavi e i residui fuori dal progetto elencati da `shutdown_vps.ps1` | — |
| dopo la cancellazione | a mano: correggere le frasi al presente su forward test e collector (README §1, §3 e §6.2, `START` §5.3bis, `STATUS`) nelle due lingue | fatto il 02/01/2027; la routine di casa salta da sola il server da quel giorno |

⚠ `04b` si ferma **prima** della scadenza delle 08 UTC, non dopo: spesso regola la posizione e ne apre un'altra nello stesso tick (48 volte su 77 da quando gira sul server). L'ultima posizione scade da sola; `-Settle` la registra con la stessa funzione di `04b` e non può inviare ordini.

## File del kit

| File | Descrizione |
|---|---|
| `geo_test.sh` | Check 451 Binance + Deribit prod/testnet, pre-install |
| `setup_vps.sh` | Provisioning one-shot idempotente (root) |
| `requirements-vps.txt` | Dipendenze minime collector (+ torch CPU a parte) |
| `quantsys-iv.service` | Unit systemd 01c (tick 10 min, `Restart=always`) |
| `quantsys-ob.service` | Unit systemd 01d (polling 5 s, `Restart=always`) |
| `quantsys-trades.service` | Unit systemd 01e (tick 10 min, `Restart=always`) |
| `../../scripts/vps/pull_vps_data.ps1` | Pull scp lato casa → staging |
| `../../scripts/vps/merge_vps_data.py` | Merge dedup → canonico + heartbeat staleness |
| `../../scripts/vps/shutdown_vps.ps1` | Spegnimento a passi (sopra); usa `settle_expired.py` |
