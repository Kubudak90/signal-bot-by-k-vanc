"""
Chandelier Exit
Charles Le Beau

ATR-based trailing stop positioned from highest high or lowest low
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import atr


def chandelier_exit(high: pd.Series,
                    low: pd.Series,
                    close: pd.Series,
                    period: int = 22,
                    multiplier: float = 3.0,
                    use_close: bool = False) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Chandelier Exit

    Trailing stop loss that hangs from the highest high (long) or
    lowest low (short) minus/plus ATR multiplier.

    Parameters:
    -----------
    high : pd.Series
        High prices
    low : pd.Series
        Low prices
    close : pd.Series
        Close prices
    period : int
        Lookback period for highest/lowest and ATR (default 22)
    multiplier : float
        ATR multiplier (default 3.0)
    use_close : bool
        Use close instead of high/low for extremes (default False)

    Returns:
    --------
    long_stop : pd.Series
        Long position stop loss (below price)
    short_stop : pd.Series
        Short position stop loss (above price)
    trend : pd.Series
        Trend direction (1 for up, -1 for down)
    """
    # Calculate ATR
    atr_val = atr(high, low, close, period)

    if use_close:
        # Use close for extremes
        highest = close.rolling(window=period).max()
        lowest = close.rolling(window=period).min()
    else:
        # Use high/low for extremes (traditional)
        highest = high.rolling(window=period).max()
        lowest = low.rolling(window=period).min()

    # Calculate Chandelier Exit levels
    long_stop = highest - atr_val * multiplier
    short_stop = lowest + atr_val * multiplier

    # Determine trend based on which stop is triggered
    trend = pd.Series(1, index=close.index)
    for i in range(1, len(close)):
        if close.iloc[i] > short_stop.iloc[i]:
            trend.iloc[i] = 1  # Uptrend
        elif close.iloc[i] < long_stop.iloc[i]:
            trend.iloc[i] = -1  # Downtrend
        else:
            trend.iloc[i] = trend.iloc[i-1]  # Continue previous trend

    return long_stop, short_stop, trend


def chandelier_exit_signal(close: pd.Series,
                           long_stop: pd.Series,
                           short_stop: pd.Series,
                           trend: pd.Series) -> pd.Series:
    """
    Generate trading signals from Chandelier Exit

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

    # BUY: Trend changes to uptrend (price crosses above short stop)
    signal[(trend == 1) & (trend.shift(1) == -1)] = 1

    # SELL: Trend changes to downtrend (price crosses below long stop)
    signal[(trend == -1) & (trend.shift(1) == 1)] = -1

    return signal


def chandelier_exit_stop_management(close: pd.Series,
                                    long_stop: pd.Series,
                                    short_stop: pd.Series,
                                    position: str = 'long') -> pd.Series:
    """
    Get appropriate stop loss level based on position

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
    stop_level : pd.Series
        Stop loss levels for the position
    """
    if position == 'long':
        return long_stop
    else:
        return short_stop


def chandelier_exit_distance(close: pd.Series,
                             long_stop: pd.Series,
                             short_stop: pd.Series,
                             trend: pd.Series) -> Tuple[pd.Series, pd.Series]:
    """
    Calculate distance to stops

    Returns:
    --------
    distance : pd.Series
        Absolute distance to relevant stop
    distance_pct : pd.Series
        Distance as percentage of price
    """
    distance = pd.Series(0.0, index=close.index)

    # Distance to long stop when in uptrend
    distance[trend == 1] = close[trend == 1] - long_stop[trend == 1]

    # Distance to short stop when in downtrend
    distance[trend == -1] = short_stop[trend == -1] - close[trend == -1]

    # Percentage distance
    distance_pct = (distance / close * 100).fillna(0)

    return distance, distance_pct


def chandelier_exit_advanced(high: pd.Series,
                             low: pd.Series,
                             close: pd.Series,
                             long_stop: pd.Series,
                             short_stop: pd.Series,
                             trend: pd.Series) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Advanced Chandelier Exit analysis

    Returns:
    --------
    atr_multiple : pd.Series
        Current distance in ATR multiples
    trend_duration : pd.Series
        Number of bars in current trend
    stop_tightness : pd.Series
        How tight the stops are (0-100, higher = tighter)
    """
    # Calculate ATR
    atr_val = atr(high, low, close, 22)

    # Distance in ATR multiples
    distance, _ = chandelier_exit_distance(close, long_stop, short_stop, trend)
    atr_multiple = (distance / atr_val).fillna(0)

    # Trend duration (bars in current trend)
    trend_duration = pd.Series(0, index=close.index)
    count = 0
    for i in range(1, len(trend)):
        if trend.iloc[i] == trend.iloc[i-1]:
            count += 1
        else:
            count = 1
        trend_duration.iloc[i] = count

    # Stop tightness (inverse of distance percentage)
    _, distance_pct = chandelier_exit_distance(close, long_stop, short_stop, trend)
    max_dist = distance_pct.rolling(50).max()
    stop_tightness = (100 - (distance_pct / max_dist * 100)).fillna(50).clip(0, 100)

    return atr_multiple, trend_duration, stop_tightness


def chandelier_exit_multi_period(high: pd.Series,
                                 low: pd.Series,
                                 close: pd.Series,
                                 short_period: int = 10,
                                 long_period: int = 22) -> Tuple[pd.Series, pd.Series]:
    """
    Multi-period Chandelier Exit

    Returns:
    --------
    short_trend : pd.Series
        Short-term trend
    long_trend : pd.Series
        Long-term trend
    """
    # Short-term Chandelier
    long_stop_s, short_stop_s, trend_s = chandelier_exit(
        high, low, close, short_period, 3.0
    )

    # Long-term Chandelier
    long_stop_l, short_stop_l, trend_l = chandelier_exit(
        high, low, close, long_period, 3.0
    )

    return trend_s, trend_l


def chandelier_exit_trailing_profit(close: pd.Series,
                                    long_stop: pd.Series,
                                    short_stop: pd.Series,
                                    trend: pd.Series,
                                    entry_price: float,
                                    position: str = 'long') -> pd.Series:
    """
    Calculate trailing profit for open position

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
    entry_price : float
        Entry price of the position
    position : str
        'long' or 'short'

    Returns:
    --------
    profit : pd.Series
        Current profit from entry (in points)
    """
    profit = pd.Series(0.0, index=close.index)

    if position == 'long':
        profit = close - entry_price
    else:  # short
        profit = entry_price - close

    return profit
