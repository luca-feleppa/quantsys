# The remote commands inside scripts/vps/*.ps1, run against a fake server: `ssh` is a function
# that hands the command to a local bash, `systemctl` a stub. Nothing connects anywhere, and
# the scripts themselves are never executed: the piece under test is cut out of the file.
import os
import shutil
import subprocess
from pathlib import Path

import pytest

VPS = Path(__file__).resolve().parents[1] / "scripts" / "vps"
PS = shutil.which("powershell")
GIT = shutil.which("git")
# Git's bash, not the WSL launcher of System32.
BASH = next((p for q in (Path(GIT).parents if GIT else []) if (p := q / "bin" / "bash.exe").exists()), None)
needs_ps = pytest.mark.skipif(not PS, reason="Windows PowerShell only")
needs_both = pytest.mark.skipif(not (PS and BASH), reason="Windows PowerShell and Git bash only")


def powershell(code, cwd, **env):
    return subprocess.run([PS, "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", "-Command", code],
                          capture_output=True, text=True, cwd=cwd, env=os.environ | env, timeout=100)


# Defines in PowerShell the first node of `kind` whose text starts with `start`.
def cut(script, kind, start):
    return (f"$ast = [Management.Automation.Language.Parser]::ParseFile('{VPS / script}', [ref]$null, [ref]$null); "
            f"$n = @($ast.FindAll({{ param($x) $x -is [Management.Automation.Language.{kind}] -and "
            f"$x.Extent.Text.StartsWith('{start}') }}, $true))[0].Extent.Text; . ([scriptblock]::Create($n)); ")


@needs_ps
def test_every_script_is_ascii_and_parses(tmp_path):
    for f in VPS.glob("*.ps1"):
        f.read_bytes().decode("ascii")
        r = powershell(f"$e = $null; [void][Management.Automation.Language.Parser]::ParseFile('{f}', [ref]$null, [ref]$e); $e.Count", tmp_path)
        assert r.stdout.strip() == "0", (f.name, r.stdout, r.stderr)


@pytest.fixture
def server(tmp_path):
    (tmp_path / "bin").mkdir()
    (tmp_path / "bin" / "systemctl").write_text(
        '#!/bin/sh\ncase "$1 $2" in\n"is-active quantsys-volpaper.service") echo "$ACTIVE";;\n'
        '"is-enabled quantsys-volpaper.service") echo "$ENABLED";;\n'
        '"is-active "*) echo inactive;;\n"is-enabled "*) echo "${TIMER:-disabled}";;\nesac\n', encoding="utf-8", newline="\n")
    head = (f"$RemoteRoot = 'srv'; $VpsSshOpts = @(); $SshOpts = @(); $VpsHost = 'none'; "
            f"function ssh {{ & '{BASH}' -c ('PATH=$PWD/bin:$PATH; ' + $args[-1]) }}; ")
    return tmp_path, head


@needs_both
@pytest.mark.parametrize("active, enabled, timer, stopped", [
    ("inactive", "disabled", "disabled", True), ("failed", "disabled", "disabled", True),
    ("active", "enabled", "enabled", False), ("activating", "disabled", "disabled", False),
    ("inactive", "enabled", "disabled", False), ("inactive", "disabled", "enabled", False)])
def test_settle_waits_for_a_service_that_cannot_come_back(server, active, enabled, timer, stopped):
    tmp, head = server
    r = powershell(head + cut("shutdown_vps.ps1", "AssignmentStatementAst", "$stopped") + "ssh none $stopped; $LASTEXITCODE",
                   tmp, ACTIVE=active, ENABLED=enabled, TIMER=timer)
    assert (r.stdout.split()[-1] == "0") is stopped, r.stdout + r.stderr


@needs_both
def test_server_list_covers_every_data_file_and_names_the_services(server):
    tmp, head = server
    want = ["data/iv/chain/c_1.parquet", "data/orderbook/o_1.parquet", "data/deribit_trades/t_1.parquet",
            "data/iv/atm_30h.parquet", "data/iv/dvol.parquet", "results/vol_paper/trades.jsonl",
            "results/vol_paper/position.json"]
    for f in want + ["data/iv/chain/.c_1_x.parquet.tmp", "data/iv/mfiv_30h.parquet", "results/vol_paper/notes.txt"]:
        (tmp / "srv" / f).parent.mkdir(parents=True, exist_ok=True)
        (tmp / "srv" / f).write_bytes(b"12345")
    code = head + "$ErrorActionPreference = 'Stop'; "
    for v in ("$IvFiles", "$VpFiles"):
        code += cut("pull_vps_data.ps1", "AssignmentStatementAst", v)
    r = powershell(code + cut("pull_vps_data.ps1", "FunctionDefinitionAst", "function Get-ServerList") + "Get-ServerList",
                   tmp, ACTIVE="activating")
    lines = r.stdout.split("\n")[:-1]
    assert sorted(x for x in lines if x[0] != "#") == sorted(f"5 srv/{f}" for f in want), r.stdout + r.stderr
    assert lines[0].startswith("#listed 20") and "#unit quantsys-volpaper.service activating" in lines
    # a folder missing on the server is an error, not a shorter list.
    shutil.move(tmp / "srv" / "data" / "orderbook", tmp / "gone")
    r = powershell(code + cut("pull_vps_data.ps1", "FunctionDefinitionAst", "function Get-ServerList") + "Get-ServerList", tmp)
    assert r.returncode != 0


# The list of what no pull covers is the last look before the server is wiped: empty must mean empty.
@needs_both
def test_leftover_list_shows_the_file_and_fails_when_git_fails(server):
    tmp, head = server
    (tmp / "srv" / "data").mkdir(parents=True)
    (tmp / "srv" / "data" / "only here.parquet").write_bytes(b"12345")
    code = head + "$Root = 'srv'; " + cut("shutdown_vps.ps1", "AssignmentStatementAst", "$status") + "ssh none $status; $LASTEXITCODE"
    r = powershell(code, tmp, GIT_CEILING_DIRECTORIES=str(tmp))         # srv is not a repository: git refuses
    assert r.stdout.split()[-1] == "2" and "LIST FAILED" in r.stdout, r.stdout + r.stderr
    subprocess.run([GIT, "init", "-q", str(tmp / "srv")], check=True)
    r = powershell(code, tmp, GIT_CEILING_DIRECTORIES=str(tmp))
    assert r.stdout.split()[-1] == "0" and "5 data/only here.parquet" in r.stdout, r.stdout + r.stderr
