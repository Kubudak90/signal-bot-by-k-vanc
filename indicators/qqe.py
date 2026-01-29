"""
QQE (Quantitative Qualitative Estimation)
Based on RSI with smoothing and dynamic thresholds

A momentum indicator that smooths RSI and adds dynamic levels
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import rsi, ema


def qqe(close: pd.Series,
        rsi_period: int = 14,
        smoothing: int = 5,
        qqe_factor: float = 4.236,
        threshold: int = 10) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    QQE (Quantitative Qualitative Estimation)

    Smooths RSI and creates dynamic trailing levels for better signals.

    Parameters:
    -----------
    close : pd.Series
        Close prices
    rsi_period : int
        RSI calculation period (default 14)
    smoothing : int
        RSI smoothing period (default 5)
    qqe_factor : float
        QQE factor for threshold bands (default 4.236, Fibonacci number)
    threshold : int
        Fast QQE threshold (default 10)

    Returns:
    --------
    qqe_line : pd.Series
        Smoothed RSI line
    qqe_signal : pd.Series
        QQE trailing signal line
    fast_qqe : pd.Series
        Fast QQE indicator
    """
    # Calculate RSI
    rsi_values = rsi(close, rsi_period)

    # Smooth RSI
    rsi_ma = ema(rsi_values, smoothing)

    # Calculate ATR-like value for RSI
    rsi_atr = _rsi_atr(rsi_ma, smoothing)

    # QQE Trailing Line
    dar = rsi_atr * qqe_factor

    # Initialize arrays
    n = len(rsi_ma)
    long_band = pd.Series(0.0, index=close.index)
    short_band = pd.Series(0.0, index=close.index)
    trend = pd.Series(1, index=close.index)
    qqe_signal = pd.Series(0.0, index=close.index)

    # Calculate bands
    for i in range(1, n):
        # Long band (support)
        long_band.iloc[i] = rsi_ma.iloc[i] - dar.iloc[i]
        if rsi_ma.iloc[i-1] > long_band.iloc[i-1]:
            long_band.iloc[i] = max(long_band.iloc[i], long_band.iloc[i-1])

        # Short band (resistance)
        short_band.iloc[i] = rsi_ma.iloc[i] + dar.iloc[i]
        if rsi_ma.iloc[i-1] < short_band.iloc[i-1]:
            short_band.iloc[i] = min(short_band.iloc[i], short_band.iloc[i-1])

        # Determine trend
        if rsi_ma.iloc[i] > short_band.iloc[i-1]:
            trend.iloc[i] = 1
        elif rsi_ma.iloc[i] < long_band.iloc[i-1]:
            trend.iloc[i] = -1
        else:
            trend.iloc[i] = trend.iloc[i-1]

        # QQE Signal Line
        if trend.iloc[i] == 1:
            qqe_signal.iloc[i] = long_band.iloc[i]
        else:
            qqe_signal.iloc[i] = short_band.iloc[i]

    # Fast QQE (difference between RSI MA and QQE signal)
    fast_qqe = rsi_ma - qqe_signal

    return rsi_ma, qqe_signal, fast_qqe


def _rsi_atr(rsi_ma: pd.Series, period: int) -> pd.Series:
    """
    Calculate ATR-like value for RSI

    Parameters:
    -----------
    rsi_ma : pd.Series
        Smoothed RSI values
    period : int
        Calculation period

    Returns:
    --------
    rsi_atr : pd.Series
        RSI ATR values
    """
    # Calculate absolute change in RSI
    rsi_change = rsi_ma.diff().abs()

    # Smooth the changes (like Wilder's smoothing for ATR)
    rsi_atr = ema(rsi_change, period * 2 - 1)

    return rsi_atr


