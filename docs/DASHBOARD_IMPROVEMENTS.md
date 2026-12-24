🇬🇧 English · [🇮🇹 Italiano](DASHBOARD_IMPROVEMENTS.it.md)

# Dashboard improvements — open proposals

Scope: `scripts/06_dashboard.py`, the Deribit risk terminal with four tabs (Surface, Chain, Risk & Greeks, Trades). It uses no GPU and is separate from the forecasting models by design. The items below are proposals, none implemented: they only read data already on disk and are not pre-registrations.

⚠ **Two constraints.** Data from 2026-10-22 on are a reserved sample: no view may compute statistics on them. The collectors stop with the VPS in mid-January 2027: from then on every panel shows a closed series.

| # | Proposal | Effort |
|---|---|---|
| D1 | **Variance risk premium**: `iv_30h` against the realized volatility of the next 30 hours, with the paper trades overlaid (entry, edge, outcome) | M |
| D2 | **Trades, from list to analysis**: cumulative BTC equity curve; edge at entry against realized PnL; per-trade attribution (Δ, Γ, ν, Θ, residual) from the parquet written by `scripts/vol/pnl_attribution.py` | M |
| D3 | **Realized spreads** from `data/deribit_trades/`: distribution of \|price − mark\| by moneyness, tenor and hour of the day | M |
| D4 | **Data and position state**: age of the canonical parquets and of the last pull; for the open position, time to expiry and pin distance \|S−K\|/S | S |
| D5 | **Venue delta against local delta** on the ATM straddle (`atm_greeks.parquet` against `bs_greeks`), to check the delta convention by eye | S |
| D6 | **Fitted smile** (SVI or SABR), display only. The other part of D6, a single instrument parser, was done on 2026-09-17 | S |

## Discarded, with the reason

- **Connecting the forecasting models to the dashboard.** The separation avoids GPU contention and any risk of contaminating the production path.
- **Dupire, Variance-Gamma or mixed models for local greeks.** With four short expiries and illiquid wings the second derivatives are unstable, and the delta would differ from the venue's, the only one used for decisions.
- **WebSocket instead of REST polling.** More complexity with no benefit at the current cadence.
