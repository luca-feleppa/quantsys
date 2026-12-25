# CAL20 (pre-reg in STATUS.md): does HAR-C on deseasonalized returns beat the daily WLS HAR-C in 2020-2021, years in
# which no hour-of-week correction of a coin quoted in dollars was ever scored? No trees, no network. One reading.
#   HCW  returns divided by the square root of their hour-of-week factor, the daily WLS of the claim on them, forecast
#        multiplied by the mean factor of the next 30 clock hours. Factors re-estimated every quarter on past returns
#   H1   HCW against HAR-C on BTC
#   H2   the same on the hourly mean loss of seven other coins. Scored only if H1 passes, otherwise they stay unread
# Fixed order, so both are judged at 5%. Same definition of HCW as the simulation that proposed it.
# Candles start at the listing of each pair, not in 2019: from 2019 alone the WLS of BTC sits on its floor for 28 hours of
# March and April 2020 (0.16% of the labels, above MAX_FLOOR: no conclusion whatever the losses). Counted before any loss.
#   known | download | count | size | controls | read
# `known` scores HCW on 2022-2024, years already read, and keeps the numbers quoted in the pre-registration.
# `count` sees no loss. `size` is synthetic: its weekly profile comes from 2022-2024, years already read. `controls`
# scores HAR-C against the last day's variance and says only whether the factors rotated in time pass, not by how much.
import argparse
import importlib.util
import io
import json
import os
import sys
import time
import zipfile
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

os.environ.setdefault("OMP_NUM_THREADS", "1")                           # before numpy: small systems, one thread is faster
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np                                                      # noqa: E402
import pandas as pd                                                     # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def _load(name: str, folder: str = "vol"):
    s = importlib.util.spec_from_file_location(name, ROOT / "scripts" / folder / f"{name}.py")
    m = importlib.util.module_from_spec(s)
    s.loader.exec_module(m)
    return m


P = _load("pan1_judge")
C1, F3 = P.C1, P.F3
H = F3.H

# Every coin of the closed panels (PAN1, UNI1) already listed on 2019-01-01, where the candles of PAN1 begin.
BTC = "BTCUSDT"
OTHERS = ("ETHUSDT", "BNBUSDT", "LTCUSDT", "XRPUSDT", "ADAUSDT", "ETCUSDT", "TRXUSDT")
PANEL_START = pd.Timestamp("2019-01-01", tz="UTC")
BTC_LISTED = pd.Timestamp("2017-08-17 04:00", tz="UTC")                 # first bar of BTC, start of the invented histories
SPAN = ("2020-01-01", "2022-01-01")
END = pd.Timestamp("2022-01-03", tz="UTC")                              # the last label needs 30 more bars
SOURCE, HOME, OUT = Path("data/pan1"), Path("data/cal20"), Path("results/vols")
EARLY = [str(m) for m in pd.period_range("2017-07", "2018-12", freq="M")]
ARCHIVE = "https://data.binance.vision/data/spot/monthly/klines/{s}/1h/{s}-1h-{m}.zip"

FACTOR_DAYS, LEVEL_H, MIN_CELL = 1095, 168, 60                          # window of the factors, their local level, returns per cell
ROTATIONS = (78, 84, 90)                                                # hours: day and night swapped, and a quarter of a day off
MATERIAL, ALPHA, NU_PER_HOUR, NU_MAX = 0.97, 0.05, 0.00773, 24
MIN_COVERAGE, MAX_FLOOR, MAX_FALSE = 0.95, 0.001, 0.05
MIN_COINS_BELOW = 5                                                     # of the seven: H2 must not rest on one coin
MIN_POSITIVE = 0.80                                                     # share of the histories with the full profile that pass H1
KNOWN = (BTC, "ETHUSDT")
MARCH = ("2020-03-01", "2020-04-01")                                    # inside the gate, reported off gate without it
CUTS = 6                                                                # instants of the causality check on real candles
AMPLITUDES = {"none": 0.0, "half": 0.5, "full": 1.0}                    # powers of the 2022-2024 weekly profile
SIZE_REPS = {"none": 200, "half": 100, "full": 100}
REL_SE = 0.029                                                          # of the ratio, HCW on BTC 2023-2024: already read, the wider pair of years


