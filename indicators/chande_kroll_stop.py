"""
Chande Kroll Stop
Tushar Chande & Stanley Kroll

Volatility-based stop that uses highest high/lowest low with ATR offset
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import atr


def chande_kroll_stop(high: pd.Series,
                      low: pd.Series,
                      close: pd.Series,
                      period: int = 10,
                      atr_period: int = 10,
                      multiplier: float = 1.0) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Chande Kroll Stop

    Similar to Chandelier Exit but uses different calculation method.
    Uses highest high/lowest low over period, then subtracts/adds ATR.

    Parameters:
    -----------
    high : pd.Series
        High prices
    low : pd.Series
        Low prices
    close : pd.Series
        Close prices
    period : int
        Period for highest/lowest calculation (default 10)
    atr_period : int
        ATR calculation period (default 10)
    multiplier : float
        ATR multiplier (default 1.0)

    Returns:
    --------
    long_stop : pd.Series
        Long stop loss (below price)
    short_stop : pd.Series
        Short stop loss (above price)
    trend : pd.Series
        Trend direction (1 for up, -1 for down)
    """
    # Calculate ATR
    atr_val = atr(high, low, close, atr_period)

    # Calculate highest high and lowest low
    highest = high.rolling(window=period).max()
    lowest = low.rolling(window=period).min()

    # Calculate stops
    # Long stop: Lowest low + ATR * multiplier
    long_stop = lowest + atr_val * multiplier

    # Short stop: Highest high - ATR * multiplier
    short_stop = highest - atr_val * multiplier

    # Determine trend
    trend = pd.Series(1, index=close.index)
    for i in range(1, len(close)):
        if close.iloc[i] < long_stop.iloc[i]:
            trend.iloc[i] = -1  # Downtrend
        elif close.iloc[i] > short_stop.iloc[i]:
            trend.iloc[i] = 1  # Uptrend
        else:
            trend.iloc[i] = trend.iloc[i-1]  # Continue previous trend

    return long_stop, short_stop, trend


def chande_kroll_stop_signal(close: pd.Series,
                             long_stop: pd.Series,
                             short_stop: pd.Series,
                             trend: pd.Series) -> pd.Series:
    """
    Generate trading signals from Chande Kroll Stop

    Parameters:
    -----------
    close : pd.Series
        Close prices
    long_stop : pd.Series
        Long stop levels
    short_stop : pd.Series
        Short stop levels
    trend : pd.Series
        Trend direction

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=close.index)

    # BUY: Trend changes to uptrend
    signal[(trend == 1) & (trend.shift(1) == -1)] = 1

    # SELL: Trend changes to downtrend
    signal[(trend == -1) & (trend.shift(1) == 1)] = -1

    return signal


def chande_kroll_stop_management(close: pd.Series,
                                 long_stop: pd.Series,
                                 short_stop: pd.Series,
                                 position: str = 'long') -> pd.Series:
    """
    Get stop loss level for position

    Parameters:
    -----------
    close : pd.Series
        Close prices
    long_stop : pd.Series
        Long stop levels
    short_stop : pd.Series
        Short stop levels
    position : str
        'long' or 'short' (default 'long')

    Returns:
    --------
    stop : pd.Series
        Stop loss levels
    """
    if position == 'long':
        return long_stop
    else:
        return short_stop


def chande_kroll_risk_reward(close: pd.Series,
                             long_stop: pd.Series,
                             short_stop: pd.Series,
                             trend: pd.Series,
                             risk_multiplier: float = 2.0) -> Tuple[pd.Series, pd.Series]:
    """
    Calculate profit targets based on risk

    Parameters:
    -----------
    close : pd.Series
        Close prices
    long_stop : pd.Series
        Long stop levels
    short_stop : pd.Series
        Short stop levels
    trend : pd.Series
        Trend direction
    risk_multiplier : float
        Risk-reward ratio (default 2.0)

    Returns:
    --------
    long_target : pd.Series
        Long profit target
    short_target : pd.Series
        Short profit target
    """
    # Calculate risk
    long_risk = close - long_stop
    short_risk = short_stop - close

    # Calculate targets
    long_target = close + long_risk * risk_multiplier
    short_target = close - short_risk * risk_multiplier

    return long_target, short_target


def chande_kroll_advanced(close: pd.Series,
                         long_stop: pd.Series,
                         short_stop: pd.Series,
                         trend: pd.Series) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Advanced Chande Kroll analysis

    Returns:
    --------
    risk : pd.Series
        Current risk (distance to stop)
    risk_pct : pd.Series
        Risk as percentage of price
    channel_width : pd.Series
        Distance between long and short stops
    """
    # Risk (distance to relevant stop)
    risk = pd.Series(0.0, index=close.index)
    risk[trend == 1] = close[trend == 1] - long_stop[trend == 1]
    risk[trend == -1] = short_stop[trend == -1] - close[trend == -1]

    # Risk percentage
    risk_pct = (risk / close * 100).fillna(0)

    # Channel width
    channel_width = short_stop - long_stop

    return risk, risk_pct, channel_width


