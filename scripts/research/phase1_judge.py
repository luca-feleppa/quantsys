# PHASE1 gate. Is a phase (range or trend) recognisable in real time, and does it pay net of costs?
#   dev    everything up to 2022: chooses thresholds and rules, writes them to data/phase1/frozen_<class>.json
#   val    2023, only filters: a strategy that does not earn, or does not beat its version without phase, stops here
#   test   2024-01-01 to 2026-10-21, one reading, nothing is chosen
import argparse
import hashlib
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))
import phase1_engine as E                                               # noqa: E402
import phase1_lib as L                                                  # noqa: E402
import phase1_verdict as V                                              # noqa: E402

DEV, VAL, TEST = "2023-01-01", "2024-01-01", "2026-10-22"
KINDS = ("crypto", *L.GROUPS)
by = lambda crypto, rest: {k: crypto if k == "crypto" else rest for k in KINDS}  # noqa: E731
FIRST = by("2020-07-01", "2018-07-01")
COST = by(7e-4, 3e-4) | {"fx": 1.5e-4}                             # per side: fee, half spread, slippage
CARRY = by(0., .01)                                                     # yearly charge on the open position; crypto pays funding
BARS = by(24 * 365, 7 * 252) | {"fx": 24 * 252}
YEAR = by(365, 252) | {"fx": 312}                                       # days with a quote: currencies open on Sunday evening
ENTRY, CELL = 1.645, 200                                                # t that lets a measure in; fewest bars in a cell of D
MOVE, AHEAD, WARM, EMBARGO = 24, 24, 1600, pd.Timedelta(days=30)
CONFIGS, KEEP, Q = 3000, 30, (1 / 3, 1 / 2, 2 / 3)
SIG = [f"{a}_{w}" for a in ("z", "pos", "ser", "slope_t") for w in L.WINDOWS]
NET_SIG = ("slope_t_72", "slope_t_168", "slope_t_504", "z_72", "z_168", "ser_168", "ser_504")
OUT = Path("results/vols")


def names(kind):
    if kind != "crypto":
        return sorted(L.GROUPS[kind])                                   # a missing file is an error, not a smaller group
    return sorted(p.name[:-len("_candles.parquet")] for p in L.CRYPTO.glob("*_candles.parquet"))


def panel(kind: str, end: str) -> tuple[pd.DataFrame, list]:
    out = []
    for n in names(kind):
        d = L.load(kind, n, end)
        d = d[d["volume"] > 0]
        X, Y = L.features(d), L.targets(d, (AHEAD,))
        o, r = d["open"].values, np.zeros(len(d))
        r[:-2] = o[2:] / o[1:-1] - 1
        r[:-2] -= L.funding(n, d.index)[2:] if kind == "crypto" else 0.
        v = np.log(d["close"]).diff().pow(2).rolling(168).mean().pow(.5)
        out.append(pd.concat([X, Y], axis=1).assign(sym=n, ret=r, vol=v, i=np.arange(len(d))))
    D = pd.concat(out)
    return D[D["i"] >= WARM], [c for c in X if kind == "crypto" or not c.startswith("imb")]


