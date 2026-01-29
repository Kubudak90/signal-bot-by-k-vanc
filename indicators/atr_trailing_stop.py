"""
ATR Trailing Stop
Simple ATR-based trailing stop loss

Basic but effective stop loss using ATR for volatility adjustment
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import atr, ema


def atr_trailing_stop(high: pd.Series,
                      low: pd.Series,
                      close: pd.Series,
                      period: int = 14,
                      multiplier: float = 3.0) -> Tuple[pd.Series, pd.Series]:
    """
    ATR Trailing Stop

    Simple trailing stop using ATR for distance.
    Stop trails price at ATR * multiplier distance.

    Parameters:
    -----------
    high : pd.Series
        High prices
    low : pd.Series
        Low prices
    close : pd.Series
        Close prices
    period : int
        ATR period (default 14)
    multiplier : float
        ATR multiplier for stop distance (default 3.0)

    Returns:
    --------
    stop : pd.Series
        Trailing stop level
    trend : pd.Series
        Trend direction (1 for up, -1 for down)
    """
    # Calculate ATR
    atr_val = atr(high, low, close, period)

    # Initialize arrays
    n = len(close)
    stop = pd.Series(0.0, index=close.index)
    trend = pd.Series(1, index=close.index)

    # Calculate initial stop
    stop.iloc[0] = close.iloc[0] - atr_val.iloc[0] * multiplier

    for i in range(1, n):
        # Calculate potential stops
        long_stop = close.iloc[i] - atr_val.iloc[i] * multiplier
        short_stop = close.iloc[i] + atr_val.iloc[i] * multiplier

        if trend.iloc[i-1] == 1:
            # In uptrend
            # Stop can only move up, never down
            stop.iloc[i] = max(long_stop, stop.iloc[i-1])

            # Check for trend reversal
            if close.iloc[i] < stop.iloc[i]:
                trend.iloc[i] = -1
                stop.iloc[i] = short_stop
            else:
                trend.iloc[i] = 1
        else:
            # In downtrend
            # Stop can only move down, never up
            stop.iloc[i] = min(short_stop, stop.iloc[i-1])

            # Check for trend reversal
            if close.iloc[i] > stop.iloc[i]:
                trend.iloc[i] = 1
                stop.iloc[i] = long_stop
            else:
                trend.iloc[i] = -1

    return stop, trend


def atr_trailing_stop_signal(close: pd.Series,
                             stop: pd.Series,
                             trend: pd.Series) -> pd.Series:
    """
    Generate trading signals from ATR Trailing Stop

    Parameters:
    -----------
    close : pd.Series
        Close prices
    stop : pd.Series
        Stop levels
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


def atr_trailing_stop_distance(close: pd.Series,
                               stop: pd.Series) -> Tuple[pd.Series, pd.Series]:
    """
    Calculate distance to stop

    Returns:
    --------
    distance : pd.Series
        Absolute distance to stop
    distance_pct : pd.Series
        Distance as percentage
    """
    distance = (close - stop).abs()
    distance_pct = (distance / close * 100).fillna(0)

    return distance, distance_pct


def atr_trailing_stop_adaptive(high: pd.Series,
                               low: pd.Series,
                               close: pd.Series,
                               period: int = 14,
                               base_multiplier: float = 3.0,
                               volatility_adjust: bool = True) -> Tuple[pd.Series, pd.Series]:
    """
    Adaptive ATR Trailing Stop

    Adjusts multiplier based on volatility conditions.

    Parameters:
    -----------
    high : pd.Series
        High prices
    low : pd.Series
        Low prices
    close : pd.Series
        Close prices
    period : int
        ATR period (default 14)
    base_multiplier : float
        Base ATR multiplier (default 3.0)
    volatility_adjust : bool
        Enable volatility adjustment (default True)

    Returns:
    --------
    stop : pd.Series
        Adaptive trailing stop
    trend : pd.Series
        Trend direction
    """
    if volatility_adjust:
        # Calculate volatility ratio
        atr_val = atr(high, low, close, period)
        atr_ma = atr_val.rolling(50).mean()
        volatility_ratio = (atr_val / atr_ma).fillna(1)

        # Adjust multiplier
        # High volatility = wider stops
        # Low volatility = tighter stops
        adjusted_multiplier = base_multiplier * volatility_ratio

        # Calculate ATR stop with adaptive multiplier
        stop = pd.Series(0.0, index=close.index)
        trend = pd.Series(1, index=close.index)

        stop.iloc[0] = close.iloc[0] - atr_val.iloc[0] * adjusted_multiplier.iloc[0]

        for i in range(1, len(close)):
            long_stop = close.iloc[i] - atr_val.iloc[i] * adjusted_multiplier.iloc[i]
            short_stop = close.iloc[i] + atr_val.iloc[i] * adjusted_multiplier.iloc[i]

            if trend.iloc[i-1] == 1:
                stop.iloc[i] = max(long_stop, stop.iloc[i-1])
                if close.iloc[i] < stop.iloc[i]:
                    trend.iloc[i] = -1
                    stop.iloc[i] = short_stop
                else:
                    trend.iloc[i] = 1
            else:
                stop.iloc[i] = min(short_stop, stop.iloc[i-1])
                if close.iloc[i] > stop.iloc[i]:
                    trend.iloc[i] = 1
                    stop.iloc[i] = long_stop
                else:
                    trend.iloc[i] = -1

        return stop, trend
    else:
        return atr_trailing_stop(high, low, close, period, base_multiplier)


