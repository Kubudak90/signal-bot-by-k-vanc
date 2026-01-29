"""
Twin Range Filter
Kıvanç Özbilgiç

İkili range filtresi - trend ve breakout kombinasyonu
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import ema, atr


def twin_range_filter(close: pd.Series, high: pd.Series, low: pd.Series,
                      period: int = 27, multiplier: float = 2.0) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Twin Range Filter

    İki farklı range filtresi kullanarak trend ve breakout tespiti.

    Parameters:
    -----------
    close : pd.Series
        Close prices
    high, low : pd.Series
        High and low prices
    period : int
        Period for range calculation
    multiplier : float
        Range multiplier

    Returns:
    --------
    filter_up : pd.Series
        Upward filter line
    filter_down : pd.Series
        Downward filter line
    trend : pd.Series
        1 for uptrend, -1 for downtrend
    """
    # Calculate range
    range_val = atr(high, low, close, period)

    # Smooth range
    smooth_range = ema(range_val, period)

    # Range filter
    range_filter = smooth_range * multiplier

    n = len(close)
    filter_up = np.zeros(n)
    filter_down = np.zeros(n)
    trend = np.zeros(n)

    # Initialize
    filter_up[0] = close.iloc[0]
    filter_down[0] = close.iloc[0]
    trend[0] = 1

    for i in range(1, n):
        # Calculate filter lines
        filter_up[i] = close.iloc[i] - range_filter.iloc[i]
        filter_down[i] = close.iloc[i] + range_filter.iloc[i]

        # Maintain filter direction
        if close.iloc[i] > filter_down[i-1]:
            filter_up[i] = max(filter_up[i], filter_up[i-1])
            trend[i] = 1
        elif close.iloc[i] < filter_up[i-1]:
            filter_down[i] = min(filter_down[i], filter_down[i-1])
            trend[i] = -1
        else:
            trend[i] = trend[i-1]
            if trend[i] == 1:
                filter_up[i] = max(filter_up[i], filter_up[i-1])
            else:
                filter_down[i] = min(filter_down[i], filter_down[i-1])

    filter_up_series = pd.Series(filter_up, index=close.index)
    filter_down_series = pd.Series(filter_down, index=close.index)
    trend_series = pd.Series(trend, index=close.index)

    return filter_up_series, filter_down_series, trend_series


def twin_range_filter_signal(trend: pd.Series) -> pd.Series:
    """
    Generate trading signals from Twin Range Filter

    Parameters:
    -----------
    trend : pd.Series
        Trend direction (1 or -1)

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=trend.index)

    # BUY: Trend changes from down to up
    buy_condition = (trend == 1) & (trend.shift(1) == -1)

    # SELL: Trend changes from up to down
    sell_condition = (trend == -1) & (trend.shift(1) == 1)

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal


def twin_range_filter_advanced(close: pd.Series, high: pd.Series, low: pd.Series,
                                fast_period: int = 20,
                                slow_period: int = 40,
                                multiplier: float = 2.0) -> Tuple[pd.Series, pd.Series, pd.Series, pd.Series]:
    """
    Advanced Twin Range Filter with fast/slow filters

    Returns:
    --------
    fast_trend : pd.Series
        Fast trend direction
    slow_trend : pd.Series
        Slow trend direction
    signal : pd.Series
        Trading signal
    strength : pd.Series
        Signal strength (both trends aligned = 1, otherwise 0.5)
    """
    # Fast filter
    _, _, fast_trend = twin_range_filter(close, high, low, fast_period, multiplier)

    # Slow filter
    _, _, slow_trend = twin_range_filter(close, high, low, slow_period, multiplier)

    # Signal generation
    signal = pd.Series(0, index=close.index)

    # BUY: Fast trend changes to up
    buy_condition = (fast_trend == 1) & (fast_trend.shift(1) == -1)

    # SELL: Fast trend changes to down
    sell_condition = (fast_trend == -1) & (fast_trend.shift(1) == 1)

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    # Signal strength
    strength = pd.Series(0.5, index=close.index)
    strength[(fast_trend == slow_trend) & (fast_trend != 0)] = 1.0

    return fast_trend, slow_trend, signal, strength
