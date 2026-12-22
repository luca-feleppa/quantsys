# DIR1 JUDGE (pre-reg 2026-12-22): direction at 15/30/60 minutes. Stages, each read once:
#   controls   v2: planted signal with the IC that would pay the costs, and placebo with random
#              signs. A model that fails makes its own rules "no conclusion". (v1 planted IC
#              0.03, which these models rarely recover: results/vols/dir1_controls.json.)
#   val        2024: gate IC t >= 2 and gross gain >= 4 bps per trade; secondary readings
#   test       2025-01 -> 2026-10-21, only rules that passed val; Holm over 21, fixed
# H1-H3 (amendment 1) are specialists: trained on moments with forecast vol >= 40 bps, they
# trade always and only when it is >= 83 bps, where a 57.5% hit rate pays the cost.
import argparse
import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(Path(__file__).parent))
import dir1_features as DF  # noqa: E402
import dir1_models as DM  # noqa: E402

HZ, RULES = DF.HORIZONS, ("M1", "M2", "M3", "V1", "V2", "H1", "H2", "H3")
SPLIT = {"val": ("2020-07-01", "2023-07-01", "2024-01-01", "2025-01-01"),        # fit | hold | out | end
         "test": ("2020-07-01", "2024-01-01", "2025-01-01", "2026-10-22")}
EMBARGO = pd.Timedelta(days=1)
COST, MAKER, TOP_Q, GATE_T, GATE_GROSS_BPS = 10e-4, 4e-4, 0.95, 2.0, 4.0
VOL_TRAIN, VOL_TRADE, H_MIN = 40e-4, 83e-4, 30
EVERY = [f"{r}_{h}" for r in RULES for h in HZ if r[0] != "H" or h >= H_MIN]
M_FAMILY, ALPHA, MIN_TRADES, NW_LAG, PLANT_IC, PLANT_SEED = 21, 0.05, 200, 5, (0.13, 0.10, 0.07), 1
MODEL_OF = {"M1": "M1", "H1": "M1", "M2": "M2", "H2": "M2", "M3": "M3"}   # V1, V2, H3 have no model
STATES = ["hmm_low", "hmm_mid", "hmm_high"]
OUT = Path("results/vols")


class NoConclusion(Exception):
    """A control failed."""


# t statistic of the mean of a daily series, Newey-West.
def nw_t(x: np.ndarray, lag: int = NW_LAG) -> float:
    x = np.asarray(x, float)
    e, n = x - x.mean(), len(x)
    v = e @ e / n + 2 * sum((1 - j / (lag + 1)) * (e[j:] @ e[:-j]) / n for j in range(1, lag + 1))
    return float(x.mean() / np.sqrt(v / n)) if v > 1e-30 else 0.0


def daily(x, idx) -> np.ndarray:
    return pd.Series(x, idx).groupby(idx.floor("D")).sum().values


# Information coefficient, and its t from the daily sums of score x scaled return.
def ic(score, y, idx) -> dict:
    ok = np.isfinite(score) & np.isfinite(y)
    s, r = score[ok], np.clip(y[ok], -DM.CLIP, DM.CLIP)
    if s.std() == 0:
        return {"ic": 0.0, "t": 0.0, "n": int(ok.sum())}
    s, r = (s - s.mean()) / s.std(), (r - r.mean()) / r.std()
    return {"ic": float((s * r).mean()), "t": nw_t(daily(s * r, idx[ok])), "n": int(ok.sum())}


# P&L of a -1/0/+1 position held h minutes, capital split over the overlapping trades.
def pnl(pos, ret, idx, h) -> dict:
    from scipy import stats                                            # noqa: PLC0415
    ok = np.isfinite(ret)
    p, r, ix = pos[ok], ret[ok], idx[ok]
    on = p != 0
    if not on.any():
        return {"trades": 0, "gross_bps": 0.0, "net_t": 0.0, "p": 1.0}
    g, share = p * r, DF.TICK / h
    net = daily((g - COST * np.abs(p)) * share, ix)
    t = nw_t(net)
    return {"trades": int(on.sum()), "gross_bps": float(g[on].mean() * 1e4), "gross_t": nw_t(daily(g * share, ix)),
            "net_t": t, "p": float(stats.norm.sf(t)), "net_ann": float(net.mean() * 365),
            "sharpe": float(net.mean() / net.std() * np.sqrt(365)), "maker_t": nw_t(daily((g - MAKER * np.abs(p)) * share, ix)),
            "long_share": float((p[on] > 0).mean())}


