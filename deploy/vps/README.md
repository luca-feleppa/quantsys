🇬🇧 English · [🇮🇹 Italiano](README.it.md)

# 24/7 collector VPS deploy

Kit for the three lightweight collectors (`01c_iv_poller`, `01d_orderbook_recorder`, `01e_trades_recorder`) on an always-on Linux VPS (Ubuntu 24.04 or Debian 12+) (2026-06-24 decision; entry-level EU VPS purchased 2026-07-14; 01e added 2026-07-16). Goal: remove PC-off gaps in the IV series (non-regenerable data), unblock B1 (continuous L2 book), make the `04b` forward test replayable offline, and accumulate option trades for realized spreads (API retention ~24h: also not reconstructible ex-post). The collectors only hit public unauthenticated endpoints; the `04b` forward test, on the server since 2026-07-18, uses the testnet API key in `config/secrets.yaml`. Training/GPU stay home.

## Deploy sequence

**0. Geo-test — BEFORE installing anything.** If Binance returns 451 the IP is geo-blocked: return the VPS within the withdrawal window, there is no workaround.

```bash
# sul VPS appena provisionato / on the freshly provisioned VPS
curl -sO https://raw.githubusercontent.com/luca-feleppa/quantsys/main/deploy/vps/geo_test.sh \
  || scp deploy/vps/geo_test.sh root@<ip>:   # se il repo è privato / if the repo is private
bash geo_test.sh          # atteso/expected: VERDETTO PASS
```

**1. Deploy key (private repo).** Generate a dedicated key on the VPS and add it on GitHub → repo → Settings → Deploy keys (read-only):

```bash
ssh-keygen -t ed25519 -N "" -f ~/.ssh/id_ed25519 -C "quantsys-vps"
cat ~/.ssh/id_ed25519.pub   # → incolla su GitHub / paste into GitHub
```

⚠ The key is **passphrase-less out of necessity**: `git pull` runs unattended under systemd and a passphrase would block it. Mitigations: **read-only** deploy key **scoped to this repo only** (not a user key), `600` permissions, SSH-only `ufw`. The key used **from the workstation to the VPS** is a different thing: that one is interactive and **must** carry a passphrase.

**2. One-shot setup** (as root; does packages, `quantsys` user, ufw, clone, venv with CPU torch, `--once` smoke, active systemd units):

```bash
git clone git@github.com:luca-feleppa/quantsys.git /opt/quantsys   # solo la prima volta / first time only
bash /opt/quantsys/deploy/vps/setup_vps.sh
```

**3. Verify.** Live logs and parquet presence:

```bash
journalctl -u quantsys-iv -u quantsys-ob -u quantsys-trades -f
find /opt/quantsys/data -name '*.parquet' -newermt '-1 hour'
```

**4. Sync back home** (Windows, from the project root; downloads into `data/vps_staging/` and merges+heartbeats into the canonical copy):

```powershell
.\scripts\vps\pull_vps_data.ps1   # host letto da config/secrets.yaml → vps.host (privato, gitignored)
```

## Data semantics

Dual polling (home on + VPS) duplicates ticks **by design**: the merge deduplicates (`atm_30h`/`dvol` on `timestamp`; `chain/*` on `snapshot_ts+instrument_name`; `orderbook/*` on `timestamp+symbol`; `deribit_trades/*` on `trade_id`) and sorts, with atomic writes. The canonical copy stays home (`data/iv/`, `data/orderbook/`, `data/deribit_trades/`); the VPS is the continuity source and the redundancy copy of the IV asset. `01d` and `01e` live ONLY on the VPS (no home instance). `04b` runs only on the VPS (since 2026-07-18). For the same key home's row stays, except in `dvol.parquet` and in the `04b` records, where the server's wins: the poller rewrites the hour in progress until it closes. ⚠ Any trades replayed offline over PC-off hours do NOT retroactively enter the v1 gate (pre-registered sample): they go to separate files.

## Shutdown before the contract ends

