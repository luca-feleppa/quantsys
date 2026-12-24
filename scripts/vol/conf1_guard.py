# Guard around the single reading of CONF1. conf1_judge.py is frozen and is not edited: this file fixes the data it
# reads, and says afterwards which of its PASS hold. Order, all on one UTC day after 2027-10-23 07:00:
#   prepare   downloads candles and funding from scratch into a new data/conf1/reading_YYYYMMDD, prints GO or NO-GO.
#             On reserved dates it only counts, compares timestamps and tests equality: no score, no return.
#             --rehearsal runs before the date, shows no value and keeps no reserved bar on disk
#   read      runs the judge on the files of today's GO folder, after checking their hashes
#   after     p with fewer transforms, hours of HAR-C on its floor, final wording. It can only withdraw a PASS
import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def _load(name: str):
    s = importlib.util.spec_from_file_location(name, Path(__file__).with_name(f"{name}.py"))
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


J = _load("conf1_judge")
BASE = Path("data/raw_candles.parquet")                                 # what the judge would start from
HOUR = pd.Timedelta(hours=1)
START, END = pd.Timestamp(J.START), pd.Timestamp(J.END)
LAST = END - HOUR + J.F3.H * HOUR                                       # last bar of the last label's target
CANDLES, FUNDING = "raw_candles.parquet", "funding_rate.parquet"
WARMUP_D = 400                                                          # longer than any look-back of the features
USES_HAR = {"g3": "lag", "wls": "wls"}                                  # the trees multiply a HAR-C one bar older


def utcnow() -> pd.Timestamp:
    return pd.Timestamp.now(tz="UTC")


