# Guard of CONF1: a bad download is a NO-GO, the judge reads the saved files, a PASS can be withdrawn and never created.
import importlib.util
import json
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

_s = importlib.util.spec_from_file_location("conf1_guard", Path(__file__).resolve().parents[1] / "scripts/vol/conf1_guard.py")
G = importlib.util.module_from_spec(_s)
_s.loader.exec_module(G)
J, H1 = G.J, pd.Timedelta(hours=1)
HOLE, DAY = pd.Timestamp("2027-03-10 12:00", tz="UTC"), "20271024"


# Same rule as the real windows, without the frozen files: a label needs 120 bars that traded.
def fake_windows(raw, funding, lay, t):
    empty = pd.Series((raw["volume"] == 0).values, G.naive(raw)).rolling(J.WINDOW).sum().shift(1)
    return None, empty.reindex(t).eq(0).values


def candles(end="2027-10-24 09:00"):
    t = pd.date_range("2026-01-01", end, freq="h", tz="UTC")
    c = 100 * np.exp(np.cumsum(np.random.default_rng(0).normal(0, .005, len(t))))
    return pd.DataFrame({"open_time": t, "open": c, "high": c, "low": c, "close": c, "volume": 1.0})


@pytest.fixture
def world(tmp_path, monkeypatch):
    w = {"raw": candles(), "base": candles("2026-10-21 18:00"), "now": pd.Timestamp("2027-10-24 09:30", tz="UTC")}
    w["funding"] = pd.DataFrame({"open_time": pd.date_range("2026-01-01", "2027-10-24", freq="8h", tz="UTC"), "funding_rate": 1e-4})
    (tmp_path / "frozen").mkdir()
    (tmp_path / "frozen/layout.json").write_text("{}", encoding="utf-8")
    for k, v in {"HOME": tmp_path, "OUT": tmp_path, "FROZEN": tmp_path / "frozen", "windows": fake_windows, "assert_frozen": lambda: None}.items():
        monkeypatch.setattr(J, k, v)
    monkeypatch.setattr(G, "BASE", tmp_path / "base.parquet")
    monkeypatch.setattr(G, "utcnow", lambda: w["now"])
    monkeypatch.setattr(G, "fetch", lambda first, folder: (w["raw"].copy(), w["funding"].copy()))

    def go(**k):
        w["base"].to_parquet(G.BASE)
        return G.prepare(**k)
    return w, go, tmp_path


def test_a_complete_source_is_a_go(world):
    r = world[1]()
    assert (r["verdict"], r["usable"], r["labels"], r["missing_bars"], r["zero_volume_bars"]) == ("GO", 8760, 8760, [], [])
    assert r["last_bar_needed"] == "2027-10-23 05:00:00" and r["last_bar"] == "2027-10-24 08:00:00"      # the open bar is left out


def test_not_before_its_date_unless_rehearsal(world):
    w, go, home = world
    w["now"] = pd.Timestamp("2027-10-23 06:59", tz="UTC")
    with pytest.raises(SystemExit):
        go()
    w["now"] = pd.Timestamp("2026-12-24 10:00", tz="UTC")
    r = go(rehearsal=True)
    x = pd.read_parquet(home / "rehearsal_20261224" / G.CANDLES)
    assert r["verdict"] == "GO" and x["open_time"].max() < pd.Timestamp(J.START, tz="UTC")               # nothing reserved on disk
    assert not J.report("read").exists()


# With 90% of the labels left, the frozen judge would read.
def test_a_source_that_ends_early_is_a_no_go(world):
    w, go, _ = world
    w["raw"] = w["raw"][w["raw"]["open_time"] < pd.Timestamp("2027-09-18", tz="UTC")]
    r = go()
    assert r["verdict"] == "NO-GO" and "stop at" in r["why"][0] and r["coverage"] > J.MIN_COVERAGE


@pytest.mark.parametrize("change, word", [
    (lambda w: w.update(funding=w["funding"][w["funding"]["open_time"] < pd.Timestamp("2027-06-01", tz="UTC")]), "funding"),
    (lambda w: w.update(raw=w["raw"].assign(open_time=w["raw"]["open_time"].where(w["raw"]["open_time"] != HOLE, HOLE + pd.Timedelta("28min")))), "off the hour"),
    (lambda w: w.update(raw=pd.concat([w["raw"], w["raw"][w["raw"]["open_time"] == HOLE]])), "repeated"),
    (lambda w: w.update(raw=w["raw"].assign(high=w["raw"]["high"].where(w["raw"]["open_time"] != HOLE))), "undefined values"),
    (lambda w: w.update(base=w["raw"], raw=w["raw"][w["raw"]["open_time"] != HOLE]), "not in the source")])
