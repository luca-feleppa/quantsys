# SHUTDOWN of the VPS before the contract ends (home side), one step per call:
#   .\scripts\vps\shutdown_vps.ps1                   read-only: units, open position, files no pull covers
#   .\scripts\vps\shutdown_vps.ps1 -StopForwardTest  1. stops and disables 04b AND its daily restart timer
#   .\scripts\vps\shutdown_vps.ps1 -Settle           2. after the expiry: settles the last position, no order
#   .\scripts\vps\shutdown_vps.ps1 -StopCollectors   3. stops and disables the three collectors
# 04b often settles and reopens within the same tick, so step 1 goes BEFORE the 08:00 UTC
# expiry (07:10-07:50 UTC) and step 2 after 08:05 UTC. After step 3: last pull and
# verify_vps_pull.py. Deleting data and keys on the server is not automated on purpose.
# Encoding note: ASCII-only (PS 5.1 reads BOM-less .ps1 as cp1252).
param([switch]$StopForwardTest, [switch]$Settle, [switch]$StopCollectors)

$ErrorActionPreference = "Stop"
if (([int][bool]$StopForwardTest + [int][bool]$Settle + [int][bool]$StopCollectors) -gt 1) { throw "one step per call" }
$ProjRoot = (Resolve-Path (Join-Path $PSScriptRoot "..\..")).Path
. (Join-Path $PSScriptRoot "common.ps1")
$cfg = Get-VpsConfig -SecretsPath (Join-Path $ProjRoot "config\secrets.yaml")
if (-not $cfg.Host) { throw "vps.host missing from config/secrets.yaml" }
$Root = if ($cfg.RemoteRoot) { $cfg.RemoteRoot } else { "/opt/quantsys" }

if ($StopForwardTest) {
    # a tick runs at hh:01:30 and may be sending the two orders of a new straddle.
    $minute = (Get-Date).ToUniversalTime().Minute
    if ($minute -lt 10 -or $minute -gt 55) { throw "too close to the hourly tick: use minutes 10-55" }
    ssh @VpsSshOpts $cfg.Host "systemctl disable --now quantsys-volpaper-restart.timer quantsys-volpaper.service"
    if ($LASTEXITCODE -ne 0) { throw "stop failed (exit $LASTEXITCODE)" }
}

if ($Settle -or $StopCollectors) {
    # "not active" is not enough: a crash loop reads "activating", and an enabled unit or its
    # timer starts 04b again.
    $stopped = "for u in quantsys-volpaper.service quantsys-volpaper-restart.timer; do " +
        "systemctl is-active `$u | grep -qxE 'inactive|failed' || exit 1; " +
        "systemctl is-enabled `$u | grep -qxE 'disabled|masked' || exit 1; done"
    ssh @VpsSshOpts $cfg.Host $stopped
    if ($LASTEXITCODE -ne 0) { throw "04b or its timer still active, restarting or enabled, or server unreachable: run -StopForwardTest first" }
}
if ($Settle) {
    scp -q @VpsSshOpts (Join-Path $PSScriptRoot "settle_expired.py") "$($cfg.Host):/tmp/settle_expired.py"
    if ($LASTEXITCODE -ne 0) { throw "copy failed (exit $LASTEXITCODE)" }
    ssh @VpsSshOpts $cfg.Host "cd $Root && runuser -u quantsys -- .venv/bin/python /tmp/settle_expired.py"
    if ($LASTEXITCODE -ne 0) { throw "not settled (exit $LASTEXITCODE): read the lines above" }
}
if ($StopCollectors) {
    # every tick is written atomically, so nothing is held in memory.
    ssh @VpsSshOpts $cfg.Host "systemctl disable --now quantsys-iv.service quantsys-ob.service quantsys-trades.service"
    if ($LASTEXITCODE -ne 0) { throw "stop failed (exit $LASTEXITCODE)" }
}

# $-signs meant for the remote shell are escaped with a backtick. If git cannot list the files the
# step fails: an empty list would read as "nothing left behind".
$status = "date -u '+now %F %T UTC'; " +
    "for u in quantsys-volpaper.service quantsys-volpaper-restart.timer quantsys-iv.service quantsys-ob.service quantsys-trades.service; " +
    "do echo `$u: `$(systemctl is-active `$u) `$(systemctl is-enabled `$u); done; cd $Root; " +
    "if [ -f results/vol_paper/position.json ]; then grep -E 'entry_ts|expiry_ms' results/vol_paper/position.json; else echo 'book flat'; fi; " +
    "echo 'leftovers outside the project, to delete by hand (names only):'; ls -d /root/bak_* /tmp/settle_expired.py 2>/dev/null; " +
    "echo 'untracked files no pull covers (bytes, path):'; set -o pipefail; git ls-files --others data results logs | " +
    "{ grep -vE '^data/(iv/chain|orderbook|deribit_trades)/[^/]*[.]parquet`$|^data/iv/(atm_30h|dvol|atm_greeks)[.]parquet`$|^results/vol_paper/(forecasts[.]parquet|(trades|hedge_ledger|exec_diag|adaptive)[.]jsonl|(position|hedge_state|adaptive_entry_journal)[.]json)`$' || true; } | xargs -r -d '\n' stat -c '%s %n' || " +
    "{ echo 'LIST FAILED: delete nothing on the server'; exit 2; }"
ssh @VpsSshOpts $cfg.Host $status
if ($LASTEXITCODE -gt 1) { throw "status failed (exit $LASTEXITCODE)" }