def atr_trailing_stop_breakeven(close: pd.Series,
                                stop: pd.Series,
                                trend: pd.Series,
                                entry_price: float,
                                breakeven_atr: float = 2.0,
                                atr_val: pd.Series = None) -> pd.Series:
    """
    Move stop to breakeven after profit threshold

    Parameters:
    -----------
    close : pd.Series
        Close prices
    stop : pd.Series
        Current stop levels
    trend : pd.Series
        Trend direction
    entry_price : float
        Entry price
    breakeven_atr : float
        ATR multiples of profit to trigger breakeven (default 2.0)
    atr_val : pd.Series
        ATR values (if None, will calculate)

    Returns:
    --------
    breakeven_stop : pd.Series
        Stop adjusted for breakeven
    """
    if atr_val is None:
        from .kivanc_base import atr
        # Need high/low but we only have close, estimate
        atr_val = close.rolling(14).std() * 1.4

    breakeven_stop = stop.copy()

    # Check if profit exceeds threshold
    profit = close - entry_price
    profit_threshold = atr_val * breakeven_atr

    # Move to breakeven when profitable enough
    for i in range(len(close)):
        if trend.iloc[i] == 1 and profit.iloc[i] > profit_threshold.iloc[i]:
            breakeven_stop.iloc[i] = max(stop.iloc[i], entry_price)
        elif trend.iloc[i] == -1 and profit.iloc[i] < -profit_threshold.iloc[i]:
            breakeven_stop.iloc[i] = min(stop.iloc[i], entry_price)

    return breakeven_stop


def atr_trailing_stop_advanced(high: pd.Series,
                               low: pd.Series,
                               close: pd.Series,
                               stop: pd.Series,
                               trend: pd.Series) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Advanced ATR Trailing Stop analysis

    Returns:
    --------
    atr_multiples : pd.Series
        Distance in ATR multiples
    stop_efficiency : pd.Series
        How well stop is protecting profit
    trend_strength : pd.Series
        Strength of current trend
    """
    # Calculate ATR
    atr_val = atr(high, low, close, 14)

    # Distance in ATR multiples
    distance = (close - stop).abs()
    atr_multiples = (distance / atr_val).fillna(0)

    # Stop efficiency (closer stop when trending = more efficient)
    # Lower ATR multiples in strong trend = efficient
    efficiency = 100 - (atr_multiples.clip(0, 5) / 5 * 100)

    # Trend strength (duration * distance)
    trend_duration = pd.Series(0, index=close.index)
    count = 0
    for i in range(1, len(trend)):
        if trend.iloc[i] == trend.iloc[i-1]:
            count += 1
        else:
            count = 1
        trend_duration.iloc[i] = count

    distance_pct = (distance / close * 100).fillna(0)
    trend_strength = (trend_duration * distance_pct).clip(0, 100)

    return atr_multiples, efficiency, trend_strength


def atr_trailing_stop_multi_timeframe(high: pd.Series,
                                      low: pd.Series,
                                      close: pd.Series,
                                      short_period: int = 10,
                                      long_period: int = 20) -> Tuple[pd.Series, pd.Series]:
    """
    Multi-timeframe ATR Trailing Stop

    Returns:
    --------
    short_trend : pd.Series
        Short-term trend
    long_trend : pd.Series
        Long-term trend
    """
    # Short-term
    stop_s, trend_s = atr_trailing_stop(high, low, close, short_period, 2.5)

    # Long-term
    stop_l, trend_l = atr_trailing_stop(high, low, close, long_period, 3.0)

    return trend_s, trend_l
