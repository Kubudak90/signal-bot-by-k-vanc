"""
Inverse Fisher Transform RSI
John Ehlers / Kıvanç Özbilgiç

Applies Inverse Fisher Transform to RSI for clearer overbought/oversold
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import rsi, ema


def inverse_fisher_transform(value: pd.Series) -> pd.Series:
    """
    Inverse Fisher Transform

    Transforms values to range -1 to +1 with sharp transitions

    Parameters:
    -----------
    value : pd.Series
        Input values

    Returns:
    --------
    transformed : pd.Series
        Transformed values (-1 to +1)
    """
    # Inverse Fisher Transform formula
    transformed = (np.exp(2 * value) - 1) / (np.exp(2 * value) + 1)

    return transformed


def inverse_fisher_rsi(close: pd.Series,
                       rsi_period: int = 5,
                       wma_period: int = 9) -> Tuple[pd.Series, pd.Series]:
    """
    Inverse Fisher Transform RSI

    Applies inverse Fisher transform to smoothed RSI for sharper signals

    Parameters:
    -----------
    close : pd.Series
        Close prices
    rsi_period : int
        RSI period (default 5 - fast for scalping)
    wma_period : int
        WMA smoothing period (default 9)

    Returns:
    --------
    if_rsi : pd.Series
        Inverse Fisher RSI values (-1 to +1)
    rsi_values : pd.Series
        Original RSI values
    """
    # Calculate RSI
    rsi_values = rsi(close, rsi_period)

    # Normalize RSI to -1 to +1
    v1 = 0.1 * (rsi_values - 50)

    # Smooth with WMA
    weights = np.arange(1, wma_period + 1)
    v2 = pd.Series(index=close.index, dtype=float)

    for i in range(wma_period - 1, len(v1)):
        v2.iloc[i] = np.average(v1.iloc[i - wma_period + 1:i + 1], weights=weights)

    # Apply Inverse Fisher Transform
    if_rsi = inverse_fisher_transform(v2)

    return if_rsi, rsi_values


def inverse_fisher_rsi_signal(if_rsi: pd.Series) -> pd.Series:
    """
    Generate trading signals from Inverse Fisher RSI

    Parameters:
    -----------
    if_rsi : pd.Series
        Inverse Fisher RSI values

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=if_rsi.index)

    # BUY: Crosses above -0.5 (exit oversold)
    buy_condition = (
        (if_rsi > -0.5) &
        (if_rsi.shift(1) <= -0.5)
    )

    # SELL: Crosses below 0.5 (exit overbought)
    sell_condition = (
        (if_rsi < 0.5) &
        (if_rsi.shift(1) >= 0.5)
    )

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal


def inverse_fisher_rsi_zero_cross(if_rsi: pd.Series) -> pd.Series:
    """
    Generate signals from zero line crossovers

    Returns:
    --------
    signal : pd.Series
        1 for BUY (cross above zero), -1 for SELL (cross below zero), 0 for HOLD
    """
    signal = pd.Series(0, index=if_rsi.index)

    # BUY: Crosses above zero
    signal[(if_rsi > 0) & (if_rsi.shift(1) <= 0)] = 1

    # SELL: Crosses below zero
    signal[(if_rsi < 0) & (if_rsi.shift(1) >= 0)] = -1

    return signal


def inverse_fisher_rsi_extreme_signal(if_rsi: pd.Series) -> pd.Series:
    """
    Generate signals from extreme values

    Returns:
    --------
    signal : pd.Series
        2 for strong BUY, 1 for BUY, -1 for SELL, -2 for strong SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=if_rsi.index)

    # Strong BUY: Exit from extreme oversold (<-0.9)
    strong_buy = (if_rsi > -0.9) & (if_rsi.shift(1) <= -0.9)
    signal[strong_buy] = 2

    # BUY: Exit from oversold (<-0.5)
    buy = (if_rsi > -0.5) & (if_rsi.shift(1) <= -0.5) & ~strong_buy
    signal[buy] = 1

    # Strong SELL: Exit from extreme overbought (>0.9)
    strong_sell = (if_rsi < 0.9) & (if_rsi.shift(1) >= 0.9)
    signal[strong_sell] = -2

    # SELL: Exit from overbought (>0.5)
    sell = (if_rsi < 0.5) & (if_rsi.shift(1) >= 0.5) & ~strong_sell
    signal[sell] = -1

    return signal


def inverse_fisher_rsi_advanced(if_rsi: pd.Series) -> Tuple[pd.Series, pd.Series]:
    """
    Advanced Inverse Fisher RSI analysis

    Returns:
    --------
    momentum : pd.Series
        IF-RSI momentum
    zone : pd.Series
        -2: Extreme oversold, -1: Oversold, 0: Neutral, 1: Overbought, 2: Extreme overbought
    """
    # Momentum
    momentum = if_rsi.diff()

    # Zones
    zone = pd.Series(0, index=if_rsi.index)

    # Extreme oversold
    zone[if_rsi < -0.9] = -2

    # Oversold
    zone[(if_rsi >= -0.9) & (if_rsi < -0.5)] = -1

    # Overbought
    zone[(if_rsi > 0.5) & (if_rsi <= 0.9)] = 1

    # Extreme overbought
    zone[if_rsi > 0.9] = 2

    return momentum, zone
