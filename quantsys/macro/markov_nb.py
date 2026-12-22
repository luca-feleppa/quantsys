# Compiled EM for the univariate Markov-switching model of RegimeMarkovSwitching (switching
# mean and variance). Same likelihood as statsmodels MarkovRegression, hundreds of times
# faster. Opt-in through fit_backend="numba": estimates agree closely but not bit by bit, so
# regime files produced by the two backends must not be joined.
import math

import numpy as np
from numba import njit, prange

MIN_VAR = 1e-3                                                         # smallest state variance, as a share of the total


# trans[i, j] = P(S_t = i | S_{t-1} = j), as in statsmodels. In place; returns (llf, iterations).
@njit(cache=True, nogil=True)
def _em(x, P, mu, var, max_iter, tol, a):
    n, k = len(x), len(mu)
    E, c = np.empty((n, k)), np.empty(n)
    b, w, nb, pi, q = np.ones(k), np.empty(k), np.empty(k), np.empty(k), np.empty(k)
    old, ll = -np.inf, -np.inf
    for it in range(max_iter + 1):
        pi[:] = 1.0 / k                                                # stationary distribution
        for _ in range(5000):
            gap = 0.0
            for i in range(k):
                q[i] = 0.0
                for j in range(k):
                    q[i] += P[i, j] * pi[j]
                gap = max(gap, abs(q[i] - pi[i]))
            pi[:] = q
            if gap < 1e-14:
                break
        ll = 0.0
        for t in range(n):
            best = -np.inf
            for i in range(k):
                w[i] = -0.5 * (math.log(2 * math.pi * var[i]) + (x[t] - mu[i]) ** 2 / var[i])
                best = max(best, w[i])
            tot = 0.0
            for i in range(k):
                E[t, i] = math.exp(w[i] - best)
                s = pi[i]
                if t:
                    s = 0.0
                    for j in range(k):
                        s += P[i, j] * a[t - 1, j]
                a[t, i] = E[t, i] * s + 1e-300
                tot += a[t, i]
            c[t] = tot
            for i in range(k):
                a[t, i] /= tot
            ll += best + math.log(tot)
        if it == max_iter or abs(ll - old) < tol:
            return ll, it
        old = ll
        xi, g, sx, sxx = np.zeros((k, k)), np.zeros(k), np.zeros(k), np.zeros(k)
        b[:] = 1.0
        for t in range(n - 1, -1, -1):
            for i in range(k):
                p = a[t, i] * b[i]
                g[i] += p
                sx[i] += p * x[t]
                sxx[i] += p * x[t] * x[t]
            if t:
                for i in range(k):
                    w[i] = E[t, i] * b[i] / c[t]
                for j in range(k):
                    nb[j] = 0.0
                    for i in range(k):
                        z = P[i, j] * w[i]
                        xi[i, j] += a[t - 1, j] * z
                        nb[j] += z
                b[:] = nb
        for j in range(k):
            s = xi[:, j].sum() + 1e-300
            for i in range(k):
                P[i, j] = xi[i, j] / s
            mu[j] = sx[j] / (g[j] + 1e-300)
            var[j] = max(sxx[j] / (g[j] + 1e-300) - mu[j] ** 2, 1e-8)
    return ll, max_iter


@njit(parallel=True, cache=True)
def _multistart(x, P, mu, var, max_iter, tol):
    s, n, k = len(P), len(x), mu.shape[1]
    ll, it = np.empty(s), np.empty(s, np.int64)
    for r in prange(s):
        ll[r], it[r] = _em(x, P[r], mu[r], var[r], max_iter, tol, np.empty((n, k)))
    return ll, it


# Best of 8 x `restarts` starts, half separated by level and half by variance: with level starts
# only, EM can stop in a poor local optimum. A state that collapses on repeated values (the
# inputs are clipped) has unbounded likelihood and is discarded. States are returned in order of variance, so a
# label keeps its meaning from one refit to the next.
def fit(x: np.ndarray, k: int, restarts: int = 5, seed: int = 42, max_iter: int = 2000, tol: float = 1e-6) -> dict:
    x, g, n = np.ascontiguousarray(x, dtype=np.float64), np.random.default_rng(seed), 8 * restarts
    grid = (np.arange(k) + 0.5) / k
    mu = np.quantile(x, np.clip(grid + g.uniform(-0.4 / k, 0.4 / k, (n, k)), 0.01, 0.99))
    var = np.full((n, k), x.var() / 2)
    half = n // 2
    mu[half:] = np.median(x) + g.normal(0, 0.1, (n - half, k)) * x.std()
    var[half:] = np.quantile((x - np.median(x)) ** 2, np.clip(grid + g.uniform(-0.4 / k, 0.4 / k, (n - half, k)), 0.05, 0.99)) + 1e-6
    stay = g.uniform(0.6, 0.99, n)
    P = np.stack([np.full((k, k), (1 - s) / (k - 1)) + np.eye(k) * (s - (1 - s) / (k - 1)) for s in stay])
    ll, it = _multistart(x, P, mu, var, max_iter, tol)
    sound = var.min(1) >= MIN_VAR * x.var()
    b = int(np.argmax(np.where(sound, ll, -np.inf) if sound.any() else ll))
    o = np.argsort(var[b])
    p, m, v, a = P[b][np.ix_(o, o)].copy(), mu[b][o].copy(), var[b][o].copy(), np.empty((len(x), k))
    _em(x, p, m, v, 0, 0.0, a)                                         # filter only, at the final parameters
    return {"trans": p, "means": m, "variances": np.maximum(v, 1e-10), "llf": float(ll[b]), "filtered": a, "iterations": int(it[b])}