**Brought forward to 2027-01-02 on the author's instruction (D-78):** `04b`, its timer and the three collectors are stopped and disabled since 12:14 UTC. What remains, in order: pull and check, settlement of the last position (expires 01-03 at 08:00 UTC) and deletion. The table below is the calendar as first planned; the order of the steps does not change.

Contract cancelled on 2026-12-29: it ends on **2027-02-13** and that day the provider deletes the data; the last useful day is the 12th (D-70). One step at a time, from home, from the project root. Without options `shutdown_vps.ps1` only reads: services, open position, files that exist only on the server.

| When (UTC) | Command | Expected outcome |
|---|---|---|
| 2027-01-07, 07:10-07:50 | `shutdown_vps.ps1 -StopForwardTest` | service and timer `inactive disabled` |
| 2027-01-07, after 08:05 | `shutdown_vps.ps1 -Settle` | `SETTLED` or `FLAT`, then `book flat`. `NOT EXPIRED` or `WAIT`: repeat later |
| right after | `pull_vps_data.ps1 -Days 400`, then `python scripts/archive_data.py data/iv data/orderbook data/deribit_trades data/vps_staging results/vol_paper --to D:/quantsys_archive/server_20270107` | the last settlement is at home (the warning about stale forecasts is expected) and `VERIFIED`: if something goes wrong on the 12th, at most five days are missing |
| 2027-01-07 | `shutdown_vps.ps1` with no options | read the list `untracked files no pull covers`: what is needed is copied by hand by the 12th. `COMPLETE` does **not** cover those files. `LIST FAILED`: delete nothing |
| 2027-01-12 | `shutdown_vps.ps1 -StopCollectors` | five units `inactive disabled` |
| 2027-01-12 | `pull_vps_data.ps1 -Days 400`, then again with `-NoMerge` | about 25 minutes each |
| 2027-01-12 | `python scripts/archive_data.py data/iv data/orderbook data/deribit_trades data/vps_staging results/vol_paper --to D:/quantsys_archive/server_final` | `VERIFIED`. No collector may run at home; to repeat it, a new folder name is needed |
| 2027-01-12 | `python scripts/vps/verify_vps_pull.py --archived D:/quantsys_archive/server_final` (about 3 minutes) | `COMPLETE`, exit 0. It needs stopped services, no open position and a server list less than 24 hours old; it compares the values of every row. A row with the same key and other values passes only if the server's file is in the archive, byte for byte (known: one in the book, 2026-07-16 17:14:25) |
| by 2027-02-10, only with exit 0 | run `pull_vps_data.ps1 -Days 400 -NoMerge` and `verify_vps_pull.py` again; then by hand, in this order: revoke the testnet API key and the deploy key; delete data, logs, the systemd journal, `config/secrets.yaml`, keys and the leftovers outside the project listed by `shutdown_vps.ps1` | — |
| after the deletion | by hand: correct the present-tense statements about forward test and collectors (README §1, §3 and §6.2, `START` §5.3bis, `STATUS`) in both languages | done on 2027-01-02; the home routine skips the server by itself from that day |

⚠ `04b` is stopped **before** the 08 UTC expiry, not after: it often settles the position and opens another one in the same tick (48 times out of 77 since it has run on the server). The last position expires by itself; `-Settle` records it with `04b`'s own function and cannot send orders.

## Kit files

| File | Description |
|---|---|
| `geo_test.sh` | Binance 451 + Deribit prod/testnet check, pre-install |
| `setup_vps.sh` | Idempotent one-shot provisioning (root) |
| `requirements-vps.txt` | Minimal collector deps (+ CPU torch separately) |
| `quantsys-iv.service` | 01c systemd unit (10-min tick, `Restart=always`) |
| `quantsys-ob.service` | 01d systemd unit (5 s polling, `Restart=always`) |
| `quantsys-trades.service` | 01e systemd unit (10-min tick, `Restart=always`) |
| `../../scripts/vps/pull_vps_data.ps1` | Home-side scp pull → staging |
| `../../scripts/vps/merge_vps_data.py` | Dedup merge → canonical + staleness heartbeat |
| `../../scripts/vps/shutdown_vps.ps1` | Step-by-step shutdown (above); uses `settle_expired.py` |
