"""
Normalized QQE (Quantitative Qualitative Estimation)
Glaz / Kıvanç Özbilgiç

RSI tabanlı normalize edilmiş trend ve momentum indikatörü
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import rsi, ema, atr


def qqe_calculation(close: pd.Series,
                    rsi_period: int = 14,
                    smoothing_factor: int = 5,
                    qqe_factor: float = 4.236) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    QQE (Quantitative Qualitative Estimation)

    Smoothed RSI with volatility bands

    Parameters:
    -----------
    close : pd.Series
        Close prices
    rsi_period : int
        RSI period (default 14)
    smoothing_factor : int
        Smoothing factor for RSI (default 5)
    qqe_factor : float
        QQE multiplier (default 4.236)

    Returns:
    --------
    qqe_line : pd.Series
        QQE line (smoothed RSI)
    qqe_long : pd.Series
        QQE long level
    qqe_short : pd.Series
        QQE short level
    """
    # Calculate RSI
    rsi_val = rsi(close, rsi_period)

    # Smooth RSI
    rsi_ma = ema(rsi_val, smoothing_factor)

    # Calculate ATR of RSI
    rsi_diff = rsi_val.diff().abs()
    rsi_atr = ema(rsi_diff, 2 * rsi_period - 1)

    # QQE bands
    dar = ema(rsi_atr, 2 * rsi_period - 1) * qqe_factor

    # Initialize arrays
    n = len(close)
    qqe_long = np.zeros(n)
    qqe_short = np.zeros(n)

    for i in range(1, n):
        # Long level
        if rsi_ma.iloc[i] > qqe_long[i - 1]:
            qqe_long[i] = rsi_ma.iloc[i] - dar.iloc[i]
        else:
            qqe_long[i] = rsi_ma.iloc[i] + dar.iloc[i]

        if rsi_ma.iloc[i - 1] > qqe_long[i - 1]:
            qqe_long[i] = max(qqe_long[i], qqe_long[i - 1])

        # Short level
        if rsi_ma.iloc[i] < qqe_short[i - 1]:
            qqe_short[i] = rsi_ma.iloc[i] + dar.iloc[i]
        else:
            qqe_short[i] = rsi_ma.iloc[i] - dar.iloc[i]

        if rsi_ma.iloc[i - 1] < qqe_short[i - 1]:
            qqe_short[i] = min(qqe_short[i], qqe_short[i - 1])

    qqe_long_series = pd.Series(qqe_long, index=close.index)
    qqe_short_series = pd.Series(qqe_short, index=close.index)

    return rsi_ma, qqe_long_series, qqe_short_series


def normalized_qqe(close: pd.Series,
                   rsi_period: int = 14,
                   smoothing_factor: int = 5,
                   qqe_factor: float = 4.236,
                   threshold: int = 10) -> Tuple[pd.Series, pd.Series, pd.Series, pd.Series]:
    """
    Normalized QQE Indicator

    QQE with normalized output (0-100 range)

    Parameters:
    -----------
    close : pd.Series
        Close prices
    rsi_period : int
        RSI period (default 14)
    smoothing_factor : int
        Smoothing factor (default 5)
    qqe_factor : float
        QQE multiplier (default 4.236)
    threshold : int
        Threshold for overbought/oversold (default 10)

    Returns:
    --------
    qqe : pd.Series
        Normalized QQE values (0-100)
    qqe_line : pd.Series
        QQE line (smoothed RSI)
    trend : pd.Series
        1 for uptrend, -1 for downtrend
    signal_line : pd.Series
        Signal line (50 level)
    """
    # Calculate QQE
    rsi_ma, qqe_long, qqe_short = qqe_calculation(
        close, rsi_period, smoothing_factor, qqe_factor
    )

    # Determine trend
    trend = pd.Series(0, index=close.index)
    trend[rsi_ma > qqe_long] = 1   # Uptrend
    trend[rsi_ma < qqe_short] = -1  # Downtrend

    # Normalize to 0-100
    qqe_normalized = rsi_ma.copy()

    # Signal line at 50
    signal_line = pd.Series(50, index=close.index)

    return qqe_normalized, rsi_ma, trend, signal_line


def normalized_qqe_signal(qqe: pd.Series,
                          trend: pd.Series,
                          threshold_high: int = 70,
                          threshold_low: int = 30) -> pd.Series:
    """
    Generate trading signals from Normalized QQE

    Parameters:
    -----------
    qqe : pd.Series
        Normalized QQE values
    trend : pd.Series
        Trend direction
    threshold_high : int
        Overbought threshold (default 70)
    threshold_low : int
        Oversold threshold (default 30)

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=qqe.index)

    # BUY: Trend changes to up in oversold zone
    buy_condition = (
        (trend == 1) &
        (trend.shift(1) == -1) &
        (qqe < threshold_low)
    )

    # SELL: Trend changes to down in overbought zone
    sell_condition = (
        (trend == -1) &
        (trend.shift(1) == 1) &
        (qqe > threshold_high)
    )

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal


def normalized_qqe_fast_signal(qqe: pd.Series, signal_line: pd.Series) -> pd.Series:
    """
    Fast QQE signals based on 50-level crossover

    Returns:
    --------
    signal : pd.Series
        1 for BUY (cross above 50), -1 for SELL (cross below 50), 0 for HOLD
    """
    signal = pd.Series(0, index=qqe.index)

    # BUY: QQE crosses above 50
    buy_condition = (qqe > 50) & (qqe.shift(1) <= 50)
    signal[buy_condition] = 1

    # SELL: QQE crosses below 50
    sell_condition = (qqe < 50) & (qqe.shift(1) >= 50)
    signal[sell_condition] = -1

    return signal


def normalized_qqe_advanced(qqe: pd.Series,
                            trend: pd.Series) -> Tuple[pd.Series, pd.Series]:
    """
    Advanced QQE analysis with momentum and zones

    Returns:
    --------
    momentum : pd.Series
        QQE momentum (rate of change)
    zone : pd.Series
        -2: Strong oversold, -1: Oversold, 0: Neutral, 1: Overbought, 2: Strong overbought
    """
    # Momentum
    momentum = qqe.diff()

    # Zones
    zone = pd.Series(0, index=qqe.index)

    # Strong oversold
    zone[qqe < 20] = -2

    # Oversold
    zone[(qqe >= 20) & (qqe < 30)] = -1

    # Overbought
    zone[(qqe > 70) & (qqe <= 80)] = 1

    # Strong overbought
    zone[qqe > 80] = 2

    return momentum, zone


def qqe_crosses(qqe_line: pd.Series,
                qqe_long: pd.Series,
                qqe_short: pd.Series) -> Tuple[pd.Series, pd.Series]:
    """
    Detect QQE line crosses with long/short levels

    Returns:
    --------
    long_cross : pd.Series
        1 when QQE crosses above long level (bullish)
    short_cross : pd.Series
        1 when QQE crosses below short level (bearish)
    """
    long_cross = pd.Series(0, index=qqe_line.index)
    short_cross = pd.Series(0, index=qqe_line.index)

    # Long cross: QQE crosses above long level
    long_cross[(qqe_line > qqe_long) & (qqe_line.shift(1) <= qqe_long.shift(1))] = 1

    # Short cross: QQE crosses below short level
    short_cross[(qqe_line < qqe_short) & (qqe_line.shift(1) >= qqe_short.shift(1))] = 1

    return long_cross, short_cross
