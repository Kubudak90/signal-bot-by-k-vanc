"""
Know Sure Thing (KST)
Martin Pring / Kıvanç Özbilgiç

Summed and smoothed rate of change indicator
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import sma


def roc(close: pd.Series, period: int) -> pd.Series:
    """Rate of Change"""
    return ((close - close.shift(period)) / close.shift(period)) * 100


def know_sure_thing(close: pd.Series,
                    roc1: int = 10,
                    roc2: int = 15,
                    roc3: int = 20,
                    roc4: int = 30,
                    sma1: int = 10,
                    sma2: int = 10,
                    sma3: int = 10,
                    sma4: int = 15,
                    signal_period: int = 9) -> Tuple[pd.Series, pd.Series]:
    """
    Know Sure Thing (KST)

    Weighted sum of four smoothed ROC values

    Parameters:
    -----------
    close : pd.Series
        Close prices
    roc1, roc2, roc3, roc4 : int
        ROC periods (default 10, 15, 20, 30)
    sma1, sma2, sma3, sma4 : int
        SMA smoothing periods (default 10, 10, 10, 15)
    signal_period : int
        Signal line period (default 9)

    Returns:
    --------
    kst : pd.Series
        KST values
    signal_line : pd.Series
        Signal line (SMA of KST)
    """
    # Calculate ROCs
    rcma1 = sma(roc(close, roc1), sma1)
    rcma2 = sma(roc(close, roc2), sma2)
    rcma3 = sma(roc(close, roc3), sma3)
    rcma4 = sma(roc(close, roc4), sma4)

    # KST = weighted sum
    kst = (rcma1 * 1) + (rcma2 * 2) + (rcma3 * 3) + (rcma4 * 4)

    # Signal line
    signal_line = sma(kst, signal_period)

    return kst, signal_line


def kst_signal(kst: pd.Series, signal_line: pd.Series) -> pd.Series:
    """
    Generate trading signals from KST

    Parameters:
    -----------
    kst : pd.Series
        KST values
    signal_line : pd.Series
        Signal line

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=kst.index)

    # BUY: KST crosses above signal line
    buy_condition = (
        (kst > signal_line) &
        (kst.shift(1) <= signal_line.shift(1))
    )

    # SELL: KST crosses below signal line
    sell_condition = (
        (kst < signal_line) &
        (kst.shift(1) >= signal_line.shift(1))
    )

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal


def kst_zero_cross_signal(kst: pd.Series) -> pd.Series:
    """
    Generate signals from KST zero line crossovers

    Returns:
    --------
    signal : pd.Series
        1 for BUY (cross above zero), -1 for SELL (cross below zero), 0 for HOLD
    """
    signal = pd.Series(0, index=kst.index)

    # BUY: KST crosses above zero
    signal[(kst > 0) & (kst.shift(1) <= 0)] = 1

    # SELL: KST crosses below zero
    signal[(kst < 0) & (kst.shift(1) >= 0)] = -1

    return signal


def kst_divergence(kst: pd.Series,
                   close: pd.Series,
                   lookback: int = 60) -> Tuple[pd.Series, pd.Series]:
    """
    Detect divergences between KST and price

    Returns:
    --------
    bullish_div : pd.Series
        Bullish divergence signals
    bearish_div : pd.Series
        Bearish divergence signals
    """
    from .rsi_divergence import detect_divergence

    bullish_div, bearish_div = detect_divergence(
        close, kst, lookback, pivot_bars=5
    )

    return bullish_div, bearish_div


def kst_advanced(kst: pd.Series,
                 signal_line: pd.Series) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Advanced KST analysis

    Returns:
    --------
    histogram : pd.Series
        KST - Signal Line
    momentum : pd.Series
        KST momentum (rate of change)
    trend : pd.Series
        1 for bullish, -1 for bearish, 0 for neutral
    """
    # Histogram
    histogram = kst - signal_line

    # Momentum
    momentum = kst.diff()

    # Trend
    trend = pd.Series(0, index=kst.index)
    trend[(kst > signal_line) & (kst > 0)] = 1   # Strong bullish
    trend[(kst < signal_line) & (kst < 0)] = -1  # Strong bearish

    return histogram, momentum, trend
