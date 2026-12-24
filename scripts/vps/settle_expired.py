# LAST SETTLEMENT of the forward test, after its service has been stopped for good.
# Inside 04b settlement and the next entry happen in the same tick (seconds apart),
# so there is no moment with an empty book: the service is stopped BEFORE an expiry
# and the expired position is settled here, with 04b's own function.
# Sends no order: the venue object it hands over can only read delivery prices.
# Run from the project root on the machine that owns position.json (shutdown_vps.ps1 -Settle).
import importlib.util
import sys
import time
from datetime import datetime, timezone
from pathlib import Path


class DeliveryOnly:
    def __init__(self, db):
        self.delivery_price, self.delivery_skipped = db.delivery_price, db.delivery_skipped


def load_04b(root: Path):
    spec = importlib.util.spec_from_file_location("vol_paper_04b", root / "scripts" / "04b_vol_paper.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# 0 = the book is flat, 1 = still a position (not expired, or price not published yet).
def settle(mod, db) -> int:
    pos = mod.load_position()
    if pos is None:
        print("FLAT: no position to settle")
        return 0
    exp = datetime.fromtimestamp(pos["expiry_ms"] / 1000, timezone.utc)
    if time.time() * 1000 < pos["expiry_ms"]:
        print(f"NOT EXPIRED: {pos['call']} expires {exp:%Y-%m-%d %H:%M} UTC, run again after that")
        return 1
    if not mod.maybe_settle(DeliveryOnly(db), pos):
        print(f"WAIT: delivery price of {exp:%Y-%m-%d} not published yet, run again in a few minutes")
        return 1
    print(f"SETTLED: expiry {exp:%Y-%m-%d}, book flat")
    return 0


def main() -> int:
    for st in (sys.stdout, sys.stderr):
        st.reconfigure(encoding="utf-8", errors="replace")
    mod = load_04b(Path.cwd())
    return settle(mod, mod.DeribitTestnet(mod.load_config("config/default.yaml")))


if __name__ == "__main__":
    sys.exit(main())