# 60 lagged 1m returns per tick, and the six minute channels read by M2.
def minute_inputs(i, s1):
    d = DF.load()
    b, le = d["BTCUSDT"], np.log(d["ETHUSDT"]["close"].values)
    lp, vol = np.log(b["close"].values), b["volume"].values
    r, re = np.diff(lp, prepend=lp[0]), np.diff(le, prepend=le[0])
    cr2, cv, k = DF.cs(r ** 2), DF.cs(vol), np.arange(len(lp))
    n = np.minimum(k + 1, DF.DAY)
    s = np.sqrt(DF.back(cr2, k, DF.DAY) / n + DF.EPS)
    se = np.sqrt(DF.back(DF.cs(re ** 2), k, DF.DAY) / n + DF.EPS)
    vol_mean = DF.back(cv, k, DF.DAY) / n
    _, sd, dev = DF.vwap_z(lp, DF.cs(b["quote_vol"].values), cv, cr2, k, np.maximum(k + 1 - DF.DAY, 0))
    flow = 2 * b["taker_buy_vol"].values / np.maximum(vol, DF.EPS) - 1
    ch = [r / s, re / se, flow, np.log((vol + 1e-3) / (vol_mean + 1e-3)) / 2, np.log(b["high"].values / b["low"].values) / s, dev / sd]
    lags = (r[i[:, None] - np.arange(DF.LAGS)] / s1[:, None]).clip(-8, 8)
    return lags, np.nan_to_num(np.stack(ch, 1)).clip(-8, 8).astype(np.float32)


class Panel:
    def __init__(self, stage: str):
        import torch                                                   # noqa: PLC0415
        f = pd.read_parquet(DF.DATA / "features.parquet")
        a, h0, o0, e0 = (pd.Timestamp(x) for x in SPLIT[stage])
        f = f[(f.index >= a) & (f.index < e0)]
        rows = np.arange(len(f))
        self.f, self.idx = f, f.index
        self.fit = rows[f.index < h0 - EMBARGO]
        self.hold = rows[(f.index >= h0) & (f.index < o0 - EMBARGO)]
        self.out = rows[(f.index >= o0) & (f.index < e0 - pd.Timedelta(minutes=max(HZ) + 1))]
        self.both = np.concatenate([self.fit, self.hold])
        self.sig = np.sqrt(np.exp(f[[f"lrv_{h}" for h in HZ]].values))
        self.ret = f[[f"y_{h}" for h in HZ]].values
        self.y = self.ret / self.sig
        self.names = [c for c in f.columns if c not in DF.META]
        X = f[self.names].values
        if not np.isfinite(X).all() or not np.isfinite(self.sig).all():
            raise NoConclusion("missing inputs")
        self.X = ((X - X[self.fit].mean(0)) / (X[self.fit].std(0) + 1e-9)).clip(-8, 8)
        self.i = f["i"].values.astype(np.int64)
        self.dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
        self.lags, minute = minute_inputs(self.i, f["s1"].values)
        self.minute = torch.from_numpy(minute).to(self.dev)
        self.Xh, self.Xo = (np.column_stack([self.X, *(DM.scaled_pca(self.lags, self.y[:, k], r) for k in range(len(HZ)))])
                            for r in (self.fit, self.both))

    def col(self, prefixes) -> np.ndarray:
        return self.X[:, [k for k, n in enumerate(self.names) if n.startswith(tuple(prefixes))]]


