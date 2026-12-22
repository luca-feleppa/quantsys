# D1 — DIVERGENCE JUDGE (pre-registered in STATUS.md 2026-10-21, commit b0f85c7).
# Question: why does the NN encompass DVOL on val 2025 but show no incremental
# content against implied vol on the live 2026 ticks? Four causes to separate:
# (i) live model, (ii) comparator, (iii) regime drift, (iv) live pipeline.
#   A = rv_pred recorded live by 04b (models/itransformer)
#   B = replay of models/canonical_1h_vols
#   C = replay of models/itransformer (pipeline parity only)
# Statistic: y = c + b_K·x_K + b_X·x_X, OLS with HAC lag 30 (`ols_hac` of the ENC1
# judge), one-sided b_X > 0. Family of 3 (B|ATM, B|DVOL, A|DVOL), Holm.
# Positive control, orthogonal to H1: comparator-only regression, HAC t >= 3.
#
# Operational choices written BEFORE any outcome was read:
#   - window FROZEN at the candle end recorded in the pre-registration (last open
#     2026-10-21 18:00 UTC): later candles on disk never enlarge the sample;
#   - sample = ticks with finite y, ATM and DVOL (as the pre-registration defines
#     it); coverage of an arm = share of those ticks with a finite forecast;
#   - the Holm family keeps m = 3 even when a test is unreadable (its p is set to
#     1), so an unreadable branch can never loosen the threshold of the others.
# Read-only on every production path; the report goes to results/vols/.
import argparse
import importlib.util
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from quantsys.model.vol_metrics import EPS                             # noqa: E402

_spec = importlib.util.spec_from_file_location("enc1", Path(__file__).with_name("encompassing_judge.py"))
_enc1 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_enc1)
ols_hac, HOURS_PER_YEAR = _enc1.ols_hac, _enc1.HOURS_PER_YEAR

H = 30
FIRST_TICK = pd.Timestamp("2026-06-17 00:00", tz="UTC")
LAST_CANDLE = pd.Timestamp("2026-10-21 18:00", tz="UTC")
ALPHA = 0.05
CONTROL_T_MIN = 3.0
MIN_COVERAGE = 0.95
PARITY_TOL = 0.05
IV_MAX_AGE_MIN = 30.0
FAMILY = [("B", "atm"), ("B", "dvol"), ("A", "dvol")]
REPLAY = Path("results/vol_paper/replay")
OUT = Path("results/vols/divergence_d1.json")


# Holm step-down: reject in order of p until the first failure.
def holm(pvals: dict, alpha: float = ALPHA) -> dict:
    out, alive, m = {}, True, len(pvals)
    for i, k in enumerate(sorted(pvals, key=pvals.get)):
        alive = alive and pvals[k] <= alpha / (m - i)
        out[k] = bool(alive)
    return out


# Pre-registered consequence map. Values: True PASS, False FAIL, None unreadable.
def consequence(parity_ok, b_atm, b_dvol) -> str:
    if parity_ok is False:
        return "PIPELINE"
    if parity_ok is None or b_atm is None:
        return "NO_CONCLUSION"
    if b_atm:
        return "MODEL"
    if b_dvol is None:
        return "NO_CONCLUSION"
    return "COMPARATOR" if b_dvol else "REGIME"


def load_arm(path: Path) -> pd.Series:
    d = pd.read_parquet(path, columns=["candle_ts", "rv_pred"])
    s = pd.Series(np.log(d["rv_pred"].astype(float).values),
                  index=pd.DatetimeIndex(pd.to_datetime(d["candle_ts"], utc=True)))
    return s[~s.index.duplicated(keep="last")]


def build_frame(arms: dict) -> pd.DataFrame:
    raw = pd.read_parquet("data/raw_candles.parquet", columns=["open_time", "close"])
    c = pd.Series(raw["close"].astype(float).values,
                  index=pd.DatetimeIndex(pd.to_datetime(raw["open_time"], utc=True))).sort_index()
    c = c[c.index <= LAST_CANDLE]
    idx = pd.date_range(FIRST_TICK - pd.Timedelta(hours=1),
                        LAST_CANDLE - pd.Timedelta(hours=H), freq="1h")
    # rows are shifted by position: a missing candle would misalign the target.
    seg = c[c.index >= idx[0]]
    assert len(seg) == int((LAST_CANDLE - idx[0]) / pd.Timedelta("1h")) + 1, "holed candle series"
    lr2 = np.log(c / c.shift(1)) ** 2
    df = pd.DataFrame({"y": np.log(lr2.rolling(H).sum().shift(-H) + EPS).reindex(idx)})

    # ATM as of the tick (candle close), same staleness rule as the live path.
    iv = pd.read_parquet("data/iv/atm_30h.parquet", columns=["timestamp", "iv_30h"])
    iv["timestamp"] = pd.to_datetime(iv["timestamp"], utc=True).astype("datetime64[us, UTC]")
    tick = pd.DataFrame({"tick": (idx + pd.Timedelta(hours=1)).astype("datetime64[us, UTC]")})
    m = pd.merge_asof(tick, iv.sort_values("timestamp"), left_on="tick", right_on="timestamp",
                      tolerance=pd.Timedelta(minutes=IV_MAX_AGE_MIN))
    # DVOL candle whose open equals t: it closes exactly at the tick.
    dv = pd.read_parquet("data/iv/dvol.parquet", columns=["timestamp", "dvol"])
    dv = pd.Series(dv["dvol"].astype(float).values,
                   index=pd.DatetimeIndex(pd.to_datetime(dv["timestamp"], utc=True)))
    dv = dv[~dv.index.duplicated(keep="last")]
    df["atm"] = np.log((m["iv_30h"].astype(float).values / 100) ** 2 * H / HOURS_PER_YEAR)
    df["dvol"] = np.log((dv.reindex(idx).values / 100) ** 2 * H / HOURS_PER_YEAR)
    df = df[np.isfinite(df[["y", "atm", "dvol"]]).all(axis=1)]
    for name, s in arms.items():
        df[name] = s.reindex(df.index).replace([np.inf, -np.inf], np.nan)
    return df


