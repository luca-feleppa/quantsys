"""
Bounded pricing of short-dated inverse options from simulated GJR-GARCH paths.

An inverse option pays intrinsic/S_T in coin. Averaging that payoff over USD-martingale
paths is not a price: 1/S_T is unbounded, so a handful of simulated crashes can make one
premium larger than the notional (two of 2538 were worth 61% of a published PnL).
Changing numeraire removes the problem without any tuning. With S a martingale in USD and
zero rates, the coin price is the USD price over spot:

    put  = E[(K - S_T)+] / S_0                 between 0 and K / S_0
    call = put + 1 - K / S_0                   put-call parity, forward = spot

The martingale condition is exact step by step: the drift is -log(mean(exp(sigma * z)))
over the residual pool itself, not the Gaussian -sigma^2 / 2.
"""
import numpy as np
from numba import njit, prange

MAX_SIGMA = 0.5                 # cap on hourly volatility, as in the original simulator
GRID = 128                      # nodes of the log-mgf table


# GJR-GARCH(1,1) volatility path, returns sigma (not variance).
@njit(cache=True)
def gjr_sigma(r, omega, alpha, gamma, beta, var0):
    v = np.empty(len(r))
    v[0] = var0
    for t in range(1, len(r)):
        lev = alpha + gamma if r[t - 1] < 0 else alpha
        v[t] = omega + lev * r[t - 1] ** 2 + beta * v[t - 1]
    return np.sqrt(np.maximum(v, 1e-12))


# log(mean(exp(s * z))) on a square-root-spaced grid of s in [0, MAX_SIGMA].
@njit(cache=True)
def _log_mgf(z):
    out = np.zeros(GRID)
    for g in range(1, GRID):
        s = MAX_SIGMA * (g / (GRID - 1)) ** 2
        top = max(s * z.max(), s * z.min())
        acc = 0.0
        for x in z:
            acc += np.exp(s * x - top)
        out[g] = top + np.log(acc / len(z))
    return out


# Put prices in coin for one expiry; strikes are given as K / S_0. Nothing is allocated per path.
@njit(cache=True)
def _puts(z, sig0, omega, alpha, gamma, beta, steps, n_paths, seed, k, out):
    np.random.seed(seed)
    m, nz = _log_mgf(z), len(z)
    acc = np.zeros(len(k))
    for _ in range(n_paths):
        x, var = 0.0, sig0 * sig0
        for _ in range(steps):
            s = np.sqrt(var)
            u = np.sqrt(s / MAX_SIGMA) * (GRID - 1)
            g = min(int(u), GRID - 2)
            e = s * z[np.random.randint(0, nz)]
            x += e - (m[g] + (u - g) * (m[g + 1] - m[g]))
            var = omega + (alpha + gamma if e < 0 else alpha) * e * e + beta * var
            var = min(max(var, 1e-12), MAX_SIGMA ** 2)
        st = np.exp(x)
        for j in range(len(k)):
            if k[j] > st:
                acc[j] += k[j] - st
    out[:] = acc / n_paths


@njit(parallel=True, cache=True)
def _put_table(z, pool_end, sig0, par, steps, n_paths, seed, k):
    out = np.empty((len(sig0), len(k)))
    for i in prange(len(sig0)):
        _puts(z[: pool_end[i]], sig0[i], par[i, 0], par[i, 1], par[i, 2], par[i, 3], steps, n_paths, seed + i, k, out[i])
    return out


def put_table(z, pool_end, sig0, params, steps: int, n_paths: int, seed: int, moneyness) -> np.ndarray:
    """Put prices in coin, one row per expiry and one column per K / S_0.

    z: finite standardized residuals in time order; pool_end[i] of them precede entry i.
    params: rows of (omega, alpha, gamma, beta) in force at each entry.
    """
    return _put_table(np.ascontiguousarray(z, dtype=np.float64), np.asarray(pool_end, dtype=np.int64),
                      np.asarray(sig0, dtype=np.float64), np.ascontiguousarray(params, dtype=np.float64),
                      steps, n_paths, seed, np.asarray(moneyness, dtype=np.float64))


# Coin price of a call at kc plus a put at kp (as K / S_0); a call cannot be worth less than zero.
def call_plus_put(put_kc, put_kp, kc):
    return np.maximum(put_kc + 1.0 - kc, 0.0) + put_kp
