"""
ROCx (Rate of Change Extended)
Kıvanç Özbilgiç

Enhanced ROC with multiple timeframes and smoothing
"""

import pandas as pd
import numpy as np
from typing import Tuple, List
from .kivanc_base import ema, sma


def roc(close: pd.Series, period: int) -> pd.Series:
    """
    Rate of Change

    ROC = ((Close - Close[period]) / Close[period]) * 100

    Parameters:
    -----------
    close : pd.Series
        Close prices
    period : int
        ROC period

    Returns:
    --------
    roc : pd.Series
        Rate of change values
    """
    roc_val = ((close - close.shift(period)) / close.shift(period)) * 100
    return roc_val


def rocx(close: pd.Series,
         short_period: int = 5,
         medium_period: int = 10,
         long_period: int = 20,
         smoothing: int = 3) -> Tuple[pd.Series, pd.Series, pd.Series, pd.Series]:
    """
    ROCx - Multi-timeframe Rate of Change

    Calculates ROC on multiple timeframes and creates composite

    Parameters:
    -----------
    close : pd.Series
        Close prices
    short_period : int
        Short ROC period (default 5)
    medium_period : int
        Medium ROC period (default 10)
    long_period : int
        Long ROC period (default 20)
    smoothing : int
        Smoothing period (default 3)

    Returns:
    --------
    roc_short : pd.Series
        Short-term ROC
    roc_medium : pd.Series
        Medium-term ROC
    roc_long : pd.Series
        Long-term ROC
    roc_composite : pd.Series
        Smoothed composite ROC
    """
    # Calculate ROCs
    roc_short = roc(close, short_period)
    roc_medium = roc(close, medium_period)
    roc_long = roc(close, long_period)

    # Composite (weighted average)
    roc_composite = (roc_short * 0.5 + roc_medium * 0.3 + roc_long * 0.2)

    # Smooth composite
    roc_composite = sma(roc_composite, smoothing)

    return roc_short, roc_medium, roc_long, roc_composite


def rocx_signal(roc_composite: pd.Series,
                threshold_high: float = 5.0,
                threshold_low: float = -5.0) -> pd.Series:
    """
    Generate trading signals from ROCx

    Parameters:
    -----------
    roc_composite : pd.Series
        Composite ROC values
    threshold_high : float
        Overbought threshold (default 5.0)
    threshold_low : float
        Oversold threshold (default -5.0)

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=roc_composite.index)

    # BUY: ROC crosses above zero OR exits oversold
    buy_zero_cross = (roc_composite > 0) & (roc_composite.shift(1) <= 0)
    buy_oversold_exit = (roc_composite > threshold_low) & (roc_composite.shift(1) <= threshold_low)

    # SELL: ROC crosses below zero OR exits overbought
    sell_zero_cross = (roc_composite < 0) & (roc_composite.shift(1) >= 0)
    sell_overbought_exit = (roc_composite < threshold_high) & (roc_composite.shift(1) >= threshold_high)

    signal[buy_zero_cross | buy_oversold_exit] = 1
    signal[sell_zero_cross | sell_overbought_exit] = -1

    return signal


def rocx_momentum_signal(roc_short: pd.Series,
                         roc_medium: pd.Series,
                         roc_long: pd.Series) -> pd.Series:
    """
    Momentum-based signals when all ROCs align

    Returns:
    --------
    signal : pd.Series
        2 for strong BUY, 1 for BUY, -1 for SELL, -2 for strong SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=roc_short.index)

    # Strong BUY: All ROCs positive and increasing
    strong_buy = (
        (roc_short > 0) & (roc_medium > 0) & (roc_long > 0) &
        (roc_short > roc_short.shift(1)) &
        (roc_medium > roc_medium.shift(1))
    )

    # BUY: At least 2 ROCs positive
    buy = (
        ((roc_short > 0) & (roc_medium > 0)) |
        ((roc_short > 0) & (roc_long > 0)) |
        ((roc_medium > 0) & (roc_long > 0))
    ) & ~strong_buy

    # Strong SELL: All ROCs negative and decreasing
    strong_sell = (
        (roc_short < 0) & (roc_medium < 0) & (roc_long < 0) &
        (roc_short < roc_short.shift(1)) &
        (roc_medium < roc_medium.shift(1))
    )

    # SELL: At least 2 ROCs negative
    sell = (
        ((roc_short < 0) & (roc_medium < 0)) |
        ((roc_short < 0) & (roc_long < 0)) |
        ((roc_medium < 0) & (roc_long < 0))
    ) & ~strong_sell

    signal[strong_buy] = 2
    signal[buy] = 1
    signal[sell] = -1
    signal[strong_sell] = -2

    return signal


def rocx_advanced(roc_composite: pd.Series) -> Tuple[pd.Series, pd.Series]:
    """
    Advanced ROCx analysis

    Returns:
    --------
    acceleration : pd.Series
        ROC acceleration (rate of change of ROC)
    zone : pd.Series
        -2: Strong oversold, -1: Oversold, 0: Neutral, 1: Overbought, 2: Strong overbought
    """
    # Acceleration
    acceleration = roc_composite.diff()

    # Zones
    zone = pd.Series(0, index=roc_composite.index)

    # Strong oversold
    zone[roc_composite < -10] = -2

    # Oversold
    zone[(roc_composite >= -10) & (roc_composite < -5)] = -1

    # Overbought
    zone[(roc_composite > 5) & (roc_composite <= 10)] = 1

    # Strong overbought
    zone[roc_composite > 10] = 2

    return acceleration, zone