# Scores on (holdout, output) rows. A replaced target drops the factors built on the real one.
def scores(p: Panel, rule: str, y=None):
    Xh, Xo, yy = (p.Xh, p.Xo, p.y) if y is None else (p.X, p.X, y)
    if rule == "M1":
        return DM.fit_gbm(Xh, Xo, yy, p.fit, p.hold, p.out)
    th, to = (DM.Tape(p.minute, p.i, X, yy, p.sig, p.dev) for X in (Xh, Xo))
    return DM.fit_net(rule, th, to, p.fit, p.hold, p.out)


# The common rule: enter where |score| x forecast vol is above its holdout 95th percentile.
def model_position(sh, so, sig_h, sig_o):
    thr = np.quantile(np.abs(sh) * sig_h, TOP_Q)
    return np.sign(so) * (np.abs(so) * sig_o > thr)


# Beyond k sigma from the Rome-day VWAP with forecast vol above its past median. Reversal or
# continuation is chosen on the past rows only.
def band_position(p: Panel, k: int, j: int):
    z = p.f["vwap_rome_z"].values
    raw = np.sign(z) * ((np.abs(z) > k) & (p.sig[:, j] > np.median(p.sig[p.both, j])))
    sign = float(np.sign(np.nansum(raw[p.both] * p.ret[p.both, j])))
    return raw * sign, z * sign, "continuation" if sign > 0 else "reversal"


# Direction only where the forecast vol can pay for it. Scores outside those ticks are NaN,
# so the IC is measured on them alone.
def specialist(p: Panel, rule: str, j: int):
    on = p.sig[p.out, j] >= VOL_TRADE
    if rule == "H3":
        z, big = p.f["vwap_rome_z"].values, p.both[p.sig[p.both, j] >= VOL_TRADE]
        sign = float(np.sign(np.nansum(np.sign(z[big]) * p.ret[big, j])))
        s, note = sign * z[p.out], "continuation" if sign > 0 else "reversal"
    else:
        fit, hold = (r[p.sig[r, j] >= VOL_TRAIN] for r in (p.fit, p.hold))
        if rule == "H1":
            o, note = DM.fit_gbm(p.Xh, p.Xo, p.y[:, [j]], fit, hold, p.out, leaf=1000)[1:]
            s = o[:, 0]
        else:
            th, to = (DM.Tape(p.minute, p.i, X, p.y, p.sig, p.dev) for X in (p.Xh, p.Xo))
            o, note = DM.fit_net("M2", th, to, fit, hold, p.out)[1:]
            s = o[:, j]
    return np.where(on, np.sign(s), 0.0), np.where(on, s, np.nan), note


def judge_rules(p: Panel, wanted) -> dict:
    res, io = {}, p.idx[p.out]
    for rule in [r for r in RULES if any(x.startswith(r) for x in wanted)]:
        t0 = time.time()
        if rule[0] == "M":
            sh, so, note = scores(p, rule)
        for j, h in enumerate(HZ):
            if f"{rule}_{h}" not in wanted:
                continue
            if rule[0] == "M":
                pos, s = model_position(sh[:, j], so[:, j], p.sig[p.hold, j], p.sig[p.out, j]), so[:, j]
            elif rule[0] == "H":
                pos, s, note = specialist(p, rule, j)
            else:
                pos, s, note = band_position(p, int(rule[1]), j)
                pos, s = pos[p.out], s[p.out]
            v = res[f"{rule}_{h}"] = {"ic": ic(s, p.y[p.out, j], io), "trade": pnl(pos, p.ret[p.out, j], io, h), "note": note}
            print(f"{rule}_{h}: IC {v['ic']['ic']:+.4f} t {v['ic']['t']:+.2f} | trades {v['trade']['trades']} gross {v['trade']['gross_bps']:+.2f} bps"
                  f" net t {v['trade']['net_t']:+.2f} | {time.time() - t0:.0f}s", flush=True)
    return res


def holm(p: dict, m: int = M_FAMILY) -> dict:
    out, alive = {}, True
    for i, k in enumerate(sorted(p, key=p.get)):
        alive = alive and p[k] <= ALPHA / (m - i)
        out[k] = bool(alive)
    return out


