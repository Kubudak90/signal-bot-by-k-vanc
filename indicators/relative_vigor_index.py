"""
Relative Vigor Index (RVI)
John Ehlers / Kıvanç Özbilgiç

Momentum indicator based on close relative to open
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import sma


def relative_vigor_index(open: pd.Series,
                         high: pd.Series,
                         low: pd.Series,
                         close: pd.Series,
                         period: int = 10,
                         signal_period: int = 4) -> Tuple[pd.Series, pd.Series]:
    """
    Relative Vigor Index (RVI)

    Measures strength of a trend by comparing close to open,
    normalized by the high-low range.

    Parameters:
    -----------
    open : pd.Series
        Open prices
    high : pd.Series
        High prices
    low : pd.Series
        Low prices
    close : pd.Series
        Close prices
    period : int
        RVI period (default 10)
    signal_period : int
        Signal line period (default 4)

    Returns:
    --------
    rvi : pd.Series
        RVI values
    signal_line : pd.Series
        Signal line
    """
    # Numerator: Close - Open (with smoothing)
    co = close - open
    co_smooth = (co + 2*co.shift(1) + 2*co.shift(2) + co.shift(3)) / 6

    # Denominator: High - Low (with smoothing)
    hl = high - low
    hl_smooth = (hl + 2*hl.shift(1) + 2*hl.shift(2) + hl.shift(3)) / 6

    # Sum over period
    numerator = co_smooth.rolling(window=period).sum()
    denominator = hl_smooth.rolling(window=period).sum()

    # RVI
    rvi = numerator / denominator
    rvi = rvi.fillna(0)

    # Signal line (SMA of RVI with weighted average)
    signal_line = (rvi + 2*rvi.shift(1) + 2*rvi.shift(2) + rvi.shift(3)) / 6

    return rvi, signal_line


def rvi_signal(rvi: pd.Series, signal_line: pd.Series) -> pd.Series:
    """
    Generate trading signals from RVI

    Parameters:
    -----------
    rvi : pd.Series
        RVI values
    signal_line : pd.Series
        Signal line

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=rvi.index)

    # BUY: RVI crosses above signal line
    buy_condition = (
        (rvi > signal_line) &
        (rvi.shift(1) <= signal_line.shift(1))
    )

    # SELL: RVI crosses below signal line
    sell_condition = (
        (rvi < signal_line) &
        (rvi.shift(1) >= signal_line.shift(1))
    )

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal


def rvi_zero_cross_signal(rvi: pd.Series) -> pd.Series:
    """
    Generate signals from RVI zero line crossovers

    Returns:
    --------
    signal : pd.Series
        1 for BUY (cross above zero), -1 for SELL (cross below zero), 0 for HOLD
    """
    signal = pd.Series(0, index=rvi.index)

    # BUY: RVI crosses above zero
    signal[(rvi > 0) & (rvi.shift(1) <= 0)] = 1

    # SELL: RVI crosses below zero
    signal[(rvi < 0) & (rvi.shift(1) >= 0)] = -1

    return signal


def rvi_divergence(rvi: pd.Series,
                   close: pd.Series,
                   lookback: int = 60) -> Tuple[pd.Series, pd.Series]:
    """
    Detect divergences between RVI and price

    Returns:
    --------
    bullish_div : pd.Series
        Bullish divergence signals
    bearish_div : pd.Series
        Bearish divergence signals
    """
    from .rsi_divergence import detect_divergence

    bullish_div, bearish_div = detect_divergence(
        close, rvi, lookback, pivot_bars=5
    )

    return bullish_div, bearish_div


def rvi_advanced(rvi: pd.Series,
                 signal_line: pd.Series) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Advanced RVI analysis

    Returns:
    --------
    histogram : pd.Series
        RVI - Signal Line
    momentum : pd.Series
        RVI momentum (rate of change)
    trend_strength : pd.Series
        Trend strength based on RVI absolute value
    """
    # Histogram
    histogram = rvi - signal_line

    # Momentum
    momentum = rvi.diff()

    # Trend strength
    rvi_abs = rvi.abs()
    # Normalize to 0-100
    rvi_max = rvi_abs.rolling(50).max()
    trend_strength = (rvi_abs / rvi_max * 100).fillna(0).clip(0, 100)

    return histogram, momentum, trend_strength
