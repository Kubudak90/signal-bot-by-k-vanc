"""
True Strength Index (TSI)
William Blau / Kıvanç Özbilgiç

Double-smoothed momentum indicator
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import ema


def true_strength_index(close: pd.Series,
                        long_period: int = 25,
                        short_period: int = 13,
                        signal_period: int = 7) -> Tuple[pd.Series, pd.Series]:
    """
    True Strength Index

    Double-smoothed price momentum indicator

    Parameters:
    -----------
    close : pd.Series
        Close prices
    long_period : int
        Long EMA period (default 25)
    short_period : int
        Short EMA period (default 13)
    signal_period : int
        Signal line period (default 7)

    Returns:
    --------
    tsi : pd.Series
        TSI values
    signal_line : pd.Series
        Signal line (EMA of TSI)
    """
    # Price change
    momentum = close.diff()

    # Double smoothed momentum
    momentum_ema1 = ema(momentum, long_period)
    momentum_ema2 = ema(momentum_ema1, short_period)

    # Double smoothed absolute momentum
    abs_momentum = momentum.abs()
    abs_momentum_ema1 = ema(abs_momentum, long_period)
    abs_momentum_ema2 = ema(abs_momentum_ema1, short_period)

    # TSI calculation
    tsi = 100 * (momentum_ema2 / abs_momentum_ema2)

    # Signal line
    signal_line = ema(tsi, signal_period)

    return tsi, signal_line


def tsi_signal(tsi: pd.Series, signal_line: pd.Series) -> pd.Series:
    """
    Generate trading signals from TSI

    Parameters:
    -----------
    tsi : pd.Series
        TSI values
    signal_line : pd.Series
        Signal line

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=tsi.index)

    # BUY: TSI crosses above signal line
    buy_condition = (
        (tsi > signal_line) &
        (tsi.shift(1) <= signal_line.shift(1))
    )

    # SELL: TSI crosses below signal line
    sell_condition = (
        (tsi < signal_line) &
        (tsi.shift(1) >= signal_line.shift(1))
    )

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal


def tsi_zero_cross_signal(tsi: pd.Series) -> pd.Series:
    """
    Generate signals from TSI zero line crossovers

    Returns:
    --------
    signal : pd.Series
        1 for BUY (cross above zero), -1 for SELL (cross below zero), 0 for HOLD
    """
    signal = pd.Series(0, index=tsi.index)

    # BUY: TSI crosses above zero
    signal[(tsi > 0) & (tsi.shift(1) <= 0)] = 1

    # SELL: TSI crosses below zero
    signal[(tsi < 0) & (tsi.shift(1) >= 0)] = -1

    return signal


def tsi_divergence(tsi: pd.Series,
                   close: pd.Series,
                   lookback: int = 60) -> Tuple[pd.Series, pd.Series]:
    """
    Detect divergences between TSI and price

    Returns:
    --------
    bullish_div : pd.Series
        Bullish divergence signals
    bearish_div : pd.Series
        Bearish divergence signals
    """
    from .rsi_divergence import detect_divergence

    bullish_div, bearish_div = detect_divergence(
        close, tsi, lookback, pivot_bars=5
    )

    return bullish_div, bearish_div


def tsi_advanced(tsi: pd.Series,
                 signal_line: pd.Series) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Advanced TSI analysis

    Returns:
    --------
    momentum : pd.Series
        TSI momentum (rate of change)
    histogram : pd.Series
        TSI - Signal Line
    trend_strength : pd.Series
        Trend strength (0-100)
    """
    # Momentum
    momentum = tsi.diff()

    # Histogram
    histogram = tsi - signal_line

    # Trend strength (based on TSI absolute value)
    tsi_abs = tsi.abs()
    trend_strength = tsi_abs.clip(0, 100)

    return momentum, histogram, trend_strength