def controls(p: Panel) -> dict:
    noise = p.y * np.random.default_rng(PLANT_SEED).choice([-1.0, 1.0], len(p.y))[:, None]   # real distribution, no signal
    plant = np.sign(p.f["ret_60"].values) * np.sign(p.f["flow_60"].values)
    planted = noise + np.array(PLANT_IC) * np.nanstd(noise[p.fit].clip(-DM.CLIP, DM.CLIP), axis=0) * plant[:, None]
    io, res = p.idx[p.out], {}
    for rule in ("M1", "M2", "M3"):
        for name, y in (("placebo", noise), ("planted", planted)):
            so = scores(p, rule, y)[1]
            res[f"{rule}_{name}"] = {str(h): ic(so[:, j], y[p.out, j], io) for j, h in enumerate(HZ)}
            print(rule, name, {h: round(v["t"], 2) for h, v in res[f"{rule}_{name}"].items()}, flush=True)
    sound = [r for r in ("M1", "M2", "M3") if all(v["t"] >= 2 for v in res[f"{r}_planted"].values())
             and all(abs(v["t"]) < 3 for v in res[f"{r}_placebo"].values())]
    return {"verdict": "PASS" if len(sound) == 3 else "PARTIAL", "sound": sound, "detail": res}


# Rules of a model that failed its control lead to no conclusion.
def usable(rule: str, sound) -> bool:
    return rule[:2] not in MODEL_OF or MODEL_OF[rule[:2]] in sound


# Do denoised lags forecast better than raw lags in the same ridge? Holm over 9.
def read_denoising(p: Panel) -> dict:
    from scipy import stats                                            # noqa: PLC0415
    io, res, pv = p.idx[p.out], {}, {}
    raw = DM.fit_ridge(p.lags, p.y, p.fit, p.hold, p.out)
    u = lambda v: (v - v.mean()) / (v.std() + 1e-12)                   # noqa: E731
    for name, pre in (("scaled_pca", None), ("cross_pca", ["pca_"]), ("haar", ["haar_"])):
        for j, h in enumerate(HZ):
            Z = DM.scaled_pca(p.lags, p.y[:, j], p.fit) if pre is None else p.col(pre)
            s = DM.fit_ridge(Z, p.y[:, [j]], p.fit, p.hold, p.out)[:, 0]
            y = np.clip(p.y[p.out, j], -DM.CLIP, DM.CLIP)
            t = nw_t(daily((u(s) - u(raw[:, j])) * u(y), io))
            res[f"{name}_{h}"], pv[f"{name}_{h}"] = {"ic": ic(s, y, io), "gain_t": t}, float(stats.norm.sf(t))
    res["raw_lags"] = {str(h): ic(raw[:, j], p.y[p.out, j], io) for j, h in enumerate(HZ)}
    res["holm"] = holm(pv, 9)
    on = p.f[STATES].values[p.out].argmax(1)
    res["raw_lags_60m_by_regime"] = {n: ic(raw[on == k, 2], p.y[p.out, 2][on == k], io[on == k]) for k, n in enumerate(STATES)}
    return res


