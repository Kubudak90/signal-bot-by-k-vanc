"""
KDJ Indicator (Stochastic with J line)
Kıvanç Özbilgiç

Stochastic'in geliştirilmiş versiyonu - J line eklendi
"""

import pandas as pd
from typing import Tuple
from .kivanc_base import stochastic, sma


def kdj(high: pd.Series, low: pd.Series, close: pd.Series,
        k_period: int = 9, d_period: int = 3, smooth_k: int = 3) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    KDJ Indicator (Stochastic with J line)

    K line: Fast stochastic
    D line: Signal line
    J line: 3*K - 2*D (leading indicator)

    Parameters:
    -----------
    high, low, close : pd.Series
        OHLC data
    k_period : int
        K period (default 9)
    d_period : int
        D period (default 3)
    smooth_k : int
        K smoothing period (default 3)

    Returns:
    --------
    k : pd.Series
        K line (fast stochastic)
    d : pd.Series
        D line (signal)
    j : pd.Series
        J line (leading indicator)
    """
    # Calculate K and D using base stochastic
    k, d = stochastic(high, low, close, k_period, d_period, smooth_k)

    # Calculate J line
    # J = 3*K - 2*D
    j = 3 * k - 2 * d

    return k, d, j


def kdj_signal(k: pd.Series, d: pd.Series, j: pd.Series,
               oversold: float = 20,
               overbought: float = 80) -> pd.Series:
    """
    Generate trading signals from KDJ

    Parameters:
    -----------
    k, d, j : pd.Series
        KDJ lines
    oversold : float
        Oversold level (default 20)
    overbought : float
        Overbought level (default 80)

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=k.index)

    # BUY: K crosses above D in oversold area, or J bounces from oversold
    buy_condition = (
        ((k > d) & (k.shift(1) <= d.shift(1)) & (k < oversold)) |  # K/D crossover in oversold
        ((j > oversold) & (j.shift(1) <= oversold))                 # J bounces from oversold
    )

    # SELL: K crosses below D in overbought area, or J falls from overbought
    sell_condition = (
        ((k < d) & (k.shift(1) >= d.shift(1)) & (k > overbought)) |  # K/D crossunder in overbought
        ((j < overbought) & (j.shift(1) >= overbought))               # J falls from overbought
    )

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal


def kdj_advanced(high: pd.Series, low: pd.Series, close: pd.Series,
                 k_period: int = 9) -> Tuple[pd.Series, pd.Series, pd.Series, pd.Series]:
    """
    Advanced KDJ with divergence detection

    Returns:
    --------
    k, d, j : pd.Series
        KDJ lines
    divergence : pd.Series
        1: Bullish divergence, -1: Bearish divergence, 0: None
    """
    k, d, j = kdj(high, low, close, k_period)

    # Simple divergence detection
    divergence = pd.Series(0, index=close.index)

    lookback = 14

    for i in range(lookback, len(close)):
        # Bullish divergence: price makes lower low, but K makes higher low
        if (close.iloc[i] < close.iloc[i-lookback] and
            k.iloc[i] > k.iloc[i-lookback] and
            k.iloc[i] < 30):
            divergence.iloc[i] = 1

        # Bearish divergence: price makes higher high, but K makes lower high
        if (close.iloc[i] > close.iloc[i-lookback] and
            k.iloc[i] < k.iloc[i-lookback] and
            k.iloc[i] > 70):
            divergence.iloc[i] = -1

    return k, d, j, divergence