def phase(D: pd.DataFrame, F: list, kind: str, end: str) -> np.ndarray:
    """Predicted continuation of the last day's move: trees and ridge, average rank, refitted every half year on the past."""
    from sklearn.ensemble import HistGradientBoostingRegressor          # noqa: PLC0415
    from sklearn.linear_model import Ridge                              # noqa: PLC0415
    y = np.clip(np.sign(D[f"ser_{MOVE}"].values) * D[f"fwd_ret_{AHEAD}"].values, -4, 4)
    A, idx, ok = D[F].values, D.index, np.isfinite(y)
    thin, out = D["i"].values % 4 == 3, np.full(len(D), np.nan)
    cuts = pd.date_range(FIRST[kind], end, freq="6MS").union([pd.Timestamp(end)]).tz_localize("UTC")
    for a, b in zip(cuts[:-1], cuts[1:]):
        tr, te = np.asarray(idx < a - EMBARGO) & ok & thin, np.asarray((idx >= a) & (idx < b))
        if not te.any():
            continue
        m, s = np.nanmedian(A[tr], 0), np.nanstd(A[tr], 0) + 1e-9
        Z = lambda k: np.nan_to_num(np.clip((A[k] - m) / s, -4, 4))     # noqa: E731
        Ztr, Zte = Z(tr), Z(te)
        for f in (HistGradientBoostingRegressor(max_iter=100, learning_rate=.04, max_leaf_nodes=15, min_samples_leaf=600,
                                                l2_regularization=10, random_state=0), Ridge(alpha=3e4)):
            f.fit(Ztr, y[tr])
            ref = np.sort(f.predict(Ztr[::5]))                          # rank against the training forecasts, not against the future
            out[te] = np.nan_to_num(out[te]) + np.searchsorted(ref, f.predict(Zte)) / len(ref) / 2
    return out


def compression(D) -> np.ndarray:
    """The measure without a model: how narrow the last 168 bars are against what their volatility would draw."""
    return -D["width_168"].values.astype(float)


def separation(D, score, lo, hi, start, end, draws=4000) -> dict:
    """Mean continuation after 'trend' minus after 'range', in standard deviations; months are resampled whole.
    Rises and falls are averaged apart and weigh the same: a drift alone cannot look like a phase."""
    move = np.sign(D[f"ser_{MOVE}"].values)
    y = np.clip(move * D[f"fwd_ret_{AHEAD}"].values, -4, 4)
    k = np.asarray((D.index >= pd.Timestamp(start, tz="UTC")) & (D.index < pd.Timestamp(end, tz="UTC"))) & np.isfinite(y) & np.isfinite(score)
    t, r = score[k] >= hi, score[k] <= lo
    u, y = move[k] > 0, y[k]
    cells = [w & s for w in (t, r) for s in (u, ~u)]
    g = pd.DataFrame({f"{i}{x}": (y * c if x == "s" else c) for i, c in enumerate(cells) for x in "sn"})
    g = g.groupby(np.asarray(D.index[k].strftime("%Y-%m"))).sum().values.astype(float)
    S = g[np.random.default_rng(0).integers(0, len(g), (draws, len(g)))].sum(1)
    q = lambda x, i: x[..., 2 * i] / np.where(x[..., 2 * i + 1] > 0, x[..., 2 * i + 1], np.nan)  # noqa: E731
    m = lambda x: ((q(x, 0) + q(x, 1)) / 2, (q(x, 2) + q(x, 3)) / 2)    # noqa: E731
    (a, b), (A, B) = m(g.sum(0)), m(S)
    if min(c.sum() for c in cells) < CELL:
        a = b = np.nan                                                  # an empty cell is not a zero: no measure, nothing passes
    se = float(np.nanstd(A - B))
    by_year = {}
    for z in sorted(set(D.index[k].year)):
        j = np.asarray(D.index[k].year == z)
        v = [y[c & j].mean() if (c & j).any() else 0. for c in cells]
        by_year[str(z)] = float((v[0] + v[1] - v[2] - v[3]) / 2)
    return {"by_year": by_year, "after_trend": float(a), "after_range": float(b), "D": float(a - b), "se": se, "t": float((a - b) / se),
            "t_range_reverts": float(-b / np.nanstd(B)), "share_trend": float(t.mean()), "share_range": float(r.mean()), "months": len(g)}


def shapes(D, kind):
    sym, days = D["sym"].values, D.index.floor("D")
    start = np.r_[0, np.flatnonzero(sym[1:] != sym[:-1]) + 1, len(D)].astype(np.int64)
    u = np.unique(days)
    day = np.searchsorted(u, days).astype(np.int64)
    return start, u, day, pd.Series(sym).groupby(day).nunique().values


