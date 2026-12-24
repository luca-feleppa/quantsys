# The archive is the only second copy of data that cannot be downloaded again.
import importlib.util
from pathlib import Path

import pytest

_s = importlib.util.spec_from_file_location("archive_data", Path(__file__).resolve().parents[1] / "scripts" / "archive_data.py")
A = importlib.util.module_from_spec(_s)
_s.loader.exec_module(A)
SRC = [Path("data/x")]


@pytest.fixture
def src(tmp_path):
    root = tmp_path / "proj"
    (root / "data" / "x" / "chain").mkdir(parents=True)
    (root / "data" / "x" / "empty").mkdir()
    (root / "data" / "x" / "atm.parquet").write_bytes(b"a" * 1000)
    (root / "data" / "x" / "chain" / ".hidden").write_bytes(b"")
    return root, tmp_path / "out" / "home_1"


def snap(root):
    return {p: (p.stat().st_size, p.stat().st_mtime_ns) for p in root.rglob("*")}


def test_copies_everything_and_leaves_the_source_alone(src):
    root, out = src
    before = snap(root)
    assert A.archive(SRC, out, root) == []
    assert snap(root) == before
    assert (out / "data/x/atm.parquet").read_bytes() == b"a" * 1000
    assert (out / "data/x/chain/.hidden").exists() and (out / "data/x/empty").is_dir()
    assert A.check(out) == []


def test_check_sees_damage_loss_extra_files_and_interrupted_copies(src):
    root, out = src
    A.archive(SRC, out, root)
    (out / "data/x/atm.parquet").write_bytes(b"a" * 999 + b"b")
    (out / "data/x/chain/.hidden").rename(out / "stray")
    assert sorted(A.check(out)) == ["data/x/atm.parquet: hash differs", "data/x/chain/.hidden: missing",
                                    f"stray: not in {A.SUMS}"]
    (out / A.SUMS).rename(out / "renamed")
    assert len(A.check(out)) == 1


def test_a_bad_copy_is_seen_because_hashes_come_from_the_source(src, monkeypatch):
    root, out = src
    monkeypatch.setattr(A.shutil, "copystat", lambda s, d: Path(d).write_bytes(b"x"))
    assert len(A.archive(SRC, out, root)) == 2


def test_source_changed_during_the_copy_is_reported(src, monkeypatch):
    root, out = src
    monkeypatch.setattr(A.shutil, "copystat", lambda s, d: (root / "data/x/new.parquet").write_bytes(b"x"))
    assert any("new.parquet: source changed" in p for p in A.archive(SRC, out, root))


def test_refuses_existing_destination_short_space_and_nesting(src, monkeypatch):
    root, out = src
    out.mkdir(parents=True)
    with pytest.raises(A.Refused, match="exists"):
        A.archive(SRC, out, root)
    with pytest.raises(A.Refused, match="inside"):
        A.archive(SRC, root / "data" / "x" / "y", root)
    monkeypatch.setattr(A.shutil, "disk_usage", lambda p: type("U", (), {"free": 10})())
    with pytest.raises(A.Refused, match="space"):
        A.archive(SRC, out / "new", root)
    assert not (out / "new").exists()


@pytest.mark.parametrize("name", ["secrets.yaml", ".env", ".env.local", "server.PEM", "id_rsa", "credentials.json", "secrets/x"])
def test_refuses_the_whole_run_on_a_secrets_path(src, name):
    root, out = src
    p = root / "data" / "x" / name
    p.parent.mkdir(exist_ok=True)
    p.write_bytes(b"")
    with pytest.raises(A.Refused, match="secrets path"):
        A.archive(SRC, out, root)
    assert not out.exists()