def test_other_defects_the_judge_would_not_see(world, change, word):
    change(world[0])
    r = world[1]()
    assert r["verdict"] == "NO-GO" and word in " ".join(r["why"])


def test_missing_and_empty_bars_are_listed_with_their_cost(world):
    w, go, _ = world
    empty = HOLE + pd.Timedelta(days=60)
    w["raw"].loc[w["raw"]["open_time"] == empty, "volume"] = 0.0
    w["raw"] = w["raw"][w["raw"]["open_time"] != HOLE]
    r = go()
    assert r["missing_bars"] == [["2027-03-10 12:00:00"] * 2 + [1, 151]]
    assert r["zero_volume_bars"] == [["2027-05-09 12:00:00", 120]] and r["usable"] == 8760 - 151 - 120
    assert r["verdict"] == "GO"                                         # a hole of the exchange is stated, not repaired


def test_a_partial_bar_in_the_base_is_found(world):
    w, go, _ = world
    w["base"].loc[w["base"].index[-1], ["close", "volume"]] = [1.0, 0.1]
    r = go()
    assert r["against_base"]["changed"] == [["2026-10-21 18:00:00", ["close", "volume"]]]


def test_a_rehearsal_does_not_compare_reserved_values(world):
    w, go, _ = world
    w["base"] = w["raw"].assign(volume=2.0)
    w["now"] = pd.Timestamp("2026-12-24 10:00", tz="UTC")
    assert max(t for t, _ in go(rehearsal=True)["against_base"]["changed"]) < J.START


def test_prepare_never_overwrites(world):
    w, go, home = world
    go()
    before = {p.name: p.read_bytes() for p in (home / f"reading_{DAY}").iterdir()}
    w["raw"] = w["raw"].assign(volume=2.0)
    assert go()["folder"].endswith(f"reading_{DAY}_2")
    assert before == {p.name: p.read_bytes() for p in (home / f"reading_{DAY}").iterdir()}


def test_read_refuses(world, monkeypatch):
    w, go, home = world
    monkeypatch.setattr(J, "main", lambda: pytest.fail("the judge was started"))
    monkeypatch.setattr("sys.argv", ["x", "read"])
    with pytest.raises(SystemExit, match="once"):
        G.main()
    with pytest.raises(SystemExit, match="no folder"):
        G.read()
    good = w["raw"]
    go()
    w["raw"] = good[:-500]
    go()
    with pytest.raises(SystemExit, match="not a GO"):                   # the last folder of the day decides
        G.read()
    w["raw"] = good
    p = Path(go()["folder"]) / G.CANDLES
    x = p.read_bytes()
    p.write_bytes(x + b"0")
    with pytest.raises(SystemExit, match="not the ones"):
        G.read()
    p.write_bytes(x)
    w["now"] += pd.Timedelta(days=1)
    with pytest.raises(SystemExit, match="no folder"):
        G.read()
    w["now"] -= pd.Timedelta(days=1)
    J.report("read").write_text("{}", encoding="utf-8")
    with pytest.raises(SystemExit, match="already exists"):
        G.read()


def test_a_rehearsal_cannot_be_read(world, monkeypatch):
    w, go, home = world
    w["now"] = pd.Timestamp("2026-12-24 10:00", tz="UTC")
    go(rehearsal=True)
    (home / "rehearsal_20261224").rename(home / "reading_20261224")
    monkeypatch.setattr(J, "main", lambda: pytest.fail("the judge was started"))
    with pytest.raises(SystemExit, match="not a GO"):
        G.read()


# The judge's own main and confirm run: only its models are replaced.
def test_the_judge_receives_the_saved_frames(world, monkeypatch):
    w, go, home = world
    go()
    want, seen, old = w["raw"][w["raw"]["open_time"] < pd.Timestamp("2027-10-23 06:00", tz="UTC")], [], J.download
    w["raw"] = w["raw"].assign(close=1.0)                               # the source changes after prepare
    monkeypatch.setattr(J, "due", lambda now: True)
    monkeypatch.setattr(J, "rebuild", lambda raw, funding: seen.append(raw) or {"verdict": "REPRODUCED"})
    monkeypatch.setattr(J, "forecasts", lambda raw, funding, grid: seen.append(raw) or frame())
    assert G.read() == 0
    assert len(seen) == 2 and all(np.array_equal(x["close"], want["close"]) and list(G.naive(x)) == list(G.naive(want)) for x in seen)
    assert J.download is old and json.loads(J.report("read").read_text(encoding="utf-8"))["H1"]["outcome"] == "PASS"
    with pytest.raises(SystemExit, match="already exists"):
        G.read()