def configs(S, half, seed=1):
    g = np.random.default_rng(seed)
    qs = np.array([np.nanquantile(np.abs(s[half]), (.5, .7, .8, .9, .95)) for s in S])
    ci, cf = np.zeros((CONFIGS, 6), np.int64), np.zeros((CONFIGS, 3))
    for c in range(CONFIGS):
        s, mode = g.integers(len(S)), 1 if c % 2 else -1
        k = qs[s, g.integers(5)]
        ci[c] = s, 1 if mode > 0 else 2, g.integers(3), mode, g.choice((12, 24, 72, 168)), g.integers(2)
        cf[c] = k, k * g.choice((0, .3, .6)) if mode > 0 else 0., g.choice((1., 2., 99.))
    return ci, cf


def rules(D, score, cuts, ci, cf, kind, cost=None):
    """Daily net return of each configuration, averaged over the instruments quoted that day."""
    start, u, day, live = shapes(D, kind)
    S = np.stack([D[s].values.astype(float) * (2 if s.startswith("pos") else 1) for s in SIG])
    M = np.ones((3, 3, len(D)), np.bool_)
    s = np.where(np.isfinite(score), score, np.nan)
    for q in range(3):
        M[1, q], M[2, q] = s >= cuts["high"][q], s <= cuts["low"][q]
    cost = COST[kind] if cost is None else cost
    R, _ = E.run(S, M, D["vol"].values, D["ret"].values, day, start, ci, cf, cost, CARRY[kind] / BARS[kind],
                    .10 / np.sqrt(BARS[kind]), len(u))
    return pd.DataFrame((R / live).T, index=u)


