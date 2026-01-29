"""
Accelerator Oscillator (AC)
Bill Williams / Kıvanç Özbilgiç

Measures acceleration/deceleration of momentum
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import sma
from .awesome_oscillator import awesome_oscillator


def accelerator_oscillator(high: pd.Series,
                           low: pd.Series,
                           ao_period: int = 5) -> Tuple[pd.Series, pd.Series]:
    """
    Accelerator Oscillator

    AC = AO - SMA(AO, 5)

    Measures the acceleration of the Awesome Oscillator

    Parameters:
    -----------
    high : pd.Series
        High prices
    low : pd.Series
        Low prices
    ao_period : int
        Period for AO smoothing (default 5)

    Returns:
    --------
    ac : pd.Series
        Accelerator Oscillator values
    ao : pd.Series
        Awesome Oscillator values (for reference)
    """
    # Calculate Awesome Oscillator
    ao = awesome_oscillator(high, low)

    # Smooth AO
    ao_sma = sma(ao, ao_period)

    # AC = AO - SMA(AO)
    ac = ao - ao_sma

    return ac, ao


def accelerator_oscillator_signal(ac: pd.Series) -> pd.Series:
    """
    Generate trading signals from Accelerator Oscillator

    Signals based on:
    1. Zero line crossovers
    2. Color changes (direction reversals)

    Parameters:
    -----------
    ac : pd.Series
        Accelerator Oscillator values

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=ac.index)

    # BUY: AC crosses above zero OR turns green (increasing)
    buy_zero_cross = (ac > 0) & (ac.shift(1) <= 0)
    buy_color_change = (ac > ac.shift(1)) & (ac.shift(1) <= ac.shift(2))

    # SELL: AC crosses below zero OR turns red (decreasing)
    sell_zero_cross = (ac < 0) & (ac.shift(1) >= 0)
    sell_color_change = (ac < ac.shift(1)) & (ac.shift(1) >= ac.shift(2))

    signal[buy_zero_cross | buy_color_change] = 1
    signal[sell_zero_cross | sell_color_change] = -1

    return signal


def accelerator_oscillator_divergence(ac: pd.Series,
                                      close: pd.Series,
                                      lookback: int = 60) -> Tuple[pd.Series, pd.Series]:
    """
    Detect divergences between AC and price

    Returns:
    --------
    bullish_div : pd.Series
        Bullish divergence signals
    bearish_div : pd.Series
        Bearish divergence signals
    """
    from .rsi_divergence import detect_divergence

    bullish_div, bearish_div = detect_divergence(
        close, ac, lookback, pivot_bars=5
    )

    return bullish_div, bearish_div


def accelerator_oscillator_bar_count(ac: pd.Series) -> Tuple[pd.Series, pd.Series]:
    """
    Count consecutive green/red bars

    Useful for identifying strong momentum

    Returns:
    --------
    green_count : pd.Series
        Consecutive green bars count
    red_count : pd.Series
        Consecutive red bars count
    """
    n = len(ac)
    green_count = pd.Series(0, index=ac.index)
    red_count = pd.Series(0, index=ac.index)

    g_count = 0
    r_count = 0

    for i in range(1, n):
        # Green bar (increasing)
        if ac.iloc[i] > ac.iloc[i-1]:
            g_count += 1
            r_count = 0
            green_count.iloc[i] = g_count

        # Red bar (decreasing)
        elif ac.iloc[i] < ac.iloc[i-1]:
            r_count += 1
            g_count = 0
            red_count.iloc[i] = r_count

        else:
            g_count = 0
            r_count = 0

    return green_count, red_count


def accelerator_oscillator_advanced(ac: pd.Series,
                                    ao: pd.Series) -> Tuple[pd.Series, pd.Series]:
    """
    Advanced AC analysis

    Returns:
    --------
    acceleration : pd.Series
        Rate of acceleration (AC momentum)
    sync : pd.Series
        Sync status: 1 if AC and AO agree, -1 if disagree, 0 neutral
    """
    # Acceleration (rate of change of AC)
    acceleration = ac.diff()

    # Sync between AC and AO
    sync = pd.Series(0, index=ac.index)

    # Both positive and increasing
    sync[(ac > 0) & (ao > 0) & (ac > ac.shift(1))] = 1

    # Both negative and decreasing
    sync[(ac < 0) & (ao < 0) & (ac < ac.shift(1))] = 1

    # Disagreement
    sync[(ac > 0) & (ao < 0)] = -1
    sync[(ac < 0) & (ao > 0)] = -1

    return acceleration, sync
