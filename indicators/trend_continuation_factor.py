"""
Trend Continuation Factor (TCF)
M.H. Pee / Kıvanç Özbilgiç

Measures trend strength and continuation probability
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import ema


def trend_continuation_factor(close: pd.Series,
                               period: int = 35,
                               smoothing: int = 3) -> Tuple[pd.Series, pd.Series]:
    """
    Trend Continuation Factor

    Calculates the likelihood of trend continuation based on
    directional movement and volatility.

    Parameters:
    -----------
    close : pd.Series
        Close prices
    period : int
        Calculation period (default 35)
    smoothing : int
        Smoothing period (default 3)

    Returns:
    --------
    tcf : pd.Series
        TCF values (-100 to +100)
    tcf_smooth : pd.Series
        Smoothed TCF
    """
    # Calculate price changes
    price_change = close.diff()

    # Positive and negative changes
    positive_change = pd.Series(0.0, index=close.index)
    negative_change = pd.Series(0.0, index=close.index)

    positive_change[price_change > 0] = price_change[price_change > 0]
    negative_change[price_change < 0] = -price_change[price_change < 0]

    # Sum over period
    positive_sum = positive_change.rolling(window=period).sum()
    negative_sum = negative_change.rolling(window=period).sum()

    # TCF calculation
    total = positive_sum + negative_sum
    tcf = ((positive_sum - negative_sum) / total) * 100
    tcf = tcf.fillna(0)

    # Smooth TCF
    tcf_smooth = ema(tcf, smoothing)

    return tcf, tcf_smooth


def tcf_signal(tcf: pd.Series,
               threshold_high: float = 20.0,
               threshold_low: float = -20.0) -> pd.Series:
    """
    Generate trading signals from TCF

    Parameters:
    -----------
    tcf : pd.Series
        TCF values
    threshold_high : float
        Bullish threshold (default 20.0)
    threshold_low : float
        Bearish threshold (default -20.0)

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=tcf.index)

    # BUY: TCF crosses above bullish threshold
    buy_condition = (
        (tcf > threshold_high) &
        (tcf.shift(1) <= threshold_high)
    )

    # SELL: TCF crosses below bearish threshold
    sell_condition = (
        (tcf < threshold_low) &
        (tcf.shift(1) >= threshold_low)
    )

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal


def tcf_zero_cross_signal(tcf: pd.Series) -> pd.Series:
    """
    Generate signals from TCF zero line crossovers

    Returns:
    --------
    signal : pd.Series
        1 for BUY (cross above zero), -1 for SELL (cross below zero), 0 for HOLD
    """
    signal = pd.Series(0, index=tcf.index)

    # BUY: TCF crosses above zero
    signal[(tcf > 0) & (tcf.shift(1) <= 0)] = 1

    # SELL: TCF crosses below zero
    signal[(tcf < 0) & (tcf.shift(1) >= 0)] = -1

    return signal


def tcf_trend_strength(tcf: pd.Series) -> pd.Series:
    """
    Calculate trend strength from TCF

    Returns:
    --------
    strength : pd.Series
        -3: Very strong down, -2: Strong down, -1: Weak down,
        0: No trend, 1: Weak up, 2: Strong up, 3: Very strong up
    """
    strength = pd.Series(0, index=tcf.index)

    # Very strong uptrend
    strength[tcf > 60] = 3

    # Strong uptrend
    strength[(tcf > 40) & (tcf <= 60)] = 2

    # Weak uptrend
    strength[(tcf > 20) & (tcf <= 40)] = 1

    # Weak downtrend
    strength[(tcf < -20) & (tcf >= -40)] = -1

    # Strong downtrend
    strength[(tcf < -40) & (tcf >= -60)] = -2

    # Very strong downtrend
    strength[tcf < -60] = -3

    return strength


def tcf_advanced(tcf: pd.Series,
                 tcf_smooth: pd.Series) -> Tuple[pd.Series, pd.Series]:
    """
    Advanced TCF analysis

    Returns:
    --------
    momentum : pd.Series
        TCF momentum (rate of change)
    divergence : pd.Series
        Divergence between TCF and smoothed TCF
    """
    # Momentum
    momentum = tcf.diff()

    # Divergence
    divergence = tcf - tcf_smooth

    return momentum, divergence


def tcf_with_confirmation(tcf: pd.Series,
                          close: pd.Series,
                          confirmation_period: int = 3) -> pd.Series:
    """
    TCF signals with price confirmation

    Returns:
    --------
    signal : pd.Series
        1 for confirmed BUY, -1 for confirmed SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=tcf.index)

    # BUY: TCF > 20 and price making higher highs
    for i in range(confirmation_period, len(close)):
        if tcf.iloc[i] > 20:
            # Check if making higher highs
            recent_high = close.iloc[i-confirmation_period:i].max()
            if close.iloc[i] >= recent_high:
                signal.iloc[i] = 1

        # SELL: TCF < -20 and price making lower lows
        elif tcf.iloc[i] < -20:
            # Check if making lower lows
            recent_low = close.iloc[i-confirmation_period:i].min()
            if close.iloc[i] <= recent_low:
                signal.iloc[i] = -1

    return signal
