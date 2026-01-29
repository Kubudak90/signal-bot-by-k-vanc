"""
Super Smoothed MACD
Kıvanç Özbilgiç

MACD with additional smoothing for cleaner scalping signals
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import ema


def super_smooth(series: pd.Series, period: int) -> pd.Series:
    """
    Super Smoother filter by John Ehlers

    Parameters:
    -----------
    series : pd.Series
        Input series
    period : int
        Smoothing period

    Returns:
    --------
    smoothed : pd.Series
        Super smoothed series
    """
    # Ehlers Super Smoother coefficients
    a1 = np.exp(-np.sqrt(2) * np.pi / period)
    b1 = 2 * a1 * np.cos(np.sqrt(2) * np.pi / period)
    c2 = b1
    c3 = -a1 * a1
    c1 = 1 - c2 - c3

    n = len(series)
    smoothed = np.zeros(n)

    for i in range(2, n):
        smoothed[i] = c1 * (series.iloc[i] + series.iloc[i-1]) / 2 + \
                      c2 * smoothed[i-1] + c3 * smoothed[i-2]

    return pd.Series(smoothed, index=series.index)


def super_smooth_macd(close: pd.Series,
                      fast_period: int = 12,
                      slow_period: int = 26,
                      signal_period: int = 9,
                      smooth_period: int = 3) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Super Smoothed MACD

    MACD with super smoother filter for reduced noise

    Parameters:
    -----------
    close : pd.Series
        Close prices
    fast_period : int
        Fast EMA period (default 12)
    slow_period : int
        Slow EMA period (default 26)
    signal_period : int
        Signal line period (default 9)
    smooth_period : int
        Super smooth period (default 3)

    Returns:
    --------
    macd_line : pd.Series
        Super smoothed MACD line
    signal_line : pd.Series
        Signal line
    histogram : pd.Series
        MACD histogram
    """
    # Standard MACD
    fast_ema = ema(close, fast_period)
    slow_ema = ema(close, slow_period)
    macd = fast_ema - slow_ema

    # Apply super smoother
    macd_line = super_smooth(macd, smooth_period)

    # Signal line
    signal_line = ema(macd_line, signal_period)

    # Histogram
    histogram = macd_line - signal_line

    return macd_line, signal_line, histogram


def super_smooth_macd_signal(macd_line: pd.Series,
                             signal_line: pd.Series,
                             histogram: pd.Series) -> pd.Series:
    """
    Generate trading signals from Super Smoothed MACD

    Parameters:
    -----------
    macd_line : pd.Series
        MACD line
    signal_line : pd.Series
        Signal line
    histogram : pd.Series
        Histogram

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=macd_line.index)

    # BUY: MACD crosses above signal line
    buy_condition = (
        (macd_line > signal_line) &
        (macd_line.shift(1) <= signal_line.shift(1))
    )

    # SELL: MACD crosses below signal line
    sell_condition = (
        (macd_line < signal_line) &
        (macd_line.shift(1) >= signal_line.shift(1))
    )

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal


def super_smooth_macd_zero_cross(macd_line: pd.Series) -> pd.Series:
    """
    Generate signals from zero line crossovers

    Returns:
    --------
    signal : pd.Series
        1 for BUY (cross above zero), -1 for SELL (cross below zero), 0 for HOLD
    """
    signal = pd.Series(0, index=macd_line.index)

    # BUY: MACD crosses above zero
    signal[(macd_line > 0) & (macd_line.shift(1) <= 0)] = 1

    # SELL: MACD crosses below zero
    signal[(macd_line < 0) & (macd_line.shift(1) >= 0)] = -1

    return signal


def super_smooth_macd_advanced(histogram: pd.Series) -> Tuple[pd.Series, pd.Series]:
    """
    Advanced MACD analysis

    Returns:
    --------
    momentum : pd.Series
        Histogram momentum
    color_change : pd.Series
        1 when turning green, -1 when turning red
    """
    # Momentum
    momentum = histogram.diff()

    # Color changes
    color_change = pd.Series(0, index=histogram.index)

    # Turning green (from negative momentum to positive)
    color_change[(histogram > histogram.shift(1)) & (histogram.shift(1) <= histogram.shift(2))] = 1

    # Turning red (from positive momentum to negative)
    color_change[(histogram < histogram.shift(1)) & (histogram.shift(1) >= histogram.shift(2))] = -1

    return momentum, color_change