def nets(D, F, kind, end):
    """One decision a day (three on crypto); refitted every half year on the past."""
    import torch                                                        # noqa: PLC0415
    import phase1_nets as N                                             # noqa: PLC0415
    dev, X, rt, vo, cr = torch.device("cuda" if torch.cuda.is_available() else "cpu"), [], [], [], kind == "crypto"
    for n, g in D.groupby("sym", sort=True):
        if cr:
            k, ix = g.index.hour % 8 == 7, g.index
        else:
            dd = pd.Series(g.index.floor("D"))
            k, ix = (dd != dd.shift(-1)).values, g.index.floor("D")
        c = np.r_[0, np.cumsum(np.log1p(g["ret"].values))]              # sum of the fills between two decisions
        at = np.flatnonzero(k)
        rt.append(pd.Series(np.expm1(c[np.r_[at[1:], len(g)]] - c[at]), index=ix[k], name=n))
        X.append(g[F][k].set_axis(ix[k]))
        vo.append(pd.Series(g["vol"].values[k], index=ix[k], name=n))
    R, V = pd.concat(rt, axis=1).sort_index(), pd.concat(vo, axis=1).sort_index()
    X = np.stack([x.reindex(R.index).values for x in X], 1)
    live = np.isfinite(R.values) & np.isfinite(V.values)
    size = np.nan_to_num(np.minimum(E.CAP, .10 / np.sqrt(BARS[kind]) / V.values) * live)
    T, sig = R.index, [F.index(c) for c in NET_SIG]
    ten = lambda a: torch.from_numpy(np.asarray(a, np.float32)).to(dev)  # noqa: E731
    r_, l_, s_ = ten(np.nan_to_num(R.values)), ten(live), ten(size)
    per = 3 * 365 // 2 if cr else 126
    cuts = pd.date_range(FIRST[kind], end, freq="6MS").union([pd.Timestamp(end)]).tz_localize("UTC")
    out, free = {}, {}

    def book(k, W):
        c = CARRY[kind] / YEAR[kind] * (np.abs(W * size) * live).sum(1) / np.maximum(live.sum(1), 1)
        for o, fee in ((out, COST[kind]), (free, 0.)):
            o[k] = pd.Series(N.net_returns(ten(W) * s_, r_, l_, fee).cpu().numpy() - c, index=T).groupby(T.floor("D")).sum()
    for shape in ("mlp", "mix", "flat"):
        W = np.zeros(R.shape)
        for a, b in zip(cuts[:-1], cuts[1:]):
            i, j = np.searchsorted(T, a), np.searchsorted(T, b)
            if j <= i:
                continue
            n = i - 3
            Z = ten(N.scale(X[:j], n))
            m = N.fit(shape, Z[:n], s_[:n], r_[:n], l_[:n], sig, COST[kind], valid=min(per, n // 4))
            W[i:j] = N.predict(m, Z[i:j]).cpu().numpy()
        book(shape, W)
    f = pd.DataFrame(X[..., [F.index(f"ser_{w}") for w in (72, 168, 504)]].transpose(2, 0, 1).reshape(3, -1)).apply(np.sign).mean().values.reshape(R.shape)
    for k, W in (("long", np.ones(R.shape)), ("tsmom", np.nan_to_num(f))):
        book(k, W)
    return pd.DataFrame(out), pd.DataFrame(free)


def strategies(D, F, score, fr, kind, end):
    """Daily returns net of costs, and the same positions with free trading."""
    ci, cf = np.array(fr["ci"], np.int64), np.array(fr["cf"])
    fam, both = np.array(fr["family"]), []
    for fee, n in zip((None, 0.), nets(D, F, kind, end)):
        R = rules(D, score, fr["cuts"], ci, cf, kind, fee)
        out = pd.DataFrame({f: R.loc[:, fam == f].mean(axis=1) for f in FAMILIES})
        out["switch"] = (out["trend_phase"] + out["range_phase"]) / 2
        both.append(out.join(n, how="left").loc[pd.Timestamp(FIRST[kind], tz="UTC"):])
    return both


# Strategy -> what it must add to, besides being always long: its version without phase. The free network does not receive
# the phase: it is set against plain momentum and never proves anything about phases.
FAMILIES = ("trend", "range", "trend_phase", "range_phase")
PAIRS = {"trend_phase": ["trend"], "range_phase": ["range"], "switch": ["trend", "range"], "mix": ["flat"], "mlp": ["tsmom"]}


def score_card(R, G, start, end, year, fee) -> dict:
    x, g = (z.loc[pd.Timestamp(start, tz="UTC"):pd.Timestamp(end, tz="UTC") - pd.Timedelta(days=1)].fillna(0.) for z in (R, G))
    out = {"days": len(x), "months": int(x.index.strftime("%Y-%m").nunique())}
    for c in x:
        v, paid = x[c].values, float((g[c] - x[c]).mean())
        out[c] = {"sharpe": float(E.sharpe(v, year)), "sharpe_gross": float(E.sharpe(g[c].values, year)), "yearly": float(v.mean() * year), "t": float(t_hac(v)),
                  "break_even_bp": 1e4 * fee * float(g[c].mean()) / paid if paid > 0 else None}
        if c in PAIRS:
            a, t = alpha(v, g[[*PAIRS[c], "long"]].values)              # against free trading: selling a twin that loses only its fees is not skill
            out[c] |= {"against": [*PAIRS[c], "long"], "alpha_yearly": a * year, "t_alpha": t}
    return out


def alpha(v, Z, lag=10):
    """What v earns beyond any fixed mix of the columns of Z; Newey-West error."""
    X = np.c_[np.ones(len(v)), Z]
    P = np.linalg.pinv(X.T @ X)
    b = P @ X.T @ v
    e = (X @ P)[:, 0] * (v - X @ b)
    s = e @ e + 2 * sum((1 - k / (lag + 1)) * (e[k:] @ e[:-k]) for k in range(1, lag + 1))
    return float(b[0]), float(b[0] / np.sqrt(s)) if s > 0 else 0.


def t_hac(v, lag=10):
    u, n = v - v.mean(), len(v)
    s = u @ u / n + 2 * sum((1 - k / (lag + 1)) * (u[k:] @ u[:-k]) / n for k in range(1, lag + 1))
    return v.mean() / np.sqrt(s / n) if s > 0 else 0.


def dev(kind):
    D, F = panel(kind, DEV)
    score = phase(D, F, kind, DEV)
    seen = np.isfinite(score)
    mid = pd.Timestamp(FIRST[kind], tz="UTC") + (pd.Timestamp(DEV, tz="UTC") - pd.Timestamp(FIRST[kind], tz="UTC")) / 2
    half = seen & np.asarray(D.index < mid)
    cuts = {"high": [float(np.nanquantile(score[half], p)) for p in Q], "low": [float(np.nanquantile(score[half], 1 - p)) for p in Q]}
    S = [D[s].values.astype(float) * (2 if s.startswith("pos") else 1) for s in SIG]
    ci, cf = configs(S, half)
    P, X = D[seen], score[seen]
    R = rules(P, X, cuts, ci, cf, kind)
    open_ = np.where(np.arange(6) == 1, 0, ci)
    R0 = rules(P, X, cuts, open_, cf, kind)
    sr, sr0, up = E.sharpe(R.values.T, YEAR[kind]), E.sharpe(R0.values.T, YEAR[kind]), ci[:, 3] > 0

    def pick(s, k):                                                     # without the gate some drawings coincide: each counts once
        j = np.flatnonzero(k)[np.argsort(-s[k], kind="stable")]
        return j[np.sort(np.unique(np.round(s[j], 9), return_index=True)[1])[:KEEP]]
    sets = {"trend": (pick(sr0, up), open_), "range": (pick(sr0, ~up), open_), "trend_phase": (pick(sr, up), ci), "range_phase": (pick(sr, ~up), ci)}
    A = R.index < mid                                                   # honesty check: chosen on one half, read on the other
    e1 = {n: (E.sharpe((R if "phase" in n else R0).values[A].T, YEAR[kind]), up if "trend" in n else ~up, R if "phase" in n else R0) for n in sets}
    half_check = {n: [float(E.sharpe(r.values[z][:, pick(s, k)].mean(1), YEAR[kind])) for z in (A, ~A)] for n, (s, k, r) in e1.items()}
    return {"cuts": cuts, "ci": np.concatenate([c[i] for i, c in sets.values()]).tolist(), "cf": np.concatenate([cf[i] for i, _ in sets.values()]).tolist(),
            "family": [n for n in sets for _ in range(KEEP)], "names": names(kind), "chosen_on_half_1_read_on_1_and_2": half_check,
            "median_sharpe": {"trend": float(np.median(sr0[up])), "trend_phase": float(np.median(sr[up])), "range": float(np.median(sr0[~up])), "range_phase": float(np.median(sr[~up]))},
            "narrow": (z := [float(np.nanquantile(compression(P)[half[seen]], p)) for p in (1 / 3, 2 / 3)]),
            "compression": separation(P, compression(P), *z, FIRST[kind], DEV),
            "separation": separation(P, X, cuts["low"][2], cuts["high"][2], FIRST[kind], DEV)}


def entry(d) -> dict:
    """The rule of the pre-registration, from the development file alone. The strategies use the model, so the model must be in."""
    inn = {n: bool(d[k]["D"] > 0 and d[k]["t"] >= ENTRY) for n, k in MEASURES.items()}
    h = d["chosen_on_half_1_read_on_1_and_2"]
    return inn | {"strategies": inn["model"] and max(h["trend_phase"][1], h["range_phase"][1]) > 0}


MEASURES = {"model": "separation", "compression": "compression"}


def claims(res, inn) -> dict:
    """What a reading says about each hypothesis of the gate; names not admitted do not appear."""
    out = {n: {"family": "phase", "D": res[k]["D"], "t": res[k]["t"], "df": res[k]["months"] - 1} for n, k in MEASURES.items() if inn[n]}
    s = res["strategies"]
    return out | {c: {"family": "strategy", "sharpe": s[c]["sharpe"], "t": s[c]["t"], "t_alpha": s[c]["t_alpha"], "df": s["months"] - 1,
                      "phase": c != "mlp"} for c in (PAIRS if inn["strategies"] else ())}


def passed(c) -> bool:
    """The filter of 2023: right signs only, one year has no power."""
    return bool(c["D"] > 0) if c["family"] == "phase" else bool(c["sharpe"] > 0 and c["t_alpha"] > 0)


def digest(*paths) -> str:
    return hashlib.sha256(b"".join(Path(p).read_bytes().replace(b"\r\n", b"\n") for p in paths)).hexdigest()


def read(kind, start, end):
    fr = json.loads(Path(f"data/phase1/frozen_{kind}.json").read_text(encoding="utf-8"))
    if fr["names"] != names(kind):
        raise SystemExit("the list of instruments changed after the freeze")
    D, F = panel(kind, end)
    score = phase(D, F, kind, end)
    k = np.isfinite(score)
    R, G = strategies(D, F, score, fr, kind, end)
    return {"separation": separation(D[k], score[k], fr["cuts"]["low"][2], fr["cuts"]["high"][2], start, end),
            "compression": separation(D[k], compression(D[k]), *fr["narrow"], start, end),
            "strategies": score_card(R, G, start, end, YEAR[kind], COST[kind])}, R


def main() -> int:
    ap = argparse.ArgumentParser(description="PHASE1: phases of a market and what they pay")
    ap.add_argument("stage", choices=["dev", "val", "test"])
    ap.add_argument("kind", choices=KINDS)
    a = ap.parse_args()
    for s in (sys.stdout, sys.stderr):
        s.reconfigure(encoding="utf-8", errors="replace")
    t0, path = time.time(), OUT / f"phase1_{a.stage}_{a.kind}.json"
    frozen, code = Path(f"data/phase1/frozen_{a.kind}.json"), digest(*(Path(__file__).parent / f"phase1_{n}.py" for n in ("judge", "lib", "engine", "nets", "verdict")))
    if a.stage == "dev":
        if list(OUT.glob("phase1_*val_*")):
            raise SystemExit("a validation was read: no group can be chosen again")
        res = dev(a.kind)
        frozen.write_text(json.dumps(res), encoding="utf-8")
        res = {k: v for k, v in res.items() if k not in ("ci", "cf", "family")} | {"enters": entry(res), "frozen_sha256": digest(frozen)}
    else:
        d = json.loads((OUT / f"phase1_dev_{a.kind}.json").read_text(encoding="utf-8"))
        inn = d["enters"]
        if not any(inn.values()):
            raise SystemExit("this group did not enter: closed on development")
        V.admitted()                                                    # every group has its development before the first reading
        if d["frozen_sha256"] != digest(frozen):
            raise SystemExit("the frozen rules are not the published ones")
        if a.stage == "test":
            v = json.loads((OUT / f"phase1_val_{a.kind}.json").read_text(encoding="utf-8"))
            if f"{a.kind}" not in json.loads((OUT / "phase1_family.json").read_text(encoding="utf-8"))["groups"]:
                raise SystemExit("not in the family frozen by phase1_verdict.py")
            if v["code_sha256"] != code:
                raise SystemExit("the code changed after the validation")
            go = {n for n, c in v["claims"].items() if passed(c)}
        with open(OUT / f"phase1_{a.stage}_{a.kind}.lock", "x", encoding="utf-8") as f:  # before any number: an interrupted reading is a reading
            f.write(code)
        res, R = read(a.kind, *((DEV, VAL) if a.stage == "val" else (VAL, TEST)))
        res |= {"frozen_sha256": digest(frozen), "code_sha256": code, "claims": claims(res, inn)}
        if a.stage == "test":                                           # only what passed 2023 is shown
            keep = {x for c in go & set(PAIRS) for x in (c, *PAIRS[c])} | {"long", "tsmom", "days", "months"}
            res["claims"] = {n: c for n, c in res["claims"].items() if n in go}
            res["strategies"] = {c: v for c, v in res["strategies"].items() if c in keep}
            res |= {k: res[k] if n in go else None for n, k in MEASURES.items()}
            R = R[[c for c in R if c in keep]]
        R.to_parquet(f"data/phase1/returns_{a.stage}_{a.kind}.parquet")
    path.write_text(json.dumps(res, indent=1), encoding="utf-8", newline="\n")
    print(json.dumps(res, indent=1), "seconds", round(time.time() - t0, 1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