def frame(g3=.3, nn=.4, wls=.8):
    t, g = pd.date_range(J.START, J.END, freq="h", inclusive="left"), np.random.default_rng(0)
    y = g.normal(-7, 1, len(t))
    f = pd.DataFrame({"y": y} | {k: y + g.normal(0, s, len(t)) for k, s in {"g3": g3, "nn": nn, "wls": wls}.items()}, index=t)
    return f.assign(g2=f["g3"])


def verdicts(f, floor=()):
    bad = pd.DataFrame({"wls": np.isin(np.arange(len(f)), floor), "lag": False}, index=f.index)
    r = J.judge(f)
    return [r[h]["outcome"] for h in J.TESTS], G.final(f, r, bad)


def test_a_solid_pass_is_confirmed_also_with_harmless_floor_hours():
    for floor in ((), range(5)):
        judge, out = verdicts(frame(), floor)
        assert judge == ["PASS"] * 3 and [v["final"] for v in out.values()] == ["CONFIRMED"] * 3
    assert out["H1"]["floor_hours"] == 5 and out["H2"]["floor_hours"] == 0 and "p_24" in out["H1"]


def test_a_pass_made_by_floor_hours_is_withdrawn_with_all_that_follow():
    f, k = frame(.3, .4, .3), np.arange(0, 8760, 100)
    f.iloc[k, f.columns.get_loc("wls")] = f["y"].iloc[k] - 5
    judge, out = verdicts(f, k)
    assert judge == ["PASS"] * 3 and [v["final"] for v in out.values()] == ["NOT CONFIRMED"] * 3
    assert "floor" in out["H1"]["why"][0] and out["H2"]["why"] == ["an earlier hypothesis is not confirmed"]


@pytest.mark.parametrize("which", ["p_50", "p_24"])
def test_either_calibrated_p_withdraws(monkeypatch, which):
    real = G.numbers
    monkeypatch.setattr(G, "numbers", lambda *a: real(*a) | {which: 0.051})
    judge, out = verdicts(frame())
    assert judge == ["PASS"] * 3 and {v["final"] for v in out.values()} == {"NOT CONFIRMED"}


def test_never_creates_a_pass(monkeypatch):
    judge, out = verdicts(frame(.8, .3, .8))                            # H3 alone would pass every number
    assert judge == ["FAIL", "NOT_TESTED", "NOT_TESTED"] and out["H3"]["ratio"] < J.CLAIM
    assert {v["final"] for v in out.values()} == {"NOT CONFIRMED"}
    f = frame()
    clean = pd.DataFrame(False, index=f.index, columns=["wls", "lag"])
    with pytest.raises(SystemExit, match="do not give the ratio"):      # report and forecasts must belong together
        G.final(f, {h: {"ratio": .5, "outcome": "PASS"} for h in J.TESTS}, clean)
    monkeypatch.setattr(G, "numbers", lambda *a: {"ratio": .5, "p_rule": 0.0, "p_50": 0.0, "p_24": 0.0})
    for o in ("FAIL", "NOT_TESTED"):
        res = {h: {"ratio": .5, "outcome": o} for h in J.TESTS}
        assert {v["final"] for v in G.final(f, res, clean).values()} == {"NOT CONFIRMED"}


@pytest.mark.skipif(not (J.FROZEN / "layout.json").exists(), reason="the frozen files are outside git")
def test_costs_from_the_real_feature_code():
    grid = pd.date_range("2030-01-01", "2030-03-01", freq="h")
    full = pd.date_range(grid[0] - pd.Timedelta(days=G.WARMUP_D), grid[-1] + 30 * H1, freq="h")
    z = pd.Timestamp("2030-02-01 12:00")
    assert G.usable(full, np.zeros(len(full), bool), grid).all()
    lost = grid[~G.usable(full, np.asarray(full == z), grid)]
    assert (lost[0], len(lost)) == (z + H1, 125)                        # 120 bars of window and 5 of lagged inputs
