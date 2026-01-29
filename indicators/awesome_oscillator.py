"""
Awesome Oscillator (AO)
Bill Williams / Kıvanç Özbilgiç

Momentum indicator using median price and dual SMAs
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import sma


def awesome_oscillator(high: pd.Series,
                       low: pd.Series,
                       fast_period: int = 5,
                       slow_period: int = 34) -> pd.Series:
    """
    Awesome Oscillator

    AO = SMA(median price, 5) - SMA(median price, 34)

    Parameters:
    -----------
    high : pd.Series
        High prices
    low : pd.Series
        Low prices
    fast_period : int
        Fast SMA period (default 5)
    slow_period : int
        Slow SMA period (default 34)

    Returns:
    --------
    ao : pd.Series
        Awesome Oscillator values
    """
    # Median price
    median_price = (high + low) / 2

    # Calculate SMAs
    fast_sma = sma(median_price, fast_period)
    slow_sma = sma(median_price, slow_period)

    # AO
    ao = fast_sma - slow_sma

    return ao


def awesome_oscillator_signal(ao: pd.Series) -> pd.Series:
    """
    Generate trading signals from Awesome Oscillator

    Signals based on:
    1. Zero line crossovers
    2. Twin peaks (bullish/bearish)
    3. Saucer pattern

    Parameters:
    -----------
    ao : pd.Series
        Awesome Oscillator values

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=ao.index)

    # BUY: Zero line crossover (from below)
    buy_zero_cross = (ao > 0) & (ao.shift(1) <= 0)

    # SELL: Zero line crossover (from above)
    sell_zero_cross = (ao < 0) & (ao.shift(1) >= 0)

    # Saucer pattern (3 bars)
    # Bullish saucer: below zero, turning up
    bullish_saucer = (
        (ao < 0) &
        (ao > ao.shift(1)) &
        (ao.shift(1) < ao.shift(2))
    )

    # Bearish saucer: above zero, turning down
    bearish_saucer = (
        (ao > 0) &
        (ao < ao.shift(1)) &
        (ao.shift(1) > ao.shift(2))
    )

    signal[buy_zero_cross | bullish_saucer] = 1
    signal[sell_zero_cross | bearish_saucer] = -1

    return signal


def awesome_oscillator_twin_peaks(ao: pd.Series) -> Tuple[pd.Series, pd.Series]:
    """
    Detect twin peaks pattern in Awesome Oscillator

    Twin peaks: Two peaks/troughs with specific characteristics

    Returns:
    --------
    bullish_twin : pd.Series
        Bullish twin peaks signal
    bearish_twin : pd.Series
        Bearish twin peaks signal
    """
    bullish_twin = pd.Series(0, index=ao.index)
    bearish_twin = pd.Series(0, index=ao.index)

    n = len(ao)

    for i in range(10, n):
        # Look back for patterns
        recent_ao = ao.iloc[i-10:i+1]

        # Bullish twin peaks (below zero)
        if ao.iloc[i] < 0:
            # Find two troughs
            local_min = recent_ao.min()
            if ao.iloc[i] < local_min * 0.9:  # Current is not the lowest
                # Check if making higher low
                prev_trough_idx = recent_ao.idxmin()
                if ao.index.get_loc(ao.index[i]) > ao.index.get_loc(prev_trough_idx):
                    if ao.iloc[i] > recent_ao.loc[prev_trough_idx]:
                        bullish_twin.iloc[i] = 1

        # Bearish twin peaks (above zero)
        if ao.iloc[i] > 0:
            # Find two peaks
            local_max = recent_ao.max()
            if ao.iloc[i] > local_max * 0.9:  # Current is not the highest
                # Check if making lower high
                prev_peak_idx = recent_ao.idxmax()
                if ao.index.get_loc(ao.index[i]) > ao.index.get_loc(prev_peak_idx):
                    if ao.iloc[i] < recent_ao.loc[prev_peak_idx]:
                        bearish_twin.iloc[i] = 1

    return bullish_twin, bearish_twin


def awesome_oscillator_advanced(ao: pd.Series) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Advanced AO analysis

    Returns:
    --------
    momentum : pd.Series
        AO momentum (rate of change)
    trend : pd.Series
        1 for bullish, -1 for bearish, 0 for neutral
    color : pd.Series
        1 for green bars (increasing), -1 for red bars (decreasing)
    """
    # Momentum
    momentum = ao.diff()

    # Trend based on zero line
    trend = pd.Series(0, index=ao.index)
    trend[ao > 0] = 1   # Bullish
    trend[ao < 0] = -1  # Bearish

    # Color (bar direction)
    color = pd.Series(0, index=ao.index)
    color[ao > ao.shift(1)] = 1   # Green (increasing)
    color[ao < ao.shift(1)] = -1  # Red (decreasing)

    return momentum, trend, color
