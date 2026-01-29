"""
VOSTRO (Volume Oscillator)
Kıvanç Özbilgiç

Volume-based oscillator for scalping with volume confirmation
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import ema, sma


def vostro(close: pd.Series,
           volume: pd.Series,
           fast_period: int = 5,
           slow_period: int = 10,
           signal_period: int = 3) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    VOSTRO - Volume Oscillator

    Combines price momentum with volume strength

    Parameters:
    -----------
    close : pd.Series
        Close prices
    volume : pd.Series
        Volume
    fast_period : int
        Fast period (default 5)
    slow_period : int
        Slow period (default 10)
    signal_period : int
        Signal line period (default 3)

    Returns:
    --------
    vostro_line : pd.Series
        VOSTRO oscillator values
    signal_line : pd.Series
        Signal line
    histogram : pd.Series
        Histogram (VOSTRO - Signal)
    """
    # Price momentum
    price_change = close.diff()

    # Volume-weighted momentum
    vw_momentum = price_change * volume

    # Fast and slow EMAs
    fast_ema = ema(vw_momentum, fast_period)
    slow_ema = ema(vw_momentum, slow_period)

    # VOSTRO line
    vostro_line = fast_ema - slow_ema

    # Signal line
    signal_line = ema(vostro_line, signal_period)

    # Histogram
    histogram = vostro_line - signal_line

    return vostro_line, signal_line, histogram


def vostro_signal(vostro_line: pd.Series,
                  signal_line: pd.Series) -> pd.Series:
    """
    Generate trading signals from VOSTRO

    Parameters:
    -----------
    vostro_line : pd.Series
        VOSTRO line
    signal_line : pd.Series
        Signal line

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=vostro_line.index)

    # BUY: VOSTRO crosses above signal line
    buy_condition = (
        (vostro_line > signal_line) &
        (vostro_line.shift(1) <= signal_line.shift(1))
    )

    # SELL: VOSTRO crosses below signal line
    sell_condition = (
        (vostro_line < signal_line) &
        (vostro_line.shift(1) >= signal_line.shift(1))
    )

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal


def vostro_zero_cross_signal(vostro_line: pd.Series) -> pd.Series:
    """
    Generate signals from zero line crossovers

    Returns:
    --------
    signal : pd.Series
        1 for BUY (cross above zero), -1 for SELL (cross below zero), 0 for HOLD
    """
    signal = pd.Series(0, index=vostro_line.index)

    # BUY: VOSTRO crosses above zero
    signal[(vostro_line > 0) & (vostro_line.shift(1) <= 0)] = 1

    # SELL: VOSTRO crosses below zero
    signal[(vostro_line < 0) & (vostro_line.shift(1) >= 0)] = -1

    return signal


def vostro_with_volume_confirmation(vostro_line: pd.Series,
                                    volume: pd.Series,
                                    volume_threshold: float = 1.2) -> pd.Series:
    """
    Generate signals with volume confirmation

    Parameters:
    -----------
    vostro_line : pd.Series
        VOSTRO line
    volume : pd.Series
        Volume
    volume_threshold : float
        Volume multiplier threshold (default 1.2 = 20% above average)

    Returns:
    --------
    signal : pd.Series
        1 for BUY with volume, -1 for SELL with volume, 0 for HOLD
    """
    signal = pd.Series(0, index=vostro_line.index)

    # Volume filter
    vol_avg = volume.rolling(20).mean()
    high_volume = volume > vol_avg * volume_threshold

    # BUY: VOSTRO positive AND high volume
    buy_condition = (vostro_line > 0) & high_volume

    # SELL: VOSTRO negative AND high volume
    sell_condition = (vostro_line < 0) & high_volume

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal


def vostro_advanced(vostro_line: pd.Series,
                   histogram: pd.Series,
                   volume: pd.Series) -> Tuple[pd.Series, pd.Series]:
    """
    Advanced VOSTRO analysis

    Returns:
    --------
    momentum : pd.Series
        VOSTRO momentum
    volume_strength : pd.Series
        Volume strength indicator (0-100)
    """
    # Momentum
    momentum = vostro_line.diff()

    # Volume strength
    vol_avg = volume.rolling(20).mean()
    vol_ratio = volume / vol_avg

    # Combine with histogram
    hist_abs = histogram.abs()
    hist_norm = (hist_abs / hist_abs.rolling(50).max()) * 50
    vol_norm = (vol_ratio.clip(0, 3) / 3) * 50

    volume_strength = hist_norm + vol_norm
    volume_strength = volume_strength.fillna(0).clip(0, 100)

    return momentum, volume_strength
