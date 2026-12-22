# DIR1 models (pre-reg 2026-12-22). Scores have one column per horizon, in units of the
# vol-scaled target. Early stopping only on the holdout, then a refit on fit+holdout with
# the epochs (or iterations) found there. `Xh` holds the inputs of the first step, `Xo` those
# of the refit: they differ only in the supervised PCA factors, which see fitted rows only.
import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

SEEDS, SEQ, KEEP_EVERY, CLIP = (42, 43, 44, 45, 46), 240, 5, 5.0
BATCH, LR, WD, MAX_EPOCHS, PATIENCE = 1024, 5e-4, 1e-2, 30, 5
LSTM_STEPS, COST = 96, 10e-4


# M2. The input filter is a bank of causal exponential averages whose half-lives are learned.
class FilterBankGRU(nn.Module):
    def __init__(self, n_ch, n_ctx, n_filt=8, hid=64):
        super().__init__()
        self.log_hl = nn.Parameter(torch.linspace(np.log(2.0), np.log(60.0), n_filt).repeat(n_ch, 1))
        at = torch.arange(KEEP_EVERY - 1, SEQ, KEEP_EVERY)
        age = (at[:, None] - torch.arange(SEQ)).float()                # [kept steps, SEQ], negative = future
        self.register_buffer("at", at)
        self.register_buffer("age", age.clamp(min=0))
        self.register_buffer("past", (age >= 0).float())
        self.inp = nn.Sequential(nn.Linear(n_ch * (n_filt + 1), 48), nn.LayerNorm(48), nn.GELU())
        self.gru = nn.GRU(48, hid, batch_first=True)
        self.drop = nn.Dropout(0.3)
        self.film = nn.Sequential(nn.Linear(n_ctx, 32), nn.GELU(), nn.Dropout(0.3), nn.Linear(32, 2 * hid))
        self.head = nn.Sequential(nn.Linear(hid, 64), nn.GELU(), nn.Dropout(0.3), nn.Linear(64, 6))

    def details(self, x):                                              # x [B, SEQ, C] -> x minus each average
        w = torch.exp(-self.age * np.log(2.0) / self.log_hl.exp()[..., None, None]) * self.past
        w = w / w.sum(-1, keepdim=True)                                # [C, filters, kept, SEQ]
        ema = torch.einsum("btc,cfpt->bpcf", x, w)
        now = x[:, self.at][..., None]
        return torch.cat([now - ema, now], -1).flatten(2)

    def forward(self, x, ctx):
        h, _ = self.gru(self.inp(self.details(x)))
        g, b = self.film(ctx).chunk(2, -1)
        out = self.head(self.drop(h[:, -1]) * (1 + g) + b)
        return out[:, :3], out[:, 3:].clamp(-5, 5)


# M3. Learns the position: a softmax gate selects variables, an LSTM reads one day of ticks.
class PolicyLSTM(nn.Module):
    def __init__(self, n_ctx, ch=16, hid=48):
        super().__init__()
        self.gate = nn.Sequential(nn.Linear(n_ctx, 32), nn.GELU(), nn.Dropout(0.3), nn.Linear(32, n_ctx))
        self.emb = nn.Linear(n_ctx, ch)
        self.lstm = nn.LSTM(ch, hid, batch_first=True)
        self.head = nn.Sequential(nn.LayerNorm(hid), nn.Dropout(0.3), nn.Linear(hid, 32), nn.GELU(), nn.Linear(32, 3))

    def forward(self, x):                                              # x [B, LSTM_STEPS, F]
        g = torch.softmax(self.gate(x[:, -1]), -1)[:, None] * x.shape[-1]
        h, _ = self.lstm(self.emb(x * g))
        return torch.tanh(self.head(h[:, -1]))


# Minute channels on the device; windows are gathered by index, never stored.
class Tape:
    def __init__(self, minute: torch.Tensor, end, X, y, sig, dev):
        t = lambda a, k=np.float32: torch.from_numpy(np.ascontiguousarray(a, dtype=k)).to(dev)  # noqa: E731
        self.m, self.end, self.X, self.dev = minute, t(end, np.int64), t(X), dev
        self.y, self.cost = t(np.nan_to_num(y).clip(-CLIP, CLIP)), t(COST / sig)
        self.off, self.lag = torch.arange(-SEQ + 1, 1, device=dev), torch.arange(-LSTM_STEPS + 1, 1, device=dev)

    def gru(self, j):
        return self.m[self.end[j][:, None] + self.off], self.X[j]

    def lstm(self, j):
        return (self.X[(j[:, None] + self.lag).clamp(min=0)],)


def loss_m2(out, y, cost):
    mu, lv = out
    return F.huber_loss(mu, y) + 0.2 * (y ** 2 * torch.exp(-lv) + lv).mean()


# Negative net Sharpe of the batch: each position is opened and closed, so it pays the cost once.
def loss_m3(pos, y, cost):
    pnl = pos * y - cost * pos.abs()
    return -(pnl.mean(0) / (pnl.std(0) + 1e-3)).mean()


NETS = {"M2": (lambda t: FilterBankGRU(t.m.shape[1], t.X.shape[1]), "gru", loss_m2),
        "M3": (lambda t: PolicyLSTM(t.X.shape[1]), "lstm", loss_m3)}