def judge(df: pd.DataFrame) -> dict:
    one = np.ones(len(df))
    controls = {k: ols_hac(df["y"].values, np.column_stack([one, df[k]]), ["const", k])
                for k in ("atm", "dvol")}
    ctrl_ok = {k: controls[k][k]["coef"] > 0 and controls[k][k]["t_hac"] >= CONTROL_T_MIN
               for k in controls}
    coverage = {a: float(df[a].notna().mean()) for a in ("A", "B", "C")}

    fits, readable, pvals = {}, {}, {}
    for a, k in FAMILY + [("A", "atm")]:                # A|ATM: descriptive, off family
        e = df[df[a].notna()]
        fits[f"{a}|{k}"] = ols_hac(e["y"].values,
                                   np.column_stack([np.ones(len(e)), e[k], e[a]]),
                                   ["const", "b_k", "b_x"])
    for a, k in FAMILY:
        n = f"{a}|{k}"
        readable[n] = bool(ctrl_ok[k] and coverage[a] >= MIN_COVERAGE)
        pvals[n] = fits[n]["b_x"]["p_one_sided_gt0"] if readable[n] else 1.0
    rej = holm(pvals)
    res = {n: (rej[n] if readable[n] else None) for n in pvals}

    both = df[df["A"].notna() & df["C"].notna()]
    gap = (both["C"] - both["A"]).abs()
    parity_ok = bool(gap.median() <= PARITY_TOL) if coverage["C"] >= MIN_COVERAGE else None
    return {"n": len(df), "n_eff_approx": len(df) / H, "t_first": str(df.index[0]),
            "t_last": str(df.index[-1]), "coverage": coverage,
            "controls": controls, "controls_ok": {k: bool(v) for k, v in ctrl_ok.items()},
            "fits": fits, "p_one_sided": pvals, "holm_pass": res,
            "parity": {"median_abs_dlog": float(gap.median()), "p90_abs_dlog": float(gap.quantile(.9)),
                       "mean_signed_dlog": float((both["C"] - both["A"]).mean()),
                       "n": len(both), "tolerance": PARITY_TOL, "ok": parity_ok},
            "conclusion": consequence(parity_ok, res["B|atm"], res["B|dvol"])}


def main():
    for _s in (sys.stdout, sys.stderr):
        try:
            _s.reconfigure(encoding="utf-8", errors="replace")
        except Exception:
            pass
    ap = argparse.ArgumentParser(description="D1 divergence judge (val 2025 vs live 2026)")
    ap.add_argument("--arm-a", type=Path, default=Path("results/vol_paper/forecasts.parquet"))
    ap.add_argument("--arm-b", type=Path, default=REPLAY / "forecasts_replay_canonical_1h_vols.parquet")
    ap.add_argument("--arm-c", type=Path, default=REPLAY / "forecasts_replay_itransformer.parquet")
    args = ap.parse_args()
    if OUT.exists():
        raise SystemExit(f"D1: {OUT} already exists — the gate is read once")
    df = build_frame({"A": load_arm(args.arm_a), "B": load_arm(args.arm_b), "C": load_arm(args.arm_c)})
    res = judge(df)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=2), encoding="utf-8")

    print(f"\n══════ D1 ══════  n {res['n']} · n_eff≈{res['n_eff_approx']:.0f} · "
          f"coverage {({k: round(v, 4) for k, v in res['coverage'].items()})}")
    for k, r in res["controls"].items():
        print(f"  control {k:5s} b {r[k]['coef']:+.3f}  t {r[k]['t_hac']:+.2f}  R² {r['_r2']:.3f}")
    for n, r in res["fits"].items():
        tag = res["holm_pass"].get(n, "descriptive")
        print(f"  {n:7s} b_x {r['b_x']['coef']:+.3f} (se {r['b_x']['se_hac']:.3f}, t {r['b_x']['t_hac']:+.2f}, "
              f"p {r['b_x']['p_one_sided_gt0']:.4f})  b_k {r['b_k']['coef']:+.3f}  R² {r['_r2']:.3f}  Holm: {tag}")
    p = res["parity"]
    print(f"  parity C vs A: median|Δlog| {p['median_abs_dlog']:.4f} (tol {PARITY_TOL}) "
          f"p90 {p['p90_abs_dlog']:.4f} mean {p['mean_signed_dlog']:+.4f} n {p['n']} ok {p['ok']}")
    print(f"  CONCLUSION: {res['conclusion']}   → {OUT}")


if __name__ == "__main__":
    main()
