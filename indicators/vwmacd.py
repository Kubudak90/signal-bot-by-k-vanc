"""
VWMACD (Volume Weighted MACD)
Kıvanç Özbilgiç

MACD with volume weighting for stronger signals
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import ema


def vwma(close: pd.Series, volume: pd.Series, period: int) -> pd.Series:
    """
    Volume Weighted Moving Average

    Parameters:
    -----------
    close : pd.Series
        Close prices
    volume : pd.Series
        Volume
    period : int
        Period length

    Returns:
    --------
    vwma : pd.Series
        Volume weighted moving average
    """
    pv = close * volume
    vwma_val = pv.rolling(window=period).sum() / volume.rolling(window=period).sum()
    return vwma_val


def vwmacd(close: pd.Series,
           volume: pd.Series,
           fast_period: int = 12,
           slow_period: int = 26,
           signal_period: int = 9) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Volume Weighted MACD

    MACD calculated using volume-weighted moving averages instead of EMA

    Parameters:
    -----------
    close : pd.Series
        Close prices
    volume : pd.Series
        Volume
    fast_period : int
        Fast VWMA period (default 12)
    slow_period : int
        Slow VWMA period (default 26)
    signal_period : int
        Signal line period (default 9)

    Returns:
    --------
    vwmacd_line : pd.Series
        VWMACD line (fast VWMA - slow VWMA)
    signal_line : pd.Series
        Signal line (EMA of VWMACD)
    histogram : pd.Series
        VWMACD histogram (VWMACD - Signal)
    """
    # Calculate VWMA
    fast_vwma = vwma(close, volume, fast_period)
    slow_vwma = vwma(close, volume, slow_period)

    # VWMACD line
    vwmacd_line = fast_vwma - slow_vwma

    # Signal line
    signal_line = ema(vwmacd_line, signal_period)

    # Histogram
    histogram = vwmacd_line - signal_line

    return vwmacd_line, signal_line, histogram


def vwmacd_signal(vwmacd_line: pd.Series,
                  signal_line: pd.Series,
                  histogram: pd.Series) -> pd.Series:
    """
    Generate trading signals from VWMACD

    Parameters:
    -----------
    vwmacd_line : pd.Series
        VWMACD line
    signal_line : pd.Series
        Signal line
    histogram : pd.Series
        Histogram

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=vwmacd_line.index)

    # BUY: VWMACD crosses above signal line (and histogram positive)
    buy_condition = (
        (vwmacd_line > signal_line) &
        (vwmacd_line.shift(1) <= signal_line.shift(1)) &
        (histogram > 0)
    )

    # SELL: VWMACD crosses below signal line (and histogram negative)
    sell_condition = (
        (vwmacd_line < signal_line) &
        (vwmacd_line.shift(1) >= signal_line.shift(1)) &
        (histogram < 0)
    )

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal


def vwmacd_advanced(histogram: pd.Series,
                    volume: pd.Series) -> Tuple[pd.Series, pd.Series]:
    """
    Advanced VWMACD analysis with volume confirmation

    Returns:
    --------
    momentum : pd.Series
        Histogram momentum (rate of change)
    volume_strength : pd.Series
        Volume-adjusted signal strength (0-100)
    """
    # Momentum
    momentum = histogram.diff()

    # Volume strength
    vol_sma = volume.rolling(20).mean()
    vol_ratio = volume / vol_sma

    # Combine histogram strength with volume
    hist_abs = histogram.abs()
    hist_norm = (hist_abs / hist_abs.rolling(50).max()) * 50
    vol_norm = (vol_ratio.clip(0, 3) / 3) * 50

    volume_strength = hist_norm + vol_norm
    volume_strength = volume_strength.fillna(0).clip(0, 100)

    return momentum, volume_strength