def _score(net, get, rows, dev):
    net.eval()
    with torch.inference_mode():
        out = [net(*get(j)) for j in torch.as_tensor(rows, device=dev).split(4096)]
    return torch.cat([o[0] if isinstance(o, tuple) else o for o in out])


def _run(name, tape, rows, seed, epochs, hold=None):
    make, kind, loss_fn = NETS[name]
    torch.manual_seed(seed)
    net, get = make(tape).to(tape.dev), getattr(tape, kind)
    opt = torch.optim.AdamW(net.parameters(), lr=LR, weight_decay=WD, fused=tape.dev.type == "cuda")
    rows, best, best_ep, state = torch.as_tensor(rows, device=tape.dev), np.inf, 0, None
    for ep in range(1, epochs + 1):
        net.train()
        for j in rows[torch.randperm(len(rows), device=tape.dev)].split(BATCH)[:max(len(rows) // BATCH, 1)]:
            loss = loss_fn(net(*get(j)), tape.y[j], tape.cost[j])
            opt.zero_grad(set_to_none=True)
            loss.backward()
            nn.utils.clip_grad_norm_(net.parameters(), 1.0)
            opt.step()
        if hold is None:
            continue
        net.eval()
        with torch.inference_mode():
            parts = [(float(loss_fn(net(*get(j)), tape.y[j], tape.cost[j])), len(j)) for j in torch.as_tensor(hold, device=tape.dev).split(4096)]
        v = sum(a * b for a, b in parts) / sum(b for _, b in parts)
        if v < best:
            best, best_ep, state = v, ep, {k: p.detach().clone() for k, p in net.state_dict().items()}
        elif ep - best_ep >= PATIENCE:
            break
    if state is not None:
        net.load_state_dict(state)
    return net, get, best_ep


# Mean over seeds: scores of the holdout (early-stopped nets) and of `rows_out` (refitted nets).
def fit_net(name, tape_h, tape_o, fit, hold, rows_out, seeds=SEEDS):
    hs, os_, eps = [], [], []
    for s in seeds:
        net, get, ep = _run(name, tape_h, fit, s, MAX_EPOCHS, hold)
        hs.append(_score(net, get, hold, tape_h.dev))
        net, get, _ = _run(name, tape_o, np.concatenate([fit, hold]), s, ep)
        os_.append(_score(net, get, rows_out, tape_o.dev))
        eps.append(ep)
    return torch.stack(hs).mean(0).cpu().numpy().astype(float), torch.stack(os_).mean(0).cpu().numpy().astype(float), eps


# M1: one boosting model per horizon.
def fit_gbm(Xh, Xo, y, fit, hold, rows_out, max_iter=400, leaf=2000):
    from sklearn.ensemble import HistGradientBoostingRegressor         # noqa: PLC0415
    kw = dict(learning_rate=0.02, max_leaf_nodes=31, min_samples_leaf=leaf, l2_regularization=10.0, max_features=0.5,
              early_stopping=False, random_state=42)
    h_out, r_out, its, both = [], [], [], np.concatenate([fit, hold])
    for k in range(y.shape[1]):
        yy = np.nan_to_num(y[:, k]).clip(-CLIP, CLIP)
        staged = list(HistGradientBoostingRegressor(max_iter=max_iter, **kw).fit(Xh[fit], yy[fit]).staged_predict(Xh[hold]))
        it = int(np.argmin([((p - yy[hold]) ** 2).mean() for p in staged])) + 1
        h_out.append(staged[it - 1])
        r_out.append(HistGradientBoostingRegressor(max_iter=it, **kw).fit(Xo[both], yy[both]).predict(Xo[rows_out]))
        its.append(it)
    return np.stack(h_out, 1), np.stack(r_out, 1), its


# Ridge with the penalty chosen on the holdout; reference and denoiser comparison.
def fit_ridge(X, y, fit, hold, rows_out):
    out, both, eye = [], np.concatenate([fit, hold]), np.eye(X.shape[1])
    for k in range(y.shape[1]):
        yy = np.nan_to_num(y[:, k]).clip(-CLIP, CLIP)
        G, g = X[fit].T @ X[fit], X[fit].T @ yy[fit]
        lam = min(np.logspace(1, 6, 11), key=lambda a: ((yy[hold] - X[hold] @ np.linalg.solve(G + a * eye, g)) ** 2).mean())
        out.append(X[rows_out] @ np.linalg.solve(X[both].T @ X[both] + lam * eye, X[both].T @ yy[both]))
    return np.stack(out, 1)


# Scaled PCA (supervised): lags are weighted by their own slope on the target, then PCA.
def scaled_pca(L, y, fit, k=3):
    yy = np.nan_to_num(y).clip(-CLIP, CLIP)
    m, s = L[fit].mean(0), L[fit].std(0) + 1e-9
    Z = (L - m) / s
    g = Z[fit].T @ (yy[fit] - yy[fit].mean()) / len(fit)
    _, _, Vt = np.linalg.svd(np.cov((Z[fit] * g).T))
    f = (Z * g) @ Vt[:k].T
    return f / (f[fit].std(0) + 1e-12)
