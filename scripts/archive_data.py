# DATED ARCHIVE of the data that cannot be regenerated, on another drive.
#   python scripts/archive_data.py data/iv data/orderbook ... --to D:/quantsys_archive/home_20261224
#   python scripts/archive_data.py --check D:/quantsys_archive/home_20261224     (any time later)
# SHA256SUMS holds the hashes of the SOURCE bytes and is written last: a folder without it
# is an interrupted copy. Then every copied file is read back and compared. `sha256sum -c
# SHA256SUMS` inside the archive gives the same answer without this script.
# Never deletes and never overwrites: it refuses a destination that exists. The read-back
# right after a copy may be served by the OS cache: repeat --check after a reboot.
import argparse
import hashlib
import re
import shutil
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SUMS = "SHA256SUMS"
CHUNK = 1 << 22
SECRET = re.compile(r"^(\.env.*|secrets?(\..*)?|credentials?(\..*)?|service-account.*|id_(rsa|ed25519|ecdsa|dsa).*"
                    r"|.*\.(pem|key|p12|pfx|ppk))$", re.IGNORECASE)


class Refused(Exception):
    pass


def sha256(path: Path, copy_to: Path | None = None) -> str:
    h = hashlib.sha256()
    out = open(copy_to, "xb") if copy_to else None          # "x": never over an existing file
    try:
        with open(path, "rb") as f:
            while chunk := f.read(CHUNK):
                h.update(chunk)
                if out:
                    out.write(chunk)
    finally:
        if out:
            out.close()
    return h.hexdigest()


# {archive path: (source, size, mtime)} and the folders, hidden ones included. Links are refused:
# following them could leave the tree, skipping them would be a silent hole.
def listing(folders: list, root: Path) -> tuple[dict, list]:
    files, dirs = {}, []
    for folder in folders:
        if not folder.is_dir():
            raise Refused(f"not a folder: {folder}")
        if not folder.resolve().is_relative_to(root.resolve()):
            raise Refused(f"outside the project: {folder}")
        for p in [folder, *sorted(folder.rglob("*"))]:
            rel = p.absolute().relative_to(root).as_posix()
            if any(SECRET.match(part) for part in rel.split("/")):
                raise Refused(f"looks like a secrets path, nothing copied: {rel}")
            if p.is_symlink() or p.is_junction():
                raise Refused(f"link, nothing copied: {rel}")
            if p.is_dir():
                dirs.append(rel)
            else:
                st = p.stat()
                files[rel] = (p, st.st_size, st.st_mtime_ns)
    return files, dirs


def archive(folders: list, dest: Path, root: Path = ROOT) -> list:
    folders, dest = [root / f for f in folders], dest.absolute()
    if dest.exists():
        raise Refused(f"destination exists, never overwritten: {dest}")
    if any(dest.is_relative_to(f.absolute()) for f in folders):
        raise Refused("destination inside a source folder")
    files, dirs = listing(folders, root)
    if not files:
        raise Refused("no file to copy")
    total = sum(size for _, size, _ in files.values())
    parent = next((p for p in dest.parents if p.exists()), None)
    if parent is None:
        raise Refused(f"drive not found: {dest}")
    if shutil.disk_usage(parent).free < total * 1.05 + (1 << 28):
        raise Refused(f"not enough space: {total / 1e9:.2f} GB needed plus a margin")
    if parent.stat().st_dev == root.stat().st_dev:
        print("WARNING: same drive as the project, a disk failure takes both copies")
    print(f"copying {len(files)} files, {total:,} bytes", flush=True)
    dest.mkdir(parents=True)
    for d in dirs:
        (dest / d).mkdir(parents=True, exist_ok=True)
    sums = {}
    for rel, (src, _, _) in files.items():
        sums[rel] = sha256(src, dest / rel)
        shutil.copystat(src, dest / rel)
    with open(dest / SUMS, "x", encoding="utf-8", newline="\n") as f:
        f.writelines(f"{h}  {rel}\n" for rel, h in sums.items())
    problems = check(dest)
    after, _ = listing(folders, root)
    return problems + [f"{r}: source changed during the copy, archive again in a new folder"
                       for r in sorted(set(files) | set(after)) if files.get(r) != after.get(r)]


def check(dest: Path) -> list:
    if not (dest / SUMS).exists():
        return [f"no {SUMS}: interrupted copy or not an archive"]
    want = {}
    for line in (dest / SUMS).read_text(encoding="utf-8").splitlines():
        h, rel = line.split("  ", 1)
        want[rel] = h
    have = {p.relative_to(dest).as_posix(): p for p in dest.rglob("*") if p.is_file()}
    have.pop(SUMS)
    problems = [f"{r}: missing" for r in sorted(set(want) - set(have))]
    problems += [f"{r}: not in {SUMS}" for r in sorted(set(have) - set(want))]
    ok = size = 0
    for rel in sorted(set(want) & set(have)):
        try:
            same = sha256(have[rel]) == want[rel]
        except OSError as e:
            problems.append(f"{rel}: unreadable ({type(e).__name__})")
            continue
        if same:
            ok, size = ok + 1, size + have[rel].stat().st_size
        else:
            problems.append(f"{rel}: hash differs")
    if not want:
        problems.append(f"{SUMS} is empty")
    print(f"{ok} of {len(want)} files match their hash, {size:,} bytes read", flush=True)
    return problems


def main() -> int:
    for st in (sys.stdout, sys.stderr):
        st.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="Archivio datato con hash / dated archive with hashes")
    ap.add_argument("folders", nargs="*", type=Path, help="cartelle dalla root / folders from the root")
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--to", type=Path, help="cartella nuova / new folder")
    g.add_argument("--check", type=Path, help="ri-verifica un archivio / re-verify an archive")
    a = ap.parse_args()
    t0 = time.time()
    try:
        problems = check(a.check) if a.check else archive(a.folders, a.to)
    except Refused as e:
        print(f"REFUSED: {e}")
        return 2
    print("\n".join(problems) if problems else f"VERIFIED: every file matches ({time.time() - t0:.0f} s)")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
