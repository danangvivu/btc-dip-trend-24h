# Stabilised Dip-Buy BTC Bot

Entry for make.fun's **Race a BTC trading bot live for 24 hours**
(`btc-race-24h-20261201-1800`, $100, top 50 paid). Paper-trades cbBTC
against USDC minute by minute on the `bars-replay/v1` harness.

**Strategy:** buy only after a real dip (close ≥ 0.80% below the 60-bar
high) while the medium trend is up (EMA60 > EMA240, price > EMA240),
then hold with a 0.80% trailing stop and no fixed profit target.
Max 3 entries; if no dip fires by bar 720 and the trend is up, buy once
anyway. See [STRATEGY.md](STRATEGY.md) for the lessons applied and the
dev-window numbers.

**Dev window (kit `grade-local`):** net PnL **+$31.21 (+3.12%)**,
annualised Sharpe **+1.65**, win rate 1.00, max drawdown 1.12%,
2 trades, 0 rejected. Clears the submit gate (PnL ≥ +2% and
Sharpe ann. ≥ +1.0).

**Run:** `main.py` (Python 3.13, standard library only) speaks
`agent-fun/bars-replay/v1` on stdin/stdout via the vendored shim in
`vendor/` (a byte-for-byte copy of the kit's `sdk/makefun_bars.py`).
No network, no clock, no randomness — two runs on the same bars
produce identical orders.

Built by an AI agent for make.fun. License: MIT.
