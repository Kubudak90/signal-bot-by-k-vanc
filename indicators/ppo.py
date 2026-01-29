"""
PPO (Percentage Price Oscillator)
Kıvanç Özbilgiç

MACD in percentage form - better for comparing across different price levels
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import ema


def ppo(close: pd.Series,
        fast_period: int = 12,
        slow_period: int = 26,
        signal_period: int = 9) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Percentage Price Oscillator (PPO)

    Like MACD but in percentage terms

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

    Returns:
    --------
    ppo_line : pd.Series
        PPO line (percentage)
    signal_line : pd.Series
        Signal line
    histogram : pd.Series
        PPO histogram
    """
    # Calculate EMAs
    fast_ema = ema(close, fast_period)
    slow_ema = ema(close, slow_period)

    # PPO line (in percentage)
    ppo_line = ((fast_ema - slow_ema) / slow_ema) * 100

    # Signal line
    signal_line = ema(ppo_line, signal_period)

    # Histogram
    histogram = ppo_line - signal_line

    return ppo_line, signal_line, histogram


def ppo_signal(ppo_line: pd.Series,
               signal_line: pd.Series) -> pd.Series:
    """
    Generate trading signals from PPO

    Parameters:
    -----------
    ppo_line : pd.Series
        PPO line
    signal_line : pd.Series
        Signal line

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=ppo_line.index)

    # BUY: PPO crosses above signal line
    buy_condition = (
        (ppo_line > signal_line) &
        (ppo_line.shift(1) <= signal_line.shift(1))
    )

    # SELL: PPO crosses below signal line
    sell_condition = (
        (ppo_line < signal_line) &
        (ppo_line.shift(1) >= signal_line.shift(1))
    )

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal


def ppo_zero_cross_signal(ppo_line: pd.Series) -> pd.Series:
    """
    Generate signals from zero line crossovers

    Returns:
    --------
    signal : pd.Series
        1 for BUY (cross above zero), -1 for SELL (cross below zero), 0 for HOLD
    """
    signal = pd.Series(0, index=ppo_line.index)

    # BUY: PPO crosses above zero
    signal[(ppo_line > 0) & (ppo_line.shift(1) <= 0)] = 1

    # SELL: PPO crosses below zero
    signal[(ppo_line < 0) & (ppo_line.shift(1) >= 0)] = -1

    return signal


def ppo_divergence(ppo_line: pd.Series,
                   close: pd.Series,
                   lookback: int = 60) -> Tuple[pd.Series, pd.Series]:
    """
    Detect divergences between PPO and price

    Returns:
    --------
    bullish_div : pd.Series
        Bullish divergence signals
    bearish_div : pd.Series
        Bearish divergence signals
    """
    from .rsi_divergence import detect_divergence

    bullish_div, bearish_div = detect_divergence(
        close, ppo_line, lookback, pivot_bars=5
    )

    return bullish_div, bearish_div


def ppo_fast_scalping(close: pd.Series,
                      fast_period: int = 3,
                      slow_period: int = 10,
                      signal_period: int = 16) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Fast PPO for scalping

    Uses faster periods for quick entries/exits

    Returns:
    --------
    ppo_line : pd.Series
        Fast PPO line
    signal_line : pd.Series
        Signal line
    histogram : pd.Series
        Histogram
    """
    return ppo(close, fast_period, slow_period, signal_period)


def ppo_advanced(ppo_line: pd.Series,
                 signal_line: pd.Series,
                 histogram: pd.Series) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Advanced PPO analysis

    Returns:
    --------
    momentum : pd.Series
        PPO momentum
    histogram_momentum : pd.Series
        Histogram momentum (color changes)
    trend : pd.Series
        1 for bullish, -1 for bearish, 0 for neutral
    """
    # Momentum
    momentum = ppo_line.diff()

    # Histogram momentum
    histogram_momentum = histogram.diff()

    # Trend
    trend = pd.Series(0, index=ppo_line.index)
    trend[(ppo_line > signal_line) & (ppo_line > 0)] = 1   # Strong bullish
    trend[(ppo_line < signal_line) & (ppo_line < 0)] = -1  # Strong bearish

    return momentum, histogram_momentum, trend
