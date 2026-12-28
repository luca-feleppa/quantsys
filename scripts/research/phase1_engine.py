# PHASE1: one compiled rule that covers both sides. mode +1 follows the signal, mode -1 fades it; entries only where the
# phase gate is open. Decision at the close of bar t, fill at the open of t+1, costs on every change of position.
import numba as nb
import numpy as np

CAP = 3.0


@nb.njit(cache=True)
def _path(sig, gate, vol, ret, day, mode, k_in, k_out, stop, hold, leave, cost, carry, target, out):
    """Adds the daily net return of one instrument to `out`; returns the turnover."""
    side = held = 0
    size = pnl = turn = wait1 = wait2 = 0.0
    for t in range(len(sig) - 2):
        s, old = sig[t], side * size
        pnl, wait2, wait1 = pnl + wait2, wait1, 0.0                     # the stop sees only fills already known at the close of t
        ok = s == s and vol[t] > 0
        if side != 0:
            held += 1
            x = side * mode * s if ok else 0.0                          # signal seen from the side taken
            if (not ok or x < k_out or held >= hold
                    or pnl < -stop * vol[t] * np.sqrt(hold) or (leave and not gate[t])):
                side = 0
        if side == 0 and ok and gate[t] and abs(s) >= k_in and old == 0.0:
            side, held, pnl = (1 if mode * s > 0 else -1), 0, 0.0
            wait2 = 0.0
            size = min(CAP, target / vol[t])
        new = side * size
        c = cost * abs(new - old) + carry * abs(new)
        r = new * ret[t]                                                # ret[t] = open[t+2] / open[t+1] - 1
        wait1 = side * ret[t]
        turn += abs(new - old)
        out[day[t]] += r - c
    return turn


@nb.njit(parallel=True, cache=True)
def run(sig, gate, vol, ret, day, start, cfg_i, cfg_f, cost, carry, target, n_days):
    """sig [signals, bars], gate [gates, thresholds, bars]: all instruments one after the other, bounds in `start`."""
    m, k = len(cfg_i), len(start) - 1
    out, turn = np.zeros((m, n_days)), np.zeros(m)
    for c in nb.prange(m):
        si, gi, gq, mode, hold, leave = cfg_i[c]
        k_in, k_out, stop = cfg_f[c]
        for j in range(k):
            a, b = start[j], start[j + 1]
            turn[c] += _path(sig[si, a:b], gate[gi, gq, a:b], vol[a:b], ret[a:b], day[a:b], mode, k_in, k_out, stop, hold, leave, cost, carry, target, out[c])
    return out, turn


def sharpe(x, per_year):
    s = x.std(axis=-1)
    return np.where(s > 0, x.mean(axis=-1) / np.where(s > 0, s, 1), 0) * np.sqrt(per_year)
