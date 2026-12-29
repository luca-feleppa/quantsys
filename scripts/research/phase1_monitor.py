# PHASE1 monitor: exports bars, phases, trades and daily returns of the DEVELOPMENT sample for a local page (no gate, no choice).
# Rules are those chosen on the first half of development, never the frozen ones: the second half is read, not fitted.
# Trades are recovered from the engine itself. With the bar as the "day" it returns the result of each bar, and a unit carry gives
# the size held; a position always goes through zero, so every non-zero block is one trade.
# Output: data/phase1/monitor (local only), format in CONTRACT.md. Gross = prices only, before fees, financing and funding.
import argparse
import base64
import json
import os
import re
import sys
import time
import warnings
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import phase1_intraday as I                                             # noqa: E402  (sets the thread limits before sklearn)
import phase1_engine as E                                               # noqa: E402
import phase1_judge as J                                                # noqa: E402
import phase1_lib as L                                                  # noqa: E402
import numba as nb                                                      # noqa: E402

DEV = "2023-01-01"
LIMIT = pd.Timestamp(DEV, tz="UTC")
DEST, PAGE, RESULTS = Path("data/phase1/monitor"), Path(__file__).with_suffix(".html"), Path("results/vols")
LABEL = {"crypto": "Cripto, orario", "equity": "Azioni e obbligazioni (ETF), orario", "commodity": "Materie prime (ETF), orario", "fx": "Valute, orario",
         "intraday_commodity": "Materie prime, 5 minuti", "intraday_index": "Indici, 5 minuti", "intraday_crypto": "Cripto, 5 minuti",
         "intraday_etf5": "ETF, 5 minuti", "intraday_forex": "Valute, 5 minuti"}
FAMILIES = [{"id": "trend", "label": "Trend senza fase", "twin": None, "phase": False},
            {"id": "trend_phase", "label": "Trend con la fase", "twin": "trend", "phase": True},
            {"id": "range", "label": "Range senza fase", "twin": None, "phase": False},
            {"id": "range_phase", "label": "Range con la fase", "twin": "range", "phase": True}]
FAM = [f["id"] for f in FAMILIES]
QUANT = ("33%", "50%", "67%")


def only_dev(ts) -> np.ndarray:
    """Epoch seconds; refuses anything from 2023 on."""
    ts = pd.DatetimeIndex(ts)
    ts = ts.tz_localize("UTC") if ts.tz is None else ts.tz_convert("UTC")
    if len(ts) and ts.max() >= LIMIT:
        raise ValueError(f"{ts.max()} is outside the development sample")
    return ts.tz_localize(None).values.astype("datetime64[s]").astype(np.int64)


def b64(x, kind) -> str:
    return base64.b64encode(np.ascontiguousarray(x, dtype=np.dtype(kind).newbyteorder("<")).tobytes()).decode("ascii")


def unb64(s, kind) -> np.ndarray:
    return np.frombuffer(base64.b64decode(s), np.dtype(kind).newbyteorder("<"))


def write(path: Path, text: str) -> None:
    tmp = path.with_name(path.name + ".tmp")
    tmp.write_text(text, encoding="utf-8", newline="\n")
    os.replace(tmp, path)


def trades(sig, gate, vol, ret, price_ret, ci, cf, cost, carry, target) -> tuple[list, np.ndarray, np.ndarray]:
    """One instrument. Per rule: decision bars [a, b] in which the position is held, side, size, net; then net and gross of every bar.
    Entry at the open of a+1, exit at the open of b+2."""
    n = len(ret)
    run = lambda fee, c: E.run(sig, gate, vol, ret, np.arange(n), np.array([0, n]), ci, cf, fee, c, target, n)[0]  # noqa: E731
    g = run(0., 0.)
    size, net, gross, out = g - run(0., 1.), run(cost, carry), np.zeros_like(g), []
    for r in range(len(ci)):
        on = np.r_[False, size[r] > 1e-9, False]
        a, b = np.flatnonzero(on[1:-1] & ~on[:-2]), np.flatnonzero(on[1:-1] & ~on[2:])
        s = np.add.reduceat(np.r_[g[r] * ret, 0.], np.c_[a, b + 1].ravel())[::2] if len(a) else np.zeros(0)
        side = np.where(s != 0, np.sign(s), np.sign(ci[r, 3] * sig[ci[r, 0], a]))  # no price moved: the signal at entry says it
        total = np.r_[0., np.cumsum(net[r])]
        held = np.zeros(n)
        for x, y, z in zip(a, b, side * size[r, a]):
            held[x:y + 1] = z
        gross[r] = held * price_ret
        out.append({"a": a, "b": b, "side": side, "size": size[r, a], "net": total[b + 2] - total[a]})  # b+1 pays the exit
    return out, net, gross