def report(stage: str) -> Path:
    return OUT / f"cal20_{stage}.json"


def write(path: Path, res: dict):
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(res, indent=2), encoding="utf-8")
    os.replace(tmp, path)


# ---- candles ----------------------------------------------------------------------------------------

def month(sym: str, m: str) -> pd.DataFrame | None:
    import requests                                                     # noqa: PLC0415
    for k in range(6):
        r = requests.get(ARCHIVE.format(s=sym, m=m), timeout=60)
        if r.status_code == 404:                                        # not listed yet
            return None
        if r.ok:
            z = zipfile.ZipFile(io.BytesIO(r.content))
            return pd.read_csv(z.open(z.namelist()[0]), header=None)
        time.sleep(2 ** k)
    r.raise_for_status()


# Bars before 2019, cleaned as in WKND: after the halt of February 2018 some open at 28 past.
def fetch(sym: str) -> str:
    from quantsys import data as qd                                     # noqa: PLC0415
    p = HOME / f"{sym}_early.parquet"
    if not p.exists():
        raw = qd._sanitize(qd._raw_to_df(pd.concat([x for x in (month(sym, m) for m in EARLY) if x is not None]).values.tolist()), "1h")
        raw["open_time"] = raw["open_time"].dt.floor("h")
        raw = raw[raw["open_time"] < PANEL_START]
        if not raw["open_time"].is_unique:
            raise SystemExit(f"{sym}: two bars in the same hour")
        raw.to_parquet(p.with_suffix(".tmp"), index=False)
        os.replace(p.with_suffix(".tmp"), p)
    return str(C1.read_candles(p)["open_time"].iloc[0])


def download() -> dict:
    HOME.mkdir(parents=True, exist_ok=True)
    return {s: fetch(s) for s in (BTC, *OTHERS)}


def files(sym: str) -> tuple:
    return HOME / f"{sym}_early.parquet", SOURCE / f"{sym}_candles.parquet"


def candles(sym: str) -> pd.DataFrame:
    early, late = (C1.read_candles(p) for p in files(sym))
    if not early["open_time"].iloc[-1] < late["open_time"].iloc[0] == PANEL_START:
        raise SystemExit(f"{sym}: the two files do not join")
    raw = pd.concat([early, late[late["open_time"] < END]], ignore_index=True)
    return raw[["open_time", "close", "volume"]]


# Stops if a file is not the one whose hours were counted.
def assert_counted(coins: tuple):
    seen = json.loads((HOME / "count.json").read_text(encoding="utf-8"))
    if seen["verdict"] != "COUNTED" or any(seen["by_coin"][s]["sha256"] != [C1.sha(p) for p in files(s)] for s in coins):
        raise SystemExit("the candles are not the ones counted")


# ---- the corrected baseline -------------------------------------------------------------------------

def cell(t: pd.DatetimeIndex) -> np.ndarray:
    return np.asarray(t.dayofweek * 24 + t.hour)


# Factor of each hour of the week at `origin`, mean one. Geometric mean of r2 over its level in the previous 168 bars, on
# the FACTOR_DAYS before the origin. An hourly return is known when its bar closes, so no embargo is needed here; the
# 30-hour targets keep the 31 hours of the daily WLS. Zero returns and returns across a hole are left out.
def factors(r: pd.Series, origin: pd.Timestamp) -> np.ndarray:
    t, r2 = r.index, np.r_[np.nan, r.values[1:] ** 2]                   # the first bar has no return
    z = r2 / pd.Series(r2).rolling(LEVEL_H).mean().shift(1).values
    step = np.r_[False, np.diff(t.values) == np.timedelta64(1, "h")]
    k = np.asarray((t < origin) & (t >= origin - pd.Timedelta(days=FACTOR_DAYS))) & step & np.isfinite(z) & (z > 0)
    n = np.bincount(cell(t[k]), minlength=168)
    if n.min() < MIN_CELL:
        raise SystemExit(f"{origin:%Y-%m-%d}: an hour of the week has {n.min()} returns")
    s = np.exp(np.bincount(cell(t[k]), np.log(z[k]), 168) / n)
    return s / s.mean()


