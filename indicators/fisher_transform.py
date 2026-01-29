"""
Fisher Transform
John Ehlers / Kıvanç Özbilgiç

Transforms prices to Gaussian normal distribution for better extremes detection
"""

import pandas as pd
import numpy as np
from typing import Tuple


def fisher_transform(high: pd.Series,
                     low: pd.Series,
                     period: int = 10) -> Tuple[pd.Series, pd.Series]:
    """
    Fisher Transform

    Converts prices to Gaussian distribution for sharper turning points

    Parameters:
    -----------
    high : pd.Series
        High prices
    low : pd.Series
        Low prices
    period : int
        Period for normalization (default 10)

    Returns:
    --------
    fisher : pd.Series
        Fisher Transform values
    trigger : pd.Series
        Trigger line (previous Fisher value)
    """
    # Median price
    median = (high + low) / 2

    # Normalize to -1 to +1
    min_low = low.rolling(window=period).min()
    max_high = high.rolling(window=period).max()

    value1 = (median - min_low) / (max_high - min_low + 0.0001)
    value1 = value1.clip(0.001, 0.999)  # Avoid extremes

    # Transform to range
    value2 = 2 * (value1 - 0.5)

    # Apply Fisher Transform
    n = len(median)
    fisher = np.zeros(n)
    value3 = np.zeros(n)

    for i in range(1, n):
        # Smooth the input
        value3[i] = 0.33 * value2.iloc[i] + 0.67 * value3[i-1]

        # Fisher Transform
        fisher[i] = 0.5 * np.log((1 + value3[i]) / (1 - value3[i] + 0.0001)) + 0.5 * fisher[i-1]

    fisher_series = pd.Series(fisher, index=median.index)
    trigger = fisher_series.shift(1)

    return fisher_series, trigger


def fisher_transform_signal(fisher: pd.Series, trigger: pd.Series) -> pd.Series:
    """
    Generate trading signals from Fisher Transform

    Parameters:
    -----------
    fisher : pd.Series
        Fisher Transform values
    trigger : pd.Series
        Trigger line

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=fisher.index)

    # BUY: Fisher crosses above trigger
    buy_condition = (
        (fisher > trigger) &
        (fisher.shift(1) <= trigger.shift(1))
    )

    # SELL: Fisher crosses below trigger
    sell_condition = (
        (fisher < trigger) &
        (fisher.shift(1) >= trigger.shift(1))
    )

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal


def fisher_transform_zero_cross(fisher: pd.Series) -> pd.Series:
    """
    Generate signals from zero line crossovers

    Returns:
    --------
    signal : pd.Series
        1 for BUY (cross above zero), -1 for SELL (cross below zero), 0 for HOLD
    """
    signal = pd.Series(0, index=fisher.index)

    # BUY: Fisher crosses above zero
    signal[(fisher > 0) & (fisher.shift(1) <= 0)] = 1

    # SELL: Fisher crosses below zero
    signal[(fisher < 0) & (fisher.shift(1) >= 0)] = -1

    return signal


def fisher_transform_extreme_signal(fisher: pd.Series,
                                    threshold_high: float = 2.0,
                                    threshold_low: float = -2.0) -> pd.Series:
    """
    Generate signals from extreme levels

    Parameters:
    -----------
    fisher : pd.Series
        Fisher Transform values
    threshold_high : float
        Overbought threshold (default 2.0)
    threshold_low : float
        Oversold threshold (default -2.0)

    Returns:
    --------
    signal : pd.Series
        1 for BUY (exit oversold), -1 for SELL (exit overbought), 0 for HOLD
    """
    signal = pd.Series(0, index=fisher.index)

    # BUY: Exit from oversold
    buy_condition = (fisher > threshold_low) & (fisher.shift(1) <= threshold_low)

    # SELL: Exit from overbought
    sell_condition = (fisher < threshold_high) & (fisher.shift(1) >= threshold_high)

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal


def fisher_transform_advanced(fisher: pd.Series,
                              trigger: pd.Series) -> Tuple[pd.Series, pd.Series]:
    """
    Advanced Fisher Transform analysis

    Returns:
    --------
    momentum : pd.Series
        Fisher momentum
    zone : pd.Series
        -2: Strong oversold, -1: Oversold, 0: Neutral, 1: Overbought, 2: Strong overbought
    """
    # Momentum
    momentum = fisher.diff()

    # Zones
    zone = pd.Series(0, index=fisher.index)

    # Strong oversold
    zone[fisher < -2.5] = -2

    # Oversold
    zone[(fisher >= -2.5) & (fisher < -1.5)] = -1

    # Overbought
    zone[(fisher > 1.5) & (fisher <= 2.5)] = 1

    # Strong overbought
    zone[fisher > 2.5] = 2

    return momentum, zone