def describe(c, f, kind, gated) -> str:
    """One rule in words. The hourly 'pos' measures are doubled by the engine, and so is their threshold."""
    s, _, q, mode, hold, leave = (int(x) for x in c)
    intra = kind.startswith("intraday_")
    t = f"{'segue' if mode > 0 else 'contro'} |{(I if intra else J).SIG[s]}| > {f[0]:.3g}, esce sotto {f[1]:.3g}, tenuta {hold} barre, "
    t += "senza stop" if f[2] > 50 else f"stop {f[2]:.0f}"
    if gated:
        t += f", fase {'trend' if mode > 0 else 'range'} nel {f'{100 * I.SHARES[q]:.0f}%' if intra else QUANT[2 - q]} più netto"
        t += ", esce a fase finita" if leave else ""
    return t


def hourly(kind: str, _cache) -> dict:
    """Same sequence as phase1_judge.dev up to the check that chooses on one half and reads on the other."""
    D, F = J.panel(kind, DEV)
    score = J.phase(D, F, kind, DEV)
    seen, a, z = np.isfinite(score), pd.Timestamp(J.FIRST[kind], tz="UTC"), LIMIT
    mid = a + (z - a) / 2
    half = seen & np.asarray(D.index < mid)
    cuts = {"high": [float(np.nanquantile(score[half], p)) for p in J.Q], "low": [float(np.nanquantile(score[half], 1 - p)) for p in J.Q]}
    signals = lambda x: np.stack([x[s].values.astype(float) * (2 if s.startswith("pos") else 1) for s in J.SIG])  # noqa: E731
    ci, cf = J.configs(signals(D), half)
    D, score = D.loc[seen, list(dict.fromkeys(J.SIG + ["ret", "vol", "i", "sym"]))], score[seen]
    open_, up, pick, ref = I.ungated(ci), ci[:, 3] > 0, {}, {}
    for gated, c in ((False, open_), (True, ci)):
        R = J.rules(D, score, cuts, c, cf, kind)
        s = E.sharpe(R.values[R.index < mid].T, J.YEAR[kind])
        for f, k in (("trend", up), ("range", ~up)):
            f += "_phase" * gated
            j = I.distinct(s, k)
            pick[f], ref[f] = (c[j], cf[j]), R.values[:, j].mean(1)
    days = pd.DatetimeIndex(R.index)

    def one(n):
        k = D["sym"].values == n
        x, s = D[k], score[k]
        M = np.ones((3, 3, len(x)), np.bool_)
        for q in range(3):
            M[1, q], M[2, q] = s >= cuts["high"][q], s <= cuts["low"][q]
        d = L.load(kind, n, DEV)
        return x, signals(x), M, np.where(s >= cuts["high"][2], 3, np.where(s <= cuts["low"][2], 1, 2)), d[d["volume"] > 0], days.get_indexer(x.index.floor("D"))
    return {"id": kind, "bar": 60, "year": J.YEAR[kind], "mid": mid, "names": J.names(kind), "days": days, "pick": pick, "ref": ref, "one": one,
            "cost": lambda n: J.COST[kind], "carry": J.CARRY[kind] / J.BARS[kind], "target": .10 / np.sqrt(J.BARS[kind])}