# Log of the mean factor of the 30 clock hours after a bar of each cell. Future holes are not known at t.
def ahead(s: np.ndarray) -> np.ndarray:
    return np.log(np.mean([np.roll(s, -k) for k in range(1, H + 1)], axis=0))


def returns(raw: pd.DataFrame) -> pd.Series:
    c = raw["close"].astype(float).values
    return pd.Series(np.r_[0.0, np.diff(np.log(c))], index=pd.DatetimeIndex(raw["open_time"]).tz_localize(None))


# Forecasts for labels idx, in logs, one row each, and the floor of their own daily WLS. rotate: hours by which the
# factors are moved in time after being estimated.
def corrected(raw: pd.DataFrame, har: pd.DataFrame, idx: pd.DatetimeIndex, rotate: int = 0) -> pd.DataFrame:
    r, out = returns(raw), []
    for o, g in pd.Series(0, index=idx).groupby(idx.to_period("Q").start_time):
        s = np.roll(factors(r, o), rotate)
        close = np.exp(np.cumsum(r.values / np.sqrt(s[cell(r.index)])))
        d = F3.build_har_cj_frame(pd.DataFrame({"open_time": r.index, "close": close}), H, 24)
        la = ahead(s)
        d["y"] = har["y"].reindex(d.index).values - la[cell(d.index)]
        f = F3.refit_har(d, g.index)["wls"]
        low = P.har_floor(d, g.index)
        out.append(pd.DataFrame({"hcw": f + la[cell(g.index)], "on_low": f <= low + 1e-9}))
    return pd.concat(out)


# Labels of the span whose 30 target bars are contiguous. A hole before the label is seen by both models.
def labels(har: pd.DataFrame, t: pd.DatetimeIndex) -> pd.DatetimeIndex:
    span = pd.Series(t, index=t).shift(-H) - t == pd.Timedelta(hours=H)
    k = har.index[(har.index >= SPAN[0]) & (har.index < SPAN[1])]
    return k[span.reindex(k).values]


def har_of(raw: pd.DataFrame) -> pd.DataFrame:
    return F3.build_har_cj_frame(raw, H, 24)