def fetch(first: pd.Timestamp, folder: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    from quantsys.data import fetch_funding_rate, fetch_klines          # noqa: PLC0415
    return fetch_klines("BTCUSDT", "1h", 0, str(first)), fetch_funding_rate("BTCUSDT", "2019-01-01", str(folder))


def folders(day: pd.Timestamp, kind: str = "reading") -> list:
    x = J.HOME.glob(f"{kind}_{day:%Y%m%d}*")
    return sorted(x, key=lambda p: (len(p.name), p.name))


def naive(raw: pd.DataFrame) -> pd.DatetimeIndex:
    return pd.DatetimeIndex(raw["open_time"]).tz_localize(None)


def spans(t: pd.DatetimeIndex) -> list:
    s = pd.Series(t)
    return [(g.iloc[0], g.iloc[-1], len(g)) for _, g in s.groupby((s.diff() != HOUR).cumsum())]


# Which labels the judge will keep, asked to its own code on INVENTED prices laid on the real timestamps, with an empty
# candle wherever the real one is empty. No reserved price enters.
def usable(times: pd.DatetimeIndex, empty: np.ndarray, grid: pd.DatetimeIndex) -> np.ndarray:
    k = np.asarray(times >= grid[0] - pd.Timedelta(days=WARMUP_D))
    times, empty, g = times[k], empty[k], np.random.default_rng(0)
    n, live = len(times), ~empty
    c = 100 * np.exp(np.cumsum(g.normal(0, .005, n) * live))
    o = np.where(empty, c, np.r_[c[0], c[:-1]])
    up, dn, v = *(np.exp(np.abs(g.normal(0, .002, (2, n))) * live)), g.uniform(50, 150, n) * live
    b = v * g.uniform(.3, .7, n)
    utc = times.tz_localize("UTC")
    raw = pd.DataFrame({"open_time": utc, "close_time": utc + HOUR, "open": o, "high": np.maximum(o, c) * up, "low": np.minimum(o, c) / dn,
                        "close": c, "volume": v, "quote_vol": v * c, "trades": (v * 10).astype(int), "taker_buy_vol": b, "taker_buy_quote_vol": b * c})
    ft = pd.date_range(utc[0].floor("D"), utc[-1], freq="8h")
    funding = pd.DataFrame({"open_time": ft, "funding_rate": g.normal(1e-4, 1e-5, len(ft))})
    ok = J.whole(times, grid)
    if ok.any():
        lay = json.loads((J.FROZEN / "layout.json").read_text(encoding="utf-8"))
        ok[ok] = J.windows(raw, funding, lay, grid[ok])[1]
    return ok


# Every hole and every empty candle that can touch a label, each with the labels it costs on its own.
def defects(raw: pd.DataFrame, grid: pd.DatetimeIndex, last: pd.Timestamp) -> dict:
    times, empty = naive(raw), (raw["volume"] == 0).values
    span = pd.date_range(grid[0] - J.WINDOW * HOUR, last, freq="h")
    full = pd.date_range(grid[0] - pd.Timedelta(days=WARMUP_D), last, freq="h")
    lost = lambda bars: int((~J.whole(full.difference(bars), grid)).sum())  # noqa: E731
    holes = [[str(a), str(b), n, lost(pd.date_range(a, b, freq="h"))] for a, b, n in spans(span.difference(times))]
    zero = times[empty & np.asarray((times >= grid[0] - pd.Timedelta(days=30)) & (times <= last))]
    if len(zero):                                                       # one probe in the middle: which labels an empty candle costs
        mid = grid[len(grid) // 2]
        off = grid[~usable(full, np.asarray(full == mid), grid)] - mid
    zeros = [[str(z), n] for z in zero if (n := len(grid.intersection(z + off)))]
    keep = usable(times, empty, grid)
    return {"labels": len(grid), "usable": int(keep.sum()), "coverage": float(keep.mean()), "missing_bars": holes, "zero_volume_bars": zeros}


# Timestamps and names of the columns that differ, never the values. In a rehearsal the content of reserved bars is not compared.
def differences(base: pd.DataFrame, fresh: pd.DataFrame, before: pd.Timestamp | None) -> dict:
    a, b = (x.drop_duplicates("open_time").assign(open_time=naive(x.drop_duplicates("open_time"))).set_index("open_time") for x in (base, fresh))
    both = a.index.intersection(b.index)
    both = both if before is None else both[both < before]
    cols = [c for c in a.columns if c in b.columns]
    d = a.loc[both, cols].ne(b.loc[both, cols])
    d = d[d.any(axis=1)]
    return {"base_ends": str(a.index.max()), "compared": len(both), "changed": [[str(t), [c for c in cols if r[c]]] for t, r in d.iterrows()],
            "only_in_base": [str(t) for t in a.index.difference(b.index)]}


def prepare(rehearsal: bool = False) -> dict:
    now = utcnow()
    if not rehearsal and not J.due(now):
        raise SystemExit(f"the reading opens {J.REALIZED_H} hours after {J.END}: only --rehearsal is possible today")
    J.assert_frozen()
    kind = "rehearsal" if rehearsal else "reading"
    old = len(folders(now, kind))
    home = J.HOME / (f"{kind}_{now:%Y%m%d}" + (f"_{old + 1}" if old else ""))
    home.mkdir(parents=True)                                            # an existing folder is an error, never overwritten
    base = J.read_candles(BASE)
    raw, funding = fetch(naive(base)[0], home)
    raw = raw[raw["open_time"] + HOUR <= now].sort_values("open_time").reset_index(drop=True)     # closed before the download began
    times = naive(raw)
    last = now.tz_localize(None).floor("h") - HOUR if rehearsal else LAST
    grid = pd.date_range(START, last - J.F3.H * HOUR, freq="h")
    diff, bad = differences(base, raw, START if rehearsal else None), []
    if times[-1] < last:
        bad.append(f"candles stop at {times[-1]}, the last label needs {last}")
    if times[0] > naive(base)[0]:
        bad.append(f"candles start at {times[0]}, the base at {naive(base)[0]}")
    near = times[(times >= START - J.WINDOW * HOUR) & (times <= last)]
    odd = near[(near != near.floor("h")) | near.duplicated()]
    if len(odd):                                                        # the judge would not notice them
        bad.append(f"bars off the hour or repeated: {[str(t) for t in odd[:5]]}")
    undef = [n for n, x in (("candles", raw), ("funding", funding)) if x.isna().any(axis=None) or np.isinf(x.select_dtypes("number").values).any()]
    if undef:                                                           # rolling moments can stay undefined for ever after one
        bad.append(f"undefined values in {' and '.join(undef)}")
    gone = [t for t in diff["only_in_base"] if near[0] <= pd.Timestamp(t) <= last] if len(near) else []
    if gone:
        bad.append(f"{len(gone)} bars of the sample are in the base and not in the source, first {gone[0]}")
    try:
        J.assert_funding(funding, J.START, last.floor("D") if rehearsal else J.END)
    except SystemExit as e:
        bad.append(str(e))
    d = defects(raw.drop_duplicates("open_time"), grid, last)
    if d["coverage"] < J.MIN_COVERAGE:
        bad.append(f"only {d['usable']} usable labels out of {d['labels']}")
    for x, name in ((raw, CANDLES), (funding, FUNDING)):
        x = x[x["open_time"] < START.tz_localize("UTC")] if rehearsal else x
        x.reset_index(drop=True).to_parquet(home / name, index=False)
    res = {"verdict": "NO-GO" if bad else "GO", "why": bad, "rehearsal": rehearsal, "date": f"{now:%Y%m%d}", "folder": home.as_posix(),
           "last_bar": str(times[-1]), "last_bar_needed": str(last), "bars": len(raw), "funding_rows": len(funding), **d, "against_base": diff,
           "files": {n: J.sha(home / n) for n in (CANDLES, FUNDING)}}
    (home / "prepare.json").write_text(json.dumps(res, indent=2), encoding="utf-8")   # last: without it the folder is not a GO
    return res


def saved(home: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    p = home / "prepare.json"
    m = json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}
    if m.get("verdict") != "GO" or m.get("rehearsal") is not False:
        raise SystemExit(f"{home} is not a GO: run prepare")
    if any(not (home / n).exists() or J.sha(home / n) != m["files"][n] for n in (CANDLES, FUNDING)):
        raise SystemExit(f"{home}: the files are not the ones prepare wrote")
    funding = pd.read_parquet(home / FUNDING)
    return J.read_candles(home / CANDLES), funding


def read() -> int:
    if J.report("read").exists():
        raise SystemExit(f"{J.report('read')} already exists: the sample has been read")
    now = utcnow()
    today = folders(now)
    if not today:
        raise SystemExit(f"no folder of today ({now:%Y%m%d} UTC): run prepare")
    raw, funding = saved(today[-1])
    given = []

    def from_disk():
        given.append(True)
        return raw.copy(), funding.copy()

    (today[-1] / "reading.json").write_text(json.dumps({"started": str(now)}), encoding="utf-8")
    old, argv = J.download, sys.argv
    J.download, sys.argv = from_disk, ["conf1_judge.py", "read"]
    try:
        rc = J.main()
    finally:
        J.download, sys.argv = old, argv
    if not given:
        raise SystemExit("the judge did not ask for the saved candles: its outcome is not on them")
    print("Now run `after`: until then no outcome above may be stated as confirmed.")
    return rc


def transforms(n: int) -> int:                                          # NULL3, STATUS.md
    return min(24, int(0.00773 * n))


def numbers(f: pd.DataFrame, a: str, b: str) -> dict:
    from quantsys.model.vol_metrics import cosine_test                  # noqa: PLC0415
    y, x, z = (f[k].values for k in ("y", a, b))
    gap = np.subtract(*(J.F3.qlike_series(np.exp(y), np.exp(v)) for v in (x, z)))
    r = J.F3.compare(y, x, z)
    return {"n": len(f), "ratio": r["ratio"], "p_rule": r["p_one_sided"], "p_50": J.p_calibrated(y, x, z),
            f"p_{transforms(len(f))}": cosine_test(gap, nu=transforms(len(f)))["p_one_sided"]}


# bad: per label, whether the HAR-C (wls) and the one bar older HAR-C inside the trees (lag) sit on their floor.
def final(f: pd.DataFrame, res: dict, bad: pd.DataFrame) -> dict:
    out, alive = {}, True
    for h, (a, b, top) in J.TESTS.items():
        holds = lambda v: v["ratio"] <= top and all(p <= J.ALPHA for k, p in v.items() if k.startswith("p_"))   # noqa: B023,E731
        hit = bad[[USES_HAR[k] for k in (a, b) if k in USES_HAR]].any(axis=1).values
        v = numbers(f, a, b)
        if abs(v["ratio"] - res[h]["ratio"]) > 1e-9:
            raise SystemExit(f"{h}: these forecasts do not give the ratio of the report")
        without = numbers(f[~hit], a, b) if hit.any() else None
        why = [s for s, no in ((f"judge: {res[h]['outcome']}", res[h]["outcome"] != "PASS"), ("an earlier hypothesis is not confirmed", not alive),
                               ("a calibrated p is above 0.05", not holds(v) and res[h]["outcome"] == "PASS"),
                               ("it depends on hours with HAR-C on its floor", without is not None and not holds(without))) if no]
        alive = not why
        out[h] = {"judge": res[h]["outcome"], "final": "CONFIRMED" if alive else "NOT CONFIRMED", "why": why, "pair": f"{a}/{b}", **v,
                  "floor_hours": int(hit.sum()), "without_floor_hours": without}
    assert all(v["judge"] == "PASS" for v in out.values() if v["final"] == "CONFIRMED"), "a PASS was created"
    return out


def after() -> dict:
    if not J.report("read").exists():
        raise SystemExit("nothing has been read yet")
    marks = sorted(J.HOME.glob("reading_*/reading.json"), key=lambda p: p.stat().st_mtime)
    if not marks:
        raise SystemExit("the reading was not made through this guard: its candles were not kept")
    home, L = marks[-1].parent, _load("wf22_floor")
    raw, f = saved(home)[0], pd.read_parquet(J.HOME / "forecasts.parquet")
    raw = raw[naive(raw) < END + J.F3.H * HOUR].reset_index(drop=True)  # the same cut as the judge
    har = J.F3.build_har_cj_frame(raw, J.F3.H, 24)
    hars, bad = {"wls": har, "lag": J.lagged(har)}, {}
    for k, x in hars.items():
        w = J.F3.refit_har(x, f.index)["wls"].loc[f.index]
        if k == "wls" and not (np.allclose(w, f["wls"], rtol=0, atol=1e-9) and np.allclose(x.loc[f.index, "y"], f["y"], rtol=0, atol=1e-9)):
            raise SystemExit(f"the forecasts were not made on the candles of {home}")
        bad[k] = L.on_floor(pd.DataFrame({"wls": w}), pd.DataFrame({"wls": L.W.P.har_floor(x, f.index)}))["wls"]
    bad = pd.DataFrame(bad)
    out = final(f, json.loads(J.report("read").read_text(encoding="utf-8")), bad)
    return {"folder": home.as_posix(), "floor_labels": {k: [str(t) for t in bad.index[bad[k]]] for k in bad}, **out}


def show(res: dict):                                                    # long lists stay in the file
    cut = lambda v: {k: cut(x) for k, x in v.items()} if isinstance(v, dict) else [*v[:20], f"... {len(v)} in all"] if isinstance(v, list) and len(v) > 20 else v  # noqa: E731
    print(json.dumps(cut(res), indent=1))


def main() -> int:
    for st in (sys.stdout, sys.stderr):
        st.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description="CONF1: guard around the single reading")
    sub = ap.add_subparsers(dest="stage", required=True)
    sub.add_parser("prepare").add_argument("--rehearsal", action="store_true")
    sub.add_parser("read").add_argument("--i-am-reading-once", action="store_true")
    sub.add_parser("after")
    a = ap.parse_args()
    if a.stage == "read":
        if not a.i_am_reading_once:
            raise SystemExit("the sample can be read once: add --i-am-reading-once")
        return read()
    if a.stage == "prepare":
        res = prepare(a.rehearsal)
        show(res)
        print(res["verdict"], *res["why"], sep="\n  ")
        return int(res["verdict"] != "GO")
    res = after()
    J.report("after").write_text(json.dumps(res, indent=2), encoding="utf-8")
    show(res)
    for h in J.TESTS:
        print(h, res[h]["final"], "; ".join(res[h]["why"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
