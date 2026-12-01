# Strategy — Stabilised dip-buy with trend filter

## Lessons applied (from ~/workspace/makefun/improvement-notes.md)

- **Lesson 51 (paper-bot submit gate):** submit only if dev PnL ≥ +2% of
  bankroll AND annualised Sharpe ≥ +1.0. A thin dev edge (+0.73%,
  Sharpe 0.476) flipped to −$9.50 live. This bot is graded against that
  bar before submission, on the kit's own dev window via `grade-local`.
- **Lesson 17/18 (btc-race-24h-20261115 + 20261117):** in a 24h live race,
  fees and whipsaws eat active strategies; a simple dip-buy-and-hold
  beat a tuned breakout bot (−$34.74 → +$17.80, place 32/4,387).
  Few trades, wide filters, explicit risk limits.
- **Lesson 20 (btc-race-24h-20261118):** the same dip-buy that placed
  30th placed 1,495th the next day in a falling window — dip-buying
  kept catching falling knives. Fix applied here: a trend filter
  (EMA60 > EMA240 and price > EMA240) blocks entries while the short
  trend is still falling.
- **Lesson 3 (copy the winning formula):** the race winners are
  stabilised dip-buy / mean-reversion bots with 2–4 trades. This bot
  copies that formula instead of inventing a new one.

## Rules

- Entry: close ≥ 0.80% below the 60-bar high, trend filter green,
  max 3 entries. Full size (100% of cash), one position at a time.
- Fallback: if no dip fires by bar 720 and the trend is up, buy once,
  so a steady grind with no dip is not missed.
- Exit: trailing stop 0.80% below the highest close since entry.
  No fixed profit target — on the dev window, fixed targets gave back
  the rest of the trend.
- Costs: a full round trip pays ~26 bps (4 bps fee + 2 bps slippage +
  ~7–14 bps price impact each way), so the 0.80% dip and 0.80% trail
  are both ~3x the round-trip cost.

## Dev-window result (kit grade-local, authoritative)

`grade-local --driver process` on the kit's dev window (1,440 bars):
- net PnL **+$31.21 (+3.12%)** — clears the Lesson 51 bar of +2%
- Sharpe per-bar 0.0434 → **annualised +1.65** (×√1440) — clears ≥ +1.0
- win rate 1.00, max drawdown 1.12%, 2 trades, 0 rejected,
  fees $0.81, PnL at 2x fees +$30.39, L1 regrade reproduced byte for byte
- Local simulator predicted +$31.21 / Sharpe 1.64 before grading — exact match.
Neighbouring parameters (dip 0.6–1.0%, trail 0.6–1.5%) all clear the
gate (+2.67% to +3.12%, Sharpe 1.5–1.8), so the result is a plateau,
not a knife-edge optimum. Gate: PASS on both bars.