# HAR-C, its floor and the last day's variance on the judged labels. HCW and its rotations are added only when wanted.
def base(raw: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    har, r = har_of(raw), returns(raw)
    t = labels(har, r.index)
    f = har.loc[t, ["y"]].assign(wls=F3.refit_har(har, t)["wls"], low=P.har_floor(har, t))
    if (f["wls"] < f["low"] - 1e-9).any():
        raise SystemExit("a forecast below its own floor")
    f["naive"] = np.log((r ** 2).rolling(24).mean() + 1e-12).reindex(t) + np.log(H)
    return f, har


def with_hcw(raw: pd.DataFrame, f: pd.DataFrame, har: pd.DataFrame) -> pd.DataFrame:
    return f.join(corrected(raw, har, f.index))


def with_rotations(raw: pd.DataFrame, f: pd.DataFrame, har: pd.DataFrame) -> pd.DataFrame:
    return f.assign(**{f"rot{k}": corrected(raw, har, f.index, k)["hcw"] for k in ROTATIONS})


# ---- judge ------------------------------------------------------------------------------------------

def transforms(n: int) -> int:
    return max(1, min(NU_MAX, int(NU_PER_HOUR * n)))


# One gap per hour: losses averaged over the coins, all of them present.
def compare(fr: dict, a: str, b: str, t: pd.DatetimeIndex) -> dict:
    from quantsys.model.vol_metrics import cosine_test                  # noqa: PLC0415
    la, lb = P.panel_loss(fr, a, t), P.panel_loss(fr, b, t)
    nu = transforms(len(t))
    return {"qlike_a": float(la.mean()), "qlike_b": float(lb.mean()), "ratio": float(la.mean() / lb.mean()), "nu": nu, **cosine_test(la - lb, 0.0, nu)}


# Labels at which every coin of the panel is present, and their share of the span.
def common(fr: dict) -> tuple[pd.DatetimeIndex, float]:
    full = pd.date_range(*SPAN, freq="h", inclusive="left")
    t = full
    for f in fr.values():
        t = t.intersection(f.index)
    return t, len(t) / len(full)


# HAR-C on its floor is a failed fit whose loss can hand a PASS to its opponent (amendment 1 of WF22). Up to MAX_FLOOR of
# the pair-hours a PASS must also hold without them, beyond that there is no conclusion. It can only withdraw a PASS.
def guarded(fr: dict, t: pd.DatetimeIndex) -> dict:
    # The controls do not look at HCW: a missing forecast must cost the conclusion, not become a failure of the hypothesis.
    if len(t) < MIN_COVERAGE * len(pd.date_range(*SPAN, freq="h", inclusive="left")) or not all(np.isfinite(f.loc[t, ["y", "wls", "hcw"]].values.astype(float)).all() for f in fr.values()):
        return {"outcome": "NO_CONCLUSION", "reason": "coverage or a forecast that is not finite", "n": len(t)}
    hit = {s: (f["wls"] <= f["low"] + 1e-9).reindex(t).values.astype(bool) for s, f in fr.items()}
    n, r = int(sum(h.sum() for h in hit.values())), compare(fr, "hcw", "wls", t)
    r |= {"floor_pair_hours": n, "p_gate": r["p_one_sided"], "ratio_gate": r["ratio"], "no_conclusion": n > MAX_FLOOR * len(t) * len(fr)}
    if n and not r["no_conclusion"]:
        cut = {s: f.loc[t][~hit[s]] for s, f in fr.items()}
        u = t[~np.all(list(hit.values()), axis=0)]
        q = compare(cut, "hcw", "wls", u)
        r |= {"p_gate": max(r["p_gate"], q["p_one_sided"]), "ratio_gate": max(r["ratio_gate"], q["ratio"]), "without_floor": q}
    r["outcome"] = "NO_CONCLUSION" if r["no_conclusion"] else "PASS" if r["p_gate"] <= ALPHA and r["ratio_gate"] <= MATERIAL else "NOT_SHOWN"
    return r


# Conditions that do not depend on the hypothesis. A rotation passes on the same terms as HCW: if one does, the gain is not
# in the calendar. Its size is not shown, because a rotation that loses much already tells that the calendar matters.
def check_controls(fr: dict) -> dict:
    t, cov = common(fr)
    ok = all(np.isfinite(f.loc[t].drop(columns="on_low", errors="ignore").values.astype(float)).all() for f in fr.values())
    if cov < MIN_COVERAGE or not ok:
        return {"coverage": cov, "finite": ok, "verdict": "FAILED"}
    naive = compare(fr, "wls", "naive", t)
    rot = {str(k): compare(fr, f"rot{k}", "wls", t) for k in ROTATIONS}
    rot = {k: bool(v["p_one_sided"] <= ALPHA and v["ratio"] <= MATERIAL) for k, v in rot.items()}
    good = naive["ratio"] < 1 and naive["p_one_sided"] <= ALPHA and not any(rot.values())
    return {"coverage": cov, "finite": ok, "har_vs_naive": naive, "rotation_passes": rot, "verdict": "PASSED" if good else "FAILED"}


# Fixed order: `others` is called, and the seven coins are scored, only after a PASS of H1.
def judge(btc: dict, others) -> dict:
    out = {"H1": guarded(btc, common(btc)[0]), "H2": {"outcome": "NOT_TESTED"}}
    if out["H1"]["outcome"] == "PASS":
        fr = others()
        ctrl = check_controls(fr)
        out["H2"] = {"controls": ctrl} | (guarded(fr, common(fr)[0]) if ctrl["verdict"] == "PASSED" else {"outcome": "NO_CONCLUSION"})
        if out["H2"]["outcome"] != "NO_CONCLUSION":
            below = sum(compare({s: f}, "hcw", "wls", common(fr)[0])["ratio"] < 1 for s, f in fr.items())
            out["H2"]["coins_below_one"] = below
            if out["H2"]["outcome"] == "PASS" and below < MIN_COINS_BELOW:
                out["H2"]["outcome"] = "NOT_SHOWN"
            out["off_gate_others"] = off_gate(fr)
    return {"verdict": {h: out[h]["outcome"] for h in ("H1", "H2")}, **out, "off_gate_btc": off_gate(btc) if out["H1"]["outcome"] != "NO_CONCLUSION" else None}


def off_gate(fr: dict) -> dict:
    t, _ = common(fr)
    short = lambda u, f=fr: {k: v for k, v in compare(f, "hcw", "wls", u).items() if k in ("ratio", "t", "n")}   # noqa: E731
    gap = pd.Series(P.panel_loss(fr, "hcw", t) - P.panel_loss(fr, "wls", t), index=t).groupby(t.floor("D")).sum() / len(t)
    return {"without_march_2020": short(t[(t < MARCH[0]) | (t >= MARCH[1])]), "by_year": {str(y): short(t[t.year == y]) for y in sorted(set(t.year))},
            "weekend_labels": short(t[t.dayofweek >= 5]), "weekday_labels": short(t[t.dayofweek < 5]),
            "by_coin": {s: short(t, {s: f}) for s, f in fr.items()}, "hcw_on_its_floor": {s: int(f.loc[t, "on_low"].sum()) for s, f in fr.items()},
            "largest_days": {str(k.date()): float(v) for k, v in gap[gap.abs().sort_values(ascending=False).index[:5]].items()}}


# ---- stages -----------------------------------------------------------------------------------------

# No loss: bars, holes, labels, floor hours of HAR-C, returns per cell at each origin.
def count_one(sym: str) -> dict:
    raw = candles(sym)
    f, har = base(raw)
    r, full = returns(raw), pd.date_range(*SPAN, freq="h", inclusive="left")
    idle = pd.Series(raw["volume"].astype(float).values <= 0, index=r.index)
    least = []
    for o in pd.date_range(*SPAN, freq="QS", inclusive="left"):
        k = (r.index < o) & (r.index >= o - pd.Timedelta(days=FACTOR_DAYS)) & (r.values != 0)
        least.append(int(np.bincount(cell(r.index[k]), minlength=168).min()))
        factors(r, o)                                                   # stops if a cell is too thin
    return {"first_bar": str(raw["open_time"].iloc[0]), "missing_bars": int((~full.isin(r.index)).sum()), "zero_volume_bars": int(idle.loc[SPAN[0]:SPAN[1]].sum()),
            "zero_returns": int((r.loc[SPAN[0]:SPAN[1]] == 0).sum()), "labels": len(f), "of": len(full), "coverage": len(f) / len(full),
            "labels_with_a_zero_volume_bar": int(idle.astype(float).rolling(H).sum().shift(-H).reindex(f.index).gt(0).sum()),
            "har_floor_hours": [str(t) for t in f.index[f["wls"] <= f["low"] + 1e-9]], "least_returns_per_cell": least,
            "days_before_the_first_fit": int((pd.Timestamp(SPAN[0]) - har.index[0]).days), "sha256": [C1.sha(p) for p in files(sym)]}


def count() -> dict:
    listed = tuple(s for s in (BTC, *P.COINS, *_load("uni1_judge").NEW) if C1.read_candles(SOURCE / f"{s}_candles.parquet")["open_time"].iloc[0] == PANEL_START)
    if set(listed) != {BTC, *OTHERS}:
        raise SystemExit(f"the rule returns {listed}")
    with ProcessPoolExecutor(4) as ex:
        res = dict(zip((BTC, *OTHERS), ex.map(count_one, (BTC, *OTHERS))))
    t = pd.date_range(*SPAN, freq="h", inclusive="left")
    for s in OTHERS:
        raw = candles(s)
        t = t.intersection(labels(har_of(raw), returns(raw).index))
    ok = res[BTC]["coverage"] >= MIN_COVERAGE and len(t) >= MIN_COVERAGE * res[BTC]["of"]
    return {"verdict": "COUNTED" if ok else "TOO_FEW_LABELS", "labels_common_to_the_seven": len(t), "by_coin": res}


# Forecasts at labels before each cut do not move when every later price is replaced. Real candles, no loss.
def causal_gap(raw: pd.DataFrame, seed: int = 20) -> float:
    r, worst = returns(raw), 0.0
    har = har_of(raw)
    t, g = labels(har, r.index), np.random.default_rng(seed)
    for i in g.integers(24 * 5, len(t), CUTS):
        idx, fake = t[max(0, i - 47):i + 1], raw.copy()
        late = np.asarray(r.index > idx[-1])
        fake.loc[late, "close"] = fake.loc[~late, "close"].iloc[-1] * np.exp(np.cumsum(g.normal(0, 0.05, late.sum())))
        h2 = har_of(fake)
        for a, b in ((F3.refit_har(har, idx)["wls"], F3.refit_har(h2, idx)["wls"]), (corrected(raw, har, idx)["hcw"], corrected(fake, h2, idx)["hcw"])):
            worst = max(worst, float((a - b).abs().max()))
    return worst


def controls() -> dict:
    assert_counted((BTC,))
    null, raw = json.loads((HOME / "size.json").read_text(encoding="utf-8")), candles(BTC)
    res = check_controls({BTC: with_rotations(raw, *base(raw))}) | {"causal_gap": causal_gap(raw), "false_passes": null["none"]["passes"], "positive_passes": null["full"]["passes"] / null["full"]["n"]}
    if res["positive_passes"] < MIN_POSITIVE or res["causal_gap"] > 1e-9 or null["none"]["n"] < 100 or null["none"]["passes"] > MAX_FALSE * null["none"]["n"]:
        res["verdict"] = "FAILED"
    return res


def panel_one(sym: str) -> pd.DataFrame:
    raw = candles(sym)
    f, har = base(raw)
    return with_rotations(raw, with_hcw(raw, f, har), har)


def panel() -> dict:
    with ProcessPoolExecutor(4) as ex:
        return dict(zip(OTHERS, ex.map(panel_one, OTHERS)))


# The same code on years read long before this gate: where the assumed error and the ratios of the pre-registration come from.
def known() -> dict:
    global SPAN, END
    SPAN, END = ("2022-01-01", "2025-01-01"), pd.Timestamp("2025-01-03", tz="UTC")
    out = {}
    for s in KNOWN:
        raw = candles(s)
        f, har = base(raw)
        fr = {s: with_rotations(raw, with_hcw(raw, f, har), har)}
        t = common(fr)[0]
        spans = {"2022-2024": t, "2022-2023": t[t.year <= 2023], "2023-2024": t[t.year >= 2023]}
        res = {k: compare(fr, "hcw", "wls", u) for k, u in spans.items()}
        out[s] = {k: {"n": len(spans[k]), "ratio": v["ratio"], "rel_se": v["se"] / v["qlike_b"], "p": v["p_one_sided"]} for k, v in res.items()}
        out[s]["rotated"] = {str(k): compare(fr, f"rot{k}", "wls", t)["ratio"] for k in ROTATIONS}
    p = profile()
    return {"by_coin": out, "correlation_of_the_profile_with_itself_84h_later": float(np.corrcoef(p, np.roll(p, 84))[0, 1])}


def read() -> dict:
    if not report("controls").exists() or json.loads(report("controls").read_text(encoding="utf-8"))["verdict"] != "PASSED":
        raise SystemExit("the controls have not passed")
    assert_counted((BTC, *OTHERS))
    raw = candles(BTC)
    btc = {BTC: with_hcw(raw, *base(raw))}

    def seven():                                                        # reached only after a PASS of H1: keep it if the panel breaks
        write(HOME / "h1.json", guarded(btc, common(btc)[0]))
        return panel()
    return judge(btc, seven)


# ---- size and power ---------------------------------------------------------------------------------

# Weekly profile of BTC in 2022-2024, years already read: the factors above, reduced to an hour-of-day and a day-of-week
# part so that the noise of 168 cells does not enlarge the effect.
def profile() -> np.ndarray:
    raw = C1.read_candles(SOURCE / f"{BTC}_candles.parquet")
    raw = raw[(raw["open_time"] >= pd.Timestamp("2021-12-24", tz="UTC")) & (raw["open_time"] < pd.Timestamp("2025-01-01", tz="UTC"))]
    m = np.log(factors(returns(raw.reset_index(drop=True)), pd.Timestamp("2025-01-01"))).reshape(7, 24)
    return (m.mean(axis=1)[:, None] + m.mean(axis=0) - m.mean()).ravel()


# One invented history as long as the real one, by the generator of NULL1 (HAR-C recursion, Student returns), through the
# code of the judge, controls included.
def replicate(job: tuple) -> dict:
    name, seed, logs = job
    G = _load("null1_size", "research")
    t = pd.date_range(BTC_LISTED, END, freq="h", inclusive="left")
    s = np.exp(AMPLITUDES[name] * np.asarray(logs))
    week = np.roll(s / s.mean(), -cell(t.tz_localize(None))[0])         # the generator counts hours from the first bar
    sim = G.simulate(json.loads((ROOT / "data/null1/params.json").read_text(encoding="utf-8")), len(t), np.random.default_rng([20, list(AMPLITUDES).index(name), seed]), week)
    raw = pd.DataFrame({"open_time": t, "close": 1e4 * np.exp(np.cumsum(sim["r"]))})
    f, har = base(raw)
    fr = {BTC: with_rotations(raw, with_hcw(raw, f, har), har)}
    h, ctrl = guarded(fr, common(fr)[0]), check_controls(fr)
    return {"ratio": h["ratio"], "rel_se": h["se"] / h["qlike_b"], "t": h["t"], "outcome": h["outcome"], "controls": ctrl["verdict"], "rotations": ctrl["rotation_passes"]}


# Chance that H1 passes, p and threshold together, for a true ratio and an error wider than the one of 2023-2024.
def power() -> dict:
    g, out = np.random.default_rng(0), {}
    for wide in (1.0, 1.25, 1.5):
        se = REL_SE * wide
        for true in (1.0, 0.97, 0.95, 0.93, 0.90, 0.85):
            ratio = true + se * g.normal(size=200_000)
            t = (ratio - 1) / (se * np.sqrt(g.chisquare(NU_MAX, 200_000) / NU_MAX))
            out[f"error x{wide}, true {true}"] = float(((t <= _t(ALPHA)) & (ratio <= MATERIAL)).mean())
    return out


def size() -> dict:
    logs, out = profile().tolist(), {}
    jobs = [(k, i, logs) for k in AMPLITUDES for i in range(SIZE_REPS[k])]
    with ProcessPoolExecutor(4) as ex:
        rows = list(ex.map(replicate, jobs))
    for k in AMPLITUDES:
        x = pd.DataFrame([r for j, r in zip(jobs, rows) if j[0] == k])
        out[k] = {"n": len(x), "passes": int((x["outcome"] == "PASS").sum()), "passes_with_controls": int(((x["outcome"] == "PASS") & (x["controls"] == "PASSED")).sum()),
                  "no_conclusion": int((x["outcome"] == "NO_CONCLUSION").sum()), "controls_failed": int((x["controls"] == "FAILED").sum()),
                  "rotation_passes": {str(r): int(sum(v[str(r)] for v in x["rotations"])) for r in ROTATIONS}, "p_below_alpha": int((x["t"] < _t(ALPHA)).sum()),
                  "ratio_mean": float(x["ratio"].mean()), "ratio_quantiles": x["ratio"].quantile([.05, .25, .5, .75, .95]).round(4).tolist(), "rel_se_median": float(x["rel_se"].median())}
    return {"verdict": "SIMULATED", "profile_sd_log": float(np.std(logs)), **out, "power": power()}


def _t(level: float) -> float:
    from scipy import stats                                             # noqa: PLC0415
    return float(stats.t.ppf(level, NU_MAX))


STAGES = {"known": known, "download": download, "count": count, "size": size, "controls": controls, "read": read}


def main() -> int:
    ap = argparse.ArgumentParser(description="CAL20: HAR-C on deseasonalized returns against the daily WLS HAR-C, 2020-2021")
    ap.add_argument("stage", choices=list(STAGES))
    stage = ap.parse_args().stage
    if stage in ("controls", "read") and report(stage).exists():
        raise SystemExit(f"{report(stage)} already exists: the stage is run once")
    if stage in ("download", "count", "size") and report("controls").exists():
        raise SystemExit("counts and simulations come before the controls")
    res = STAGES[stage]()
    if stage != "download":
        write(report(stage) if stage in ("known", "controls", "read") else HOME / f"{stage}.json", res)
    print(json.dumps(res, indent=1))
    return 0


if __name__ == "__main__":
    for _st in (sys.stdout, sys.stderr):
        _st.reconfigure(encoding="utf-8", errors="replace")
    sys.exit(main())
