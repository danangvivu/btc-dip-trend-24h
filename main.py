"""Stabilised dip-buy bot for make.fun bars-replay/v1 (btc-race-24h-20261201-1800).

Idea, in one sentence: buy cbBTC only after a real dip while the medium
trend is up, then hold with a trailing stop and let the winner run.

Why this shape (lessons from our own past races, see STRATEGY.md):
- A 24h race is won by few, patient trades, not by churning: fees,
  slippage and price impact eat about 26 bps per full round trip, so a
  trade must catch a move clearly bigger than that.
- Dip-buying without a trend filter catches falling knives: in a
  falling window the same dip-buy that won one race lost money the next
  day. So entries require the 60-bar EMA above the 240-bar EMA and the
  price above the 240-bar EMA.
- No profit target: on the dev window the entries that sold at a fixed
  target gave back the rest of the trend. The trailing stop is the only
  exit (plus the harness flattening at the end).

Rules, all deterministic (no clock, no randomness, no network, no files):
- Entry: close at least 0.80% below the highest close of the last 60
  bars, trend filter green, at most 3 entries per window.
- Fallback: if no dip has fired by bar 720 and the trend filter is
  green, buy once anyway, so a steady grind up with no dip is not missed.
- Exit: sell everything when the close falls 0.80% below the highest
  close seen since the entry (trailing stop).
- Size: 100% of cash on every buy; one open position at a time.
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "vendor"))
import makefun_bars

SYMBOL = "CBBTC"
DIP_BPS = 80            # buy when close is 0.80% under the 60-bar high
LOOKBACK_BARS = 60
EMA_FAST_N = 60
EMA_SLOW_N = 240
TRAIL_BPS = 80          # trailing stop: 0.80% under the peak since entry
MAX_ENTRIES = 3
FALLBACK_BAR = 720      # mid-window: buy the uptrend if no dip fired yet
MAX_SLIPPAGE_BPS = 200  # 2%: far above any 1-minute move on the dev window

# Mutable run state, all derived from the bars the harness sends.
_closes = []
_ema_fast = None
_ema_slow = None
_entries = 0
_entry_px = None        # fill price of the open position, in raw price units
_peak = None            # highest close since the entry
_had_position = False


def _ema(prev, price, n):
    k = 2.0 / (n + 1)
    return price * k + prev * (1.0 - k)


def _entry_price(state):
    """Fill price of the open position, from its recorded cost and qty."""
    holding = state.positions.get(SYMBOL)
    if holding is None or holding.qty <= 0:
        return None
    sym = state.symbols[SYMBOL]  # hello["symbols"] is a list; BarsState.symbols is the dict
    quote_scale = state.hello["capital"]["quote_scale"]
    scale = 10 ** (sym["qty_scale"] + sym["price_scale"] - quote_scale)
    return holding.cost * scale / holding.qty


def on_batch(state, batch):
    if state.warming_up:
        return []
    close = state.close(SYMBOL)
    if close is None:
        return []

    global _ema_fast, _ema_slow, _entries, _entry_px, _peak, _had_position
    _closes.append(close)
    if _ema_fast is None:
        _ema_fast = float(close)
        _ema_slow = float(close)
    else:
        _ema_fast = _ema(_ema_fast, close, EMA_FAST_N)
        _ema_slow = _ema(_ema_slow, close, EMA_SLOW_N)

    holding = state.positions.get(SYMBOL)
    has_position = holding is not None and holding.qty > 0

    if has_position:
        if not _had_position:
            # First batch the fill is visible: anchor on the real fill price.
            _entry_px = _entry_price(state)
            _peak = close
        if _entry_px is not None and close > _peak:
            _peak = close
        _had_position = True
        if _peak is not None and close * 10000 <= _peak * (10000 - TRAIL_BPS):
            return [{"side": "sell", "symbol": SYMBOL, "qty": holding.qty,
                     "max_slippage_bps": MAX_SLIPPAGE_BPS}]
        return []

    _had_position = False
    if _entries >= MAX_ENTRIES:
        return []
    if state.seq < EMA_SLOW_N:
        return []
    trend_up = _ema_fast > _ema_slow and close > _ema_slow
    if not trend_up:
        return []
    window = _closes[-LOOKBACK_BARS:]
    dipped = close * 10000 <= max(window) * (10000 - DIP_BPS)
    fallback = _entries == 0 and state.seq >= FALLBACK_BAR
    if dipped or fallback:
        _entries += 1
        _entry_px = None
        _peak = None
        return [{"side": "buy", "symbol": SYMBOL,
                 "notional_quote_units": state.cash,
                 "max_slippage_bps": MAX_SLIPPAGE_BPS}]
    return []


makefun_bars.run(on_batch)