# Variance of the next four hours, forecast at the start of each Rome slot. Both sides are
# recalibrated on past rows with the same log regression.
def read_regimes(p: Panel) -> dict:
    from quantsys.model.vol_metrics import qlike, qlike_series         # noqa: PLC0415
    loc = p.idx.tz_localize("UTC").tz_convert("Europe/Rome")
    s0 = np.flatnonzero((loc.minute == 0) & (loc.hour % 4 == 0))
    y, hmm, har = (p.f[c].values[s0] for c in ("rvfut_240", "hmm_slot_lrv", "lrv_240"))
    past, now = np.isin(s0, p.both) & np.isfinite(y), np.isin(s0, p.out) & np.isfinite(y)

    def fitted(*xs):
        A = np.column_stack([np.ones(len(s0)), *xs])
        b, *_ = np.linalg.lstsq(A[past], y[past], rcond=None)
        return np.exp((A @ b + (y[past] - A[past] @ b).var() / 2)[now])
    fc = {"har": fitted(har), "hmm": fitted(hmm), "har_hmm": fitted(har, hmm), "hmm_uncalibrated": np.exp(hmm[now])}
    rv, day = np.exp(y[now]), p.idx[s0[now]]
    loss = {k: qlike_series(rv, v) for k, v in fc.items()}
    st, hrs = p.f[STATES].values[s0[now]].argmax(1), loc[s0[now]].hour
    vol = lambda m: round(float(np.sqrt(rv[m].mean()) * 1e4), 1) if m.any() else None  # noqa: E731
    return {"qlike": {k: float(qlike(rv, v)) for k, v in fc.items()}, "n": int(now.sum()),
            "t_hmm_minus_har": nw_t(daily(loss["hmm"] - loss["har"], day)), "t_both_minus_har": nw_t(daily(loss["har_hmm"] - loss["har"], day)),
            "slots": {f"{h:02d}-{h + 4:02d}": {"share": {n: round(float((st[hrs == h] == k).mean()), 3) for k, n in enumerate(STATES)},
                                                "vol_bps": {n: vol((hrs == h) & (st == k)) for k, n in enumerate(STATES)}} for h in range(0, 24, 4)}}


GROUPS = {"G0_raw": ("ret_", "sign_", "flow_", "rev_", "relvol"), "G1_vwap": ("vwap_", "rome_"), "G2_denoise": ("pca_", "haar_"),
          "G3_regime": ("hmm_",), "G4_vol": ("lrv_",), "G5_clock_macro": ("us_", "hour_", "weekend", "vix", "spx", "dxy")}


def read_groups(p: Panel) -> dict:
    io, res = p.idx[p.out], {}
    for g, pre in GROUPS.items():
        s = DM.fit_ridge(p.col(pre), p.y, p.fit, p.hold, p.out)
        res[g] = {str(h): ic(s[:, j], p.y[p.out, j], io) for j, h in enumerate(HZ)}
    return res


def report(stage: str) -> Path:
    return OUT / f"dir1v2_{stage}.json"


def main() -> int:
    ap = argparse.ArgumentParser(description="DIR1 judge: direction at 15/30/60 minutes")
    ap.add_argument("stage", choices=["controls", "val", "test"])
    stage = ap.parse_args().stage
    if report(stage).exists():
        raise SystemExit(f"{report(stage)} already exists: the stage is read once")
    prev = {"val": "controls", "test": "val"}.get(stage)
    if prev and not report(prev).exists():
        raise SystemExit(f"run {prev} first")
    before = json.loads(report(prev).read_text(encoding="utf-8")) if prev else {}
    if stage == "test" and not before.get("advanced"):
        raise SystemExit("no rule passed val: the test is not read")
    p = Panel("test" if stage == "test" else "val")
    report(stage).write_text(json.dumps({"verdict": "STARTED"}), encoding="utf-8")   # one reading, even if interrupted
    if stage == "controls":
        res = controls(p)
    elif stage == "val":
        r = judge_rules(p, EVERY)
        adv = [k for k, v in r.items() if usable(k, before["sound"]) and v["ic"]["t"] >= GATE_T and v["trade"]["gross_bps"] >= GATE_GROSS_BPS]
        res = {"verdict": "ADVANCE" if adv else "FAIL", "advanced": adv, "rules": r, "no_conclusion": [k for k in EVERY if not usable(k, before["sound"])],
               "readings": {"denoising": read_denoising(p), "regimes": read_regimes(p), "groups_ridge": read_groups(p)}}
    else:
        r = judge_rules(p, before["advanced"])
        sig = holm({k: (r[k]["trade"]["p"] if k in r else 1.0) for k in EVERY})
        ok = [k for k, v in r.items() if sig[k] and v["trade"]["net_t"] > 0 and v["ic"]["ic"] > 0 and v["trade"]["trades"] >= MIN_TRADES]
        res = {"verdict": "PASS" if ok else "FAIL", "passed": ok, "rules": r, "holm": sig}
    report(stage).write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in res.items() if k in ("verdict", "sound", "advanced", "no_conclusion", "passed")}))
    return 0


if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):
        _s.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
