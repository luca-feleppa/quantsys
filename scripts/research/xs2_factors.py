# STRAT2 JUDGE (pre-reg 2026-12-22): five fixed weekly rules on USDT perpetuals.
# Universe, point in time: 40 largest by 30-day median quote volume among contracts with
# at least 90 days of history; delisted contracts stay in until their last bar.
#   X1 carry      long the lowest-funding quintile (7d), short the highest
#   X2 momentum   long the best 28d return quintile, short the worst
#   X3 trend      each coin long or short by the sign of its own 28d return
#   X4 low vol    long the least volatile quintile (30d), short the most volatile
#   X5 blend      equal-weight average of X1-X4
# Weights are inverse to 30d volatility, gross exposure 1, decided on the Sunday close
# and earning from Monday. Costs 10 bps per unit of turnover; funding is real.
# Statistic: alpha against the equal-weight universe return, HAC lag 10, one-sided.
# PASS: Holm (m = 5) on 2021-01 -> 2026-10-21 AND alpha > 0 with t >= 1 from 2025-01.
# Nothing is tuned; the report is written once.
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

N_UNIV, MIN_HISTORY, VOL_D, MOM_D, FUND_D, QUINT = 40, 90, 30, 28, 7, 0.2
COST, HAC, ALPHA, LATE_T = 0.0010, 10, 0.05, 1.0
FULL, LATE = ("2021-01-01", "2026-10-21"), ("2025-01-01", "2026-10-21")
RULES = ["X1_carry", "X2_momentum", "X3_trend", "X4_lowvol", "X5_blend"]
DATA, OUT = Path("data/xs2"), Path("results/vols/strat2.json")


def panel(k):
    ix = pd.date_range(k["day"].min(), k["day"].max(), freq="D")
    return tuple(k.pivot_table(index="day", columns="symbol", values=v).reindex(ix) for v in ("close", "quote"))


def members(c, q):
    liq = q.rolling(30, min_periods=30).median().where(c.notna() & (c.notna().cumsum() >= MIN_HISTORY))
    return liq.rank(axis=1, ascending=False) <= N_UNIV


# Signed weights: quintile legs at 0.5 gross each, inverse-volatility inside a leg.
def legs(score, vol, m):
    r = score.where(m & vol.notna()).rank(axis=1, pct=True)
    iv = 1 / vol
    hi, lo = iv.where(r > 1 - QUINT), iv.where(r <= QUINT)
    return (0.5 * hi.div(hi.sum(axis=1), axis=0)).fillna(0) - (0.5 * lo.div(lo.sum(axis=1), axis=0)).fillna(0)


def weights(c, q, f):
    r = c.pct_change(fill_method=None)
    vol, m = r.rolling(VOL_D, min_periods=VOL_D).std(), members(c, q)
    mom = c / c.shift(MOM_D) - 1
    sgn = (np.sign(mom) / vol).where(m)
    w = {"X1_carry": legs(-f.rolling(FUND_D, min_periods=FUND_D).mean(), vol, m), "X2_momentum": legs(mom, vol, m),
         "X3_trend": sgn.div(sgn.abs().sum(axis=1), axis=0).fillna(0), "X4_lowvol": legs(-vol, vol, m)}
    sunday = c.index.dayofweek == 6
    # hold the Sunday weights from Monday; a contract that stops trading leaves at its last bar.
    return {k: v[sunday].reindex(c.index).ffill().shift(1).fillna(0).where(c.notna(), 0) for k, v in w.items()}, m


# Fixed weights through the week mean a daily rebalance: the drift it undoes is paid too.
def turnover(v, r):
    grown = v * (1 + r)
    return (v - grown.div(1 + (v * r).sum(axis=1), axis=0).shift(1).fillna(0)).abs().sum(axis=1)


def returns(c, q, f):
    r = c.pct_change(fill_method=None).fillna(0)
    w, m = weights(c, q, f)
    out = pd.DataFrame({k: (v * (r - f.fillna(0))).sum(axis=1) - COST * turnover(v, r) for k, v in w.items()})
    out["X5_blend"] = out[RULES[:4]].mean(axis=1)
    out["mkt"] = r.where(m.shift(1, fill_value=False)).mean(axis=1)
    return out


def alpha(x, win):
    import statsmodels.api as sm                                  # noqa: PLC0415
    from scipy import stats                                       # noqa: PLC0415
    e = x[win[0]:win[1]].dropna()
    g = sm.OLS(e.iloc[:, 0].values, sm.add_constant(e["mkt"].values)).fit(cov_type="HAC", cov_kwds={"maxlags": HAC})
    s = e.iloc[:, 0]
    eq = (1 + s).cumprod()
    return {"n": len(e), "alpha_year": float(g.params[0] * 365), "beta": float(g.params[1]), "t": float(g.tvalues[0]),
            "p": float(stats.norm.sf(g.tvalues[0])), "sharpe": float(s.mean() / s.std() * 365 ** .5),
            "max_drawdown": float((eq / eq.cummax() - 1).min())}


def holm(p):
    out, alive = {}, True
    for i, k in enumerate(sorted(p, key=p.get)):
        alive = alive and p[k] <= ALPHA / (len(p) - i)
        out[k] = bool(alive)
    return out


def main():
    if OUT.exists():
        raise SystemExit(f"{OUT} already exists: the gate is read once")
    c, q = panel(pd.read_parquet(DATA / "klines.parquet"))
    f = pd.read_parquet(DATA / "funding.parquet").pivot_table(index="day", columns="symbol", values="rate")
    x = returns(c, q, f.reindex(index=c.index, columns=c.columns))
    full, late = ({k: alpha(x[[k, "mkt"]], w) for k in RULES} for w in (FULL, LATE))
    h = holm({k: full[k]["p"] for k in RULES})
    res = {"pass": {k: bool(h[k] and late[k]["alpha_year"] > 0 and late[k]["t"] >= LATE_T) for k in RULES},
           "holm": h, "full": full, "late": late,
           "by_year": {str(y): (g[RULES].mean() * 365).round(4).to_dict() for y, g in x[FULL[0]:FULL[1]].groupby(x[FULL[0]:FULL[1]].index.year)}}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    for _s in (sys.stdout, sys.stderr):
        _s.reconfigure(encoding="utf-8", errors="replace")
    main()