def qqe_signal_generate(qqe_line: pd.Series,
                        qqe_signal: pd.Series,
                        fast_qqe: pd.Series,
                        threshold: float = 10.0) -> pd.Series:
    """
    Generate trading signals from QQE

    Parameters:
    -----------
    qqe_line : pd.Series
        QQE line (smoothed RSI)
    qqe_signal : pd.Series
        QQE signal line
    fast_qqe : pd.Series
        Fast QQE (difference)
    threshold : float
        Zero-line threshold for fast QQE

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=qqe_line.index)

    # Method 1: QQE line crosses signal line
    qqe_cross_up = (qqe_line > qqe_signal) & (qqe_line.shift(1) <= qqe_signal.shift(1))
    qqe_cross_down = (qqe_line < qqe_signal) & (qqe_line.shift(1) >= qqe_signal.shift(1))

    # Method 2: Fast QQE crosses zero with threshold
    fast_cross_up = (fast_qqe > threshold) & (fast_qqe.shift(1) <= threshold)
    fast_cross_down = (fast_qqe < -threshold) & (fast_qqe.shift(1) >= -threshold)

    # Combine signals (both methods must agree)
    signal[qqe_cross_up & (fast_qqe > 0)] = 1
    signal[qqe_cross_down & (fast_qqe < 0)] = -1

    return signal


def qqe_zero_cross_signal(fast_qqe: pd.Series) -> pd.Series:
    """
    Simple zero-line cross signal for Fast QQE

    Returns:
    --------
    signal : pd.Series
        1 for BUY (cross above zero), -1 for SELL (cross below zero)
    """
    signal = pd.Series(0, index=fast_qqe.index)

    signal[(fast_qqe > 0) & (fast_qqe.shift(1) <= 0)] = 1
    signal[(fast_qqe < 0) & (fast_qqe.shift(1) >= 0)] = -1

    return signal


def qqe_multi_timeframe(close: pd.Series,
                        short_period: int = 6,
                        long_period: int = 14) -> Tuple[pd.Series, pd.Series]:
    """
    Multi-timeframe QQE analysis

    Parameters:
    -----------
    close : pd.Series
        Close prices
    short_period : int
        Short RSI period
    long_period : int
        Long RSI period

    Returns:
    --------
    short_signal : pd.Series
        Short-term QQE signal
    long_signal : pd.Series
        Long-term QQE signal
    """
    # Short-term QQE
    qqe_s, signal_s, fast_s = qqe(close, short_period, 5, 4.236, 10)
    short_signal = qqe_zero_cross_signal(fast_s)

    # Long-term QQE
    qqe_l, signal_l, fast_l = qqe(close, long_period, 5, 4.236, 10)
    long_signal = qqe_zero_cross_signal(fast_l)

    return short_signal, long_signal


def qqe_advanced(qqe_line: pd.Series,
                 qqe_signal: pd.Series,
                 fast_qqe: pd.Series) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Advanced QQE analysis

    Returns:
    --------
    histogram : pd.Series
        QQE line - QQE signal
    momentum : pd.Series
        Fast QQE momentum (rate of change)
    trend_strength : pd.Series
        Distance from 50 level (trend strength)
    """
    # Histogram
    histogram = qqe_line - qqe_signal

    # Momentum
    momentum = fast_qqe.diff()

    # Trend strength (distance from neutral 50)
    trend_strength = (qqe_line - 50).abs()

    return histogram, momentum, trend_strength


def qqe_overbought_oversold(qqe_line: pd.Series,
                            overbought: float = 70.0,
                            oversold: float = 30.0) -> pd.Series:
    """
    Identify overbought/oversold conditions

    Returns:
    --------
    condition : pd.Series
        1 for overbought, -1 for oversold, 0 for neutral
    """
    condition = pd.Series(0, index=qqe_line.index)

    condition[qqe_line > overbought] = 1
    condition[qqe_line < oversold] = -1

    return condition


def qqe_divergence(close: pd.Series,
                   qqe_line: pd.Series,
                   lookback: int = 60) -> Tuple[pd.Series, pd.Series]:
    """
    Detect divergences between price and QQE

    Returns:
    --------
    bullish_div : pd.Series
        Bullish divergence signals
    bearish_div : pd.Series
        Bearish divergence signals
    """
    from .rsi_divergence import detect_divergence

    bullish_div, bearish_div = detect_divergence(
        close, qqe_line, lookback, pivot_bars=5
    )

    return bullish_div, bearish_div