def chande_kroll_with_confirmation(close: pd.Series,
                                   long_stop: pd.Series,
                                   short_stop: pd.Series,
                                   trend: pd.Series,
                                   confirmation_bars: int = 2) -> pd.Series:
    """
    Chande Kroll signals with confirmation

    Returns:
    --------
    signal : pd.Series
        1 for confirmed BUY, -1 for confirmed SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=close.index)

    # Confirm trend change after N bars
    for i in range(confirmation_bars, len(trend)):
        # BUY: Uptrend confirmed
        if (trend.iloc[i-confirmation_bars:i+1] == 1).all():
            if trend.iloc[i-confirmation_bars-1] == -1:
                signal.iloc[i] = 1

        # SELL: Downtrend confirmed
        elif (trend.iloc[i-confirmation_bars:i+1] == -1).all():
            if trend.iloc[i-confirmation_bars-1] == 1:
                signal.iloc[i] = -1

    return signal


def chande_kroll_multi_timeframe(high: pd.Series,
                                 low: pd.Series,
                                 close: pd.Series,
                                 short_period: int = 10,
                                 long_period: int = 20) -> Tuple[pd.Series, pd.Series]:
    """
    Multi-timeframe Chande Kroll Stop

    Returns:
    --------
    short_trend : pd.Series
        Short-term trend
    long_trend : pd.Series
        Long-term trend
    """
    # Short-term
    long_stop_s, short_stop_s, trend_s = chande_kroll_stop(
        high, low, close, short_period, short_period, 1.0
    )

    # Long-term
    long_stop_l, short_stop_l, trend_l = chande_kroll_stop(
        high, low, close, long_period, long_period, 1.0
    )

    return trend_s, trend_l


def chande_kroll_trailing_optimization(high: pd.Series,
                                       low: pd.Series,
                                       close: pd.Series,
                                       trend: pd.Series,
                                       entry_price: float,
                                       position: str = 'long',
                                       trail_start: float = 0.02) -> pd.Series:
    """
    Optimize stop trailing after profit threshold

    Parameters:
    -----------
    high : pd.Series
        High prices
    low : pd.Series
        Low prices
    close : pd.Series
        Close prices
    trend : pd.Series
        Trend direction
    entry_price : float
        Entry price
    position : str
        'long' or 'short'
    trail_start : float
        Profit percentage to start trailing (default 0.02 = 2%)

    Returns:
    --------
    optimized_stop : pd.Series
        Optimized trailing stop
    """
    long_stop, short_stop, _ = chande_kroll_stop(high, low, close, 10, 10, 1.0)

    optimized_stop = pd.Series(0.0, index=close.index)

    if position == 'long':
        profit_threshold = entry_price * (1 + trail_start)
        for i in range(len(close)):
            if close.iloc[i] > profit_threshold:
                # Tighten stop when in profit
                optimized_stop.iloc[i] = max(long_stop.iloc[i], entry_price)
            else:
                optimized_stop.iloc[i] = long_stop.iloc[i]
    else:  # short
        profit_threshold = entry_price * (1 - trail_start)
        for i in range(len(close)):
            if close.iloc[i] < profit_threshold:
                # Tighten stop when in profit
                optimized_stop.iloc[i] = min(short_stop.iloc[i], entry_price)
            else:
                optimized_stop.iloc[i] = short_stop.iloc[i]

    return optimized_stop
