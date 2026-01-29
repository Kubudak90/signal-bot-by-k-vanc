"""
Center of Gravity Oscillator
John Ehlers / Kıvanç Özbilgiç

Fiyat hareketinin momentum merkezini gösterir
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import sma


def center_of_gravity(close: pd.Series, period: int = 10) -> pd.Series:
    """
    Center of Gravity Oscillator

    Fiyat hareketinin "ağırlık merkezi"ni hesaplar.
    Negatif değerler yukarı momentum, pozitif değerler aşağı momentum gösterir.

    Parameters:
    -----------
    close : pd.Series
        Close prices
    period : int
        Calculation period

    Returns:
    --------
    cog : pd.Series
        Center of Gravity value
    """
    n = len(close)
    cog = np.zeros(n)

    for i in range(period, n):
        num = 0.0
        den = 0.0

        for j in range(period):
            price = close.iloc[i - j]
            weight = period - j

            num += (weight * price)
            den += price

        if den != 0:
            cog[i] = -num / den
        else:
            cog[i] = 0.0

    cog_series = pd.Series(cog, index=close.index)

    # Set initial values to NaN
    cog_series.iloc[:period] = np.nan

    return cog_series


def center_of_gravity_signal(cog: pd.Series, threshold: float = 0.0) -> pd.Series:
    """
    Generate trading signals from Center of Gravity

    Parameters:
    -----------
    cog : pd.Series
        Center of Gravity values
    threshold : float
        Zero-line threshold (default 0.0)

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=cog.index)

    # BUY: COG crosses above zero (upward momentum)
    buy_condition = (
        (cog > threshold) &
        (cog.shift(1) <= threshold)
    )

    # SELL: COG crosses below zero (downward momentum)
    sell_condition = (
        (cog < threshold) &
        (cog.shift(1) >= threshold)
    )

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal


def center_of_gravity_advanced(close: pd.Series,
                                period: int = 10,
                                signal_period: int = 3) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Advanced Center of Gravity with signal line

    Returns:
    --------
    cog : pd.Series
        Center of Gravity main line
    signal_line : pd.Series
        Signal line (SMA of COG)
    signal : pd.Series
        Trading signal (crossover based)
    """
    cog = center_of_gravity(close, period)

    # Signal line (smoothed COG)
    signal_line = sma(cog, signal_period)

    # Trading signal based on crossover
    signal = pd.Series(0, index=close.index)

    # BUY: COG crosses above signal line
    buy_condition = (
        (cog > signal_line) &
        (cog.shift(1) <= signal_line.shift(1))
    )

    # SELL: COG crosses below signal line
    sell_condition = (
        (cog < signal_line) &
        (cog.shift(1) >= signal_line.shift(1))
    )

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return cog, signal_line, signal
