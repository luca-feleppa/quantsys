# PHASE1: positions learned by gradient on the net Sharpe ratio, costs inside the loss. All seeds train together.
#   mlp   free network on all measures
#   mix   phase probability p; position = p * trend expert - (1 - p) * range expert; each expert reads only past moves
#   flat  the same with one constant p: what the mixture is worth without recognising a phase
import numpy as np
import torch
import torch.nn.functional as F
from torch import nn


class Policy(nn.Module):
    def __init__(self, kind: str, n_feat: int, sig: list, seeds: int, hidden: int = 32, drop: float = .3):
        super().__init__()
        self.kind, self.sig, self.drop = kind, sig, drop                # sig: columns holding the signed past move
        init = lambda a, b: nn.Parameter(torch.randn(seeds, a, b) / a ** .5)  # noqa: E731
        self.w1, self.w2 = init(n_feat, hidden), init(hidden, 1)
        self.b1, self.b2 = nn.Parameter(torch.zeros(seeds, 1, hidden)), nn.Parameter(torch.zeros(seeds, 1, 1))
        self.wt, self.wr = (nn.Parameter(torch.zeros(seeds, 1, len(sig))) for _ in range(2))
        self.lt, self.lr = nn.Parameter(torch.full((seeds, 1), -1.)), nn.Parameter(torch.zeros(seeds, 1))

    def forward(self, x):
        """x [seeds, n, features] -> position [seeds, n]"""
        h = F.silu(torch.bmm(F.dropout(x, self.drop / 3, self.training), self.w1) + self.b1)
        z = (torch.bmm(F.dropout(h, self.drop, self.training), self.w2) + self.b2)[..., 0]
        if self.kind == "mlp":
            return torch.tanh(z)
        s, p = x[..., self.sig], torch.sigmoid(z if self.kind == "mix" else 10 * self.b2[..., 0])                   # x10: one constant must be able to reach 0 or 1
        dead = lambda v, w: torch.sign(v) * torch.relu(v.abs() - F.softplus(w))  # noqa: E731
        t, r = ((s * w.softmax(-1)).sum(-1) for w in (self.wt, self.wr))
        return p * torch.tanh(2 * dead(t, self.lt)) - (1 - p) * torch.tanh(2 * dead(r, self.lr))


def net_returns(w, ret, live, cost):
    """w [..., time, asset] in units of capital, decided before ret. Mean over the assets quoted at each step."""
    turn = torch.cat([w[..., :1, :].abs(), (w[..., 1:, :] - w[..., :-1, :]).abs()], -2)
    return ((w * ret - cost * turn) * live).sum(-1) / live.sum(-1).clamp(min=1)


def _apply(m, X):
    """X [seeds or 1, time, asset, features] -> [seeds, time, asset]"""
    e = m.w1.shape[0]
    x = X.expand(e, *X.shape[1:])
    return m(x.reshape(e, -1, x.shape[-1])).reshape(e, *x.shape[1:3])


def fit(kind, X, size, ret, live, sig, cost, valid, seeds=5, steps=240, lr=3e-3, block=256, batch=4, wd=1e-2, seed=0):
    """Each seed keeps its best step on the last `valid` steps of the training sample; nothing later is ever seen."""
    torch.manual_seed(seed)
    m = Policy(kind, X.shape[-1], sig, seeds).to(X.device)
    opt = torch.optim.AdamW(m.parameters(), lr=lr, weight_decay=wd)
    n, best = len(X) - valid, torch.full((seeds,), -1e9, device=X.device)
    state = {a: b.detach().clone() for a, b in m.state_dict().items()}
    g = torch.Generator().manual_seed(seed)
    for k in range(steps):
        m.train()
        i = torch.randint(0, n - block, (seeds, batch, 1), generator=g) + torch.arange(block)
        i = i.reshape(seeds, -1).to(X.device)                           # blocks one after the other; the joint is charged as a trade
        w = m(X[i].reshape(seeds, -1, X.shape[-1])).reshape(seeds, i.shape[1], -1) * size[i]
        r = net_returns(w, ret[i], live[i], cost)
        loss = -(r.mean(1) / (r.std(1) + 1e-6)).sum()
        opt.zero_grad()
        loss.backward()
        nn.utils.clip_grad_norm_(m.parameters(), seeds ** .5)
        opt.step()
        if k % 20 == 19:
            m.eval()
            with torch.no_grad():
                v = net_returns(_apply(m, X[None, n:]) * size[n:], ret[n:], live[n:], cost)
                s = v.mean(1) / (v.std(1) + 1e-9)
                up = s > best
                best = torch.where(up, s, best)
                for a, b in m.state_dict().items():
                    state[a][up] = b[up]
    m.load_state_dict(state)
    return m.eval()


def predict(m, X):
    with torch.no_grad():
        return _apply(m, X[None]).mean(0)


def scale(X: np.ndarray, n: int):
    """Robust scaling from the first n steps only; missing values become the median."""
    flat = X[:n].reshape(-1, X.shape[-1])
    c = np.nanmedian(flat, 0)
    q = np.nanpercentile(flat, [25, 75], axis=0)
    return np.nan_to_num(np.clip((X - c) / np.where(q[1] > q[0], q[1] - q[0], 1), -4, 4)).astype(np.float32)