def intraday(kind: str, cache) -> dict:
    """Same sequence as the by_net branch of phase1_intraday.search."""
    D, scores = I.cached(kind, DEV, cache)
    k = np.asarray(D.index >= D.index[np.isfinite(next(iter(scores.values())))].min())
    D, scores = D.loc[k, list(dict.fromkeys(I.SIG + ["ret", "vol", "flat", "day", "i", "sym"]))], {p: s[k] for p, s in scores.items()}
    days = np.unique(D["day"].values)
    mid, y = days[len(days) // 2], I.YEAR[kind]
    ci, cf = I.configs(D, D["day"].values < mid)
    A, pick, ref = days < mid, {}, {}
    for gated, c in ((False, I.ungated(ci)), (True, ci)):
        _, g, paid, t, _ = I.rules(D, scores, c, cf, kind)
        for f, u in I.families(ci).items():
            busy = u & (t[:, A].mean(1) > .02) & ((t[:, A] > 0).sum(1) > 40)
            j = I.distinct(E.sharpe((g - paid)[:, A], y), busy)
            pick[f + "_phase" * gated], ref[f + "_phase" * gated] = (c[j], cf[j]), (g - paid)[j].mean(0)
        del g, paid, t

    def one(n):
        k = D["sym"].values == n
        x = D[k]
        S = x[I.SIG].values.T.astype(float)
        S[:, x["flat"].values] = np.nan
        M = np.ones((1 + 2 * len(I.PAIRS), len(I.SHARES), len(x)), np.bool_)
        for j, p in enumerate(I.PAIRS):
            for q, a in enumerate(I.SHARES):
                s = scores[p][k]
                M[1 + 2 * j, q], M[2 + 2 * j, q] = s >= 1 - a, s <= a
        s = scores[I.PRIMARY][k]
        ph = np.where(np.isfinite(s), np.where(s >= 2 / 3, 3, np.where(s <= 1 / 3, 1, 2)), 0)
        return x, S, M, ph, I.load(kind, n, DEV), np.searchsorted(days, x["day"].values)
    return {"id": f"intraday_{kind}", "bar": 5, "year": y, "mid": pd.Timestamp(mid, tz="UTC"), "names": I.names(kind), "days": pd.DatetimeIndex(days),
            "pick": pick, "ref": ref, "one": one, "cost": lambda n: I.cost(kind, n), "carry": 0., "target": .10 / np.sqrt(y * I.SLOTS[kind])}


def export(gid: str, cache) -> dict:
    G = intraday(gid[len("intraday_"):], cache) if gid.startswith("intraday_") else hourly(gid, cache)
    days, nd = only_dev(G["days"]), len(G["days"])
    P = {f: {"net": np.zeros(nd), "gross": np.zeros(nd)} for f in FAM} | {"long": {"gross": np.zeros(nd)}}
    live, sizes = np.zeros(nd), {}
    for n in G["names"]:
        x, S, M, ph, d, di = G["one"](n)
        i0 = int(x["i"].iloc[0])
        d = d.iloc[i0:]
        if len(d) != len(x) or not (d.index == x.index).all():
            raise ValueError(f"{gid}/{n}: bars and signals are not the same rows")
        o, ret, vol = d["open"].values, x["ret"].values.astype(float), x["vol"].values.astype(float)
        pr = np.zeros(len(o))
        pr[:-2] = np.where(ret[:-2] == 0, 0., o[2:] / o[1:-1] - 1) if G["bar"] == 5 else o[2:] / o[1:-1] - 1
        t, u = only_dev(d.index), np.unique(di)
        daily = lambda v: np.bincount(di, v, nd)                        # noqa: E731
        live[u] += 1
        out = {"n": len(d), "t": b64(t, "i4"), **{c[0]: b64(d[c].values, "f4") for c in ("open", "high", "low", "close")}, "phase": b64(ph, "u1"),
               "trades": {}, "days": b64(days[u], "i4"), "ret": {}, "ret_rule": {}}
        for f in FAM:
            ci, cf = G["pick"][f]
            T, net, gross = trades(S, M, vol, ret, pr, ci, cf, G["cost"](n), G["carry"], G["target"])
            gap = max((abs(z["net"].sum() - net[r].sum()) for r, z in enumerate(T)), default=0.)
            if gap > 1e-9:
                raise ValueError(f"{gid}/{n}/{f}: trades and engine differ by {gap}")
            rule = np.repeat(np.arange(len(T)), [len(z["a"]) for z in T])
            a, b, side, size, one = (np.concatenate([z[c] for z in T]) if T else np.zeros(0) for c in ("a", "b", "side", "size", "net"))
            q = np.lexsort((rule, a))                                   # by time of entry
            a, b = a[q].astype(int) + 1, b[q].astype(int) + 2
            out["trades"][f] = {"k": len(q), "a": b64(a, "i4"), "b": b64(b, "i4"), "side": b64(side[q], "i1"), "rule": b64(rule[q], "u1"),
                                "size": b64(size[q], "f4"), "px": b64(o[a], "f4"), "qx": b64(o[b], "f4"), "net": b64(one[q], "f4")}
            per = np.stack([daily(v) for v in net])
            P[f]["net"] += per.mean(0)
            P[f]["gross"] += daily(gross.mean(0))
            out["ret"][f] = b64(per.mean(0)[u], "f4")
            out["ret_rule"][f] = [b64(v[u], "f4") for v in per]
        long = daily(np.minimum(E.CAP, G["target"] / np.where(vol > 0, vol, np.inf)) * pr)
        P["long"]["gross"] += long
        out["ret"]["long"] = b64(long[u], "f4")
        path = DEST / f"d_{gid}_{n}.js"
        write(path, f'(window.MON_DATA = window.MON_DATA || {{}})["{gid}/{n}"] = {json.dumps(out)};\n')
        sizes[n] = round(path.stat().st_size / 1e6, 1)
        print(gid, n, sizes[n], "MB", {f: out["trades"][f]["k"] for f in FAM}, flush=True)
    for f in FAM:                                                       # the portfolio rebuilt here is the one of the gate's own code
        gap = np.abs(P[f]["net"] / live - G["ref"][f]).max()
        if gap > 1e-9:
            raise ValueError(f"{gid}/{f}: portfolio and gate code differ by {gap}")
    g = {"id": gid, "label": LABEL[gid], "bar": G["bar"], "year": G["year"], "mid": int(only_dev([G["mid"]])[0]),
         "cost_bp": round(1e4 * float(np.mean([G["cost"](n) for n in G["names"]])), 2), "instruments": list(G["names"]), "families": FAMILIES,
         "rules": {f: [describe(c, v, gid, f.endswith("_phase")) for c, v in zip(*G["pick"][f])] for f in FAM}, "days": days.tolist(),
         "ret": {f: {w: [float(f"{x:.8g}") for x in v / live] for w, v in r.items()} for f, r in P.items()}}
    write(DEST / f"g_{gid}.json", json.dumps(g))
    return g


def index() -> None:
    """index.js from the groups exported so far; the page is copied next to it."""
    G = [json.loads(p.read_text(encoding="utf-8")) for k in LABEL if (p := DEST / f"g_{k}.json").exists()]
    write(DEST / "index.js", "window.MON = " + json.dumps({"generated": pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%dT%H:%MZ"), "capital": 10000,
                                                           "groups": G}, ensure_ascii=False) + ";\n")
    if PAGE.exists():
        write(DEST / "index.html", PAGE.read_text(encoding="utf-8"))


def raw_opens(gid: str, name: str) -> tuple[np.ndarray, np.ndarray]:
    """Opens straight from the source file, without the loaders."""
    kind = gid.removeprefix("intraday_")
    if gid.startswith("intraday_"):
        path = I.ROOT[kind] / f"{name}.parquet"
    else:
        path = L.CRYPTO / f"{name}_candles.parquet" if kind == "crypto" else (L.M5 if kind in L.ROUND else L.ETF) / f"{name}.parquet"
    d = pd.read_parquet(path).reset_index()
    ts = pd.DatetimeIndex(pd.to_datetime(d["open_time" if kind == "crypto" else "ts"], utc=True))
    k = np.asarray(ts < LIMIT)
    s = pd.Series(d["open"].values[k].astype(float), index=ts[k].tz_localize(None).values.astype("datetime64[s]").astype(np.int64)).sort_index()
    return s.index.values, s.values


def verify(gid: str, draws=10, seed=0) -> dict:
    """From the written files only: published Sharpe of the second half, last date, random trades against the raw prices."""
    g = next(x for x in json.loads((DEST / "index.js").read_text(encoding="utf-8")[len("window.MON = "):].rstrip(";\n"))["groups"] if x["id"] == gid)
    intra, days = gid.startswith("intraday_"), np.array(g["days"])
    tot, live, last, pool, data = {f: np.zeros(len(days)) for f in FAM}, np.zeros(len(days)), days[-1], [], {}
    for n in g["instruments"]:
        x = json.loads(re.sub(r"^.*?\] = ", "", (DEST / f"d_{gid}_{n}.js").read_text(encoding="utf-8"), count=1).rstrip(";\n"))
        at, t = np.searchsorted(days, unb64(x["days"], "i4")), unb64(x["t"], "i4")
        live[at] += 1
        last = max(last, t[-1])
        for f in FAM:
            tot[f][at] += unb64(x["ret"][f], "f4")
            pool.append((n, f, x["trades"][f]["k"]))
        data[n] = {"t": t, **{f: {c: unb64(x["trades"][f][c], k) for c, k in zip(("a", "b", "side", "rule", "size", "px", "qx", "net"), ("i4", "i4", "i1", "u1", "f4", "f4", "f4", "f4"))} for f in FAM}}
    if intra:
        res = json.loads((RESULTS / f"phase1_intraday_dev_{gid[9:]}.json").read_text(encoding="utf-8"))
        want = {f: res["families"][f if f.endswith("_phase") else f + "_open"]["by_net"]["read"]["net_sharpe"] for f in FAM}
    else:
        want = {f: v[1] for f, v in json.loads((RESULTS / f"phase1_dev_{gid}.json").read_text(encoding="utf-8"))["chosen_on_half_1_read_on_1_and_2"].items()}
    late = days >= g["mid"]
    sr = {f: (round(float(E.sharpe((tot[f] / live)[late], g["year"])), 4), round(float(E.sharpe(np.array(g["ret"][f]["net"])[late], g["year"])), 4), round(want[f], 4)) for f in FAM}
    rng, w, worst, seen = np.random.default_rng(seed), np.array([p[2] for p in pool], float), [0., 0.], 0
    for j in rng.choice(len(pool), 20 * draws, p=w / w.sum()):
        if seen == draws:
            break
        n, f, k = pool[j]
        i, T, t = rng.integers(k), data[n][f], data[n]["t"]
        ts, op = raw_opens(gid, n)
        a, b, side, size = int(T["a"][i]), int(T["b"][i]), int(T["side"][i]), float(T["size"][i])
        at = np.searchsorted(ts, t[a:b + 1])
        if at[-1] == len(ts) or (ts[at] >= t[a:b + 1] + g["bar"] * 60).any():
            continue                                                    # a bar without quotes repeats the last price: another draw
        seen += 1
        o = op[at]
        net = side * size * (o[1:] / o[:-1] - 1).sum()
        fee = I.cost(gid[9:], n) if intra else J.COST[gid]
        net -= fee * size * (1 + (b < len(t) - 1)) + (0. if intra else J.CARRY[gid] / J.BARS[gid] * size * (b - a))
        if gid.endswith("crypto"):
            net -= side * size * L.funding(n, pd.DatetimeIndex(pd.to_datetime(t[a:b + 1], unit="s", utc=True)))[1:].sum()
        gap = max(abs(o[0] / T["px"][i] - 1), abs(o[-1] / T["qx"][i] - 1)), abs(net - T["net"][i])
        worst = [max(p, q) for p, q in zip(worst, gap)]
        print(f"  {n:8} {f:12} rule {T['rule'][i]:2} {pd.Timestamp(int(t[a]), unit='s')} -> {pd.Timestamp(int(t[b]), unit='s')} side {side:+d} size {size:.3f} "
              f"{T['px'][i]:.6g} -> {T['qx'][i]:.6g} raw {o[0]:.6g} -> {o[-1]:.6g} net {T['net'][i]:+.6f} raw {net:+.6f}")
    ok = all(abs(v - z) < .01 and abs(u - z) < .01 for v, u, z in sr.values()) and last < LIMIT.timestamp() and max(worst) < 2e-6 and seen == draws
    return {"group": gid, "ok": bool(ok), "sharpe_second_half (instrument files, index, published)": sr, "last": str(pd.Timestamp(int(last), unit="s")),
            "trades_checked": seen, "worst_price_gap": float(worst[0]), "worst_net_gap": float(worst[1])}


def main() -> int:
    ap = argparse.ArgumentParser(description="PHASE1 monitor: exports the development sample (before 2023) for the local page")
    ap.add_argument("groups", nargs="*", metavar="group", help=f"among {', '.join(LABEL)}; default: hourly ones and the intraday ones already developed")
    ap.add_argument("--end", default=DEV, help="only 2023-01-01 is accepted: nothing later is ever exported")
    ap.add_argument("--cache", default="", help="folder with the intraday phase scores of the development sample")
    ap.add_argument("--verify", action="store_true", help="only check the files already written")
    a = ap.parse_args()
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    if a.end != DEV or J.DEV != DEV or I.DEV != DEV:
        ap.error("the monitor exports the development sample only, up to 2023-01-01")
    if bad := set(a.groups) - set(LABEL):
        ap.error(f"unknown group: {', '.join(sorted(bad))}")
    warnings.filterwarnings("ignore", "Mean of empty slice|divide by zero|invalid value")
    nb.set_num_threads(min(4, nb.get_num_threads()))
    done = lambda k: not k.startswith("intraday_") or (RESULTS / f"phase1_intraday_dev_{k[9:]}.json").exists()  # noqa: E731
    DEST.mkdir(parents=True, exist_ok=True)
    bad = 0
    for k in a.groups or [k for k in LABEL if done(k)]:
        t0 = time.time()
        if not a.verify:
            export(k, a.cache)
            index()
        r = verify(k)
        bad += not r["ok"]
        print(json.dumps(r, indent=1), "seconds", round(time.time() - t0, 1), flush=True)
    return int(bad > 0)


if __name__ == "__main__":
    sys.exit(main())
