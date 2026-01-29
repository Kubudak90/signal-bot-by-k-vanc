"""
Trend Magic
Kıvanç Özbilgiç

ATR-based trend following indicator for scalping
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import atr, sma


def trend_magic(high: pd.Series,
                low: pd.Series,
                close: pd.Series,
                period: int = 5,
                multiplier: float = 1.0) -> Tuple[pd.Series, pd.Series]:
    """
    Trend Magic

    CCI-like ATR-based indicator for trend detection

    Parameters:
    -----------
    high : pd.Series
        High prices
    low : pd.Series
        Low prices
    close : pd.Series
        Close prices
    period : int
        Period (default 5 - fast for scalping)
    multiplier : float
        ATR multiplier (default 1.0)

    Returns:
    --------
    trend_line : pd.Series
        Trend magic line
    trend : pd.Series
        1 for uptrend, -1 for downtrend
    """
    # Calculate ATR
    atr_val = atr(high, low, close, period)

    # Calculate centers
    upper_band = low - atr_val * multiplier
    lower_band = high + atr_val * multiplier

    n = len(close)
    trend_line = np.zeros(n)
    trend = np.zeros(n)

    # Initialize
    trend_line[0] = close.iloc[0]
    trend[0] = 1

    for i in range(1, n):
        # Update trend line
        if trend[i-1] == 1:
            # Uptrend
            trend_line[i] = max(upper_band.iloc[i], trend_line[i-1])

            # Check for trend reversal
            if close.iloc[i] < trend_line[i]:
                trend[i] = -1
                trend_line[i] = min(lower_band.iloc[i], trend_line[i-1])
            else:
                trend[i] = 1
        else:
            # Downtrend
            trend_line[i] = min(lower_band.iloc[i], trend_line[i-1])

            # Check for trend reversal
            if close.iloc[i] > trend_line[i]:
                trend[i] = 1
                trend_line[i] = max(upper_band.iloc[i], trend_line[i-1])
            else:
                trend[i] = -1

    trend_line_series = pd.Series(trend_line, index=close.index)
    trend_series = pd.Series(trend, index=close.index)

    return trend_line_series, trend_series


def trend_magic_signal(trend: pd.Series) -> pd.Series:
    """
    Generate trading signals from Trend Magic

    Parameters:
    -----------
    trend : pd.Series
        Trend direction

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=trend.index)

    # BUY: Trend changes to up
    buy_condition = (trend == 1) & (trend.shift(1) == -1)

    # SELL: Trend changes to down
    sell_condition = (trend == -1) & (trend.shift(1) == 1)

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal


def trend_magic_with_confirmation(close: pd.Series,
                                  trend_line: pd.Series,
                                  trend: pd.Series,
                                  confirmation_bars: int = 2) -> pd.Series:
    """
    Generate signals with confirmation

    Returns:
    --------
    signal : pd.Series
        1 for confirmed BUY, -1 for confirmed SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=trend.index)

    # Count consecutive bars in same trend
    n = len(trend)
    for i in range(confirmation_bars, n):
        # Check if trend held for confirmation_bars
        recent_trend = trend.iloc[i - confirmation_bars:i + 1]

        if all(recent_trend == 1) and trend.iloc[i - confirmation_bars - 1] == -1:
            # Confirmed uptrend
            signal.iloc[i] = 1
        elif all(recent_trend == -1) and trend.iloc[i - confirmation_bars - 1] == 1:
            # Confirmed downtrend
            signal.iloc[i] = -1

    return signal


def trend_magic_advanced(close: pd.Series,
                        trend_line: pd.Series,
                        trend: pd.Series) -> Tuple[pd.Series, pd.Series]:
    """
    Advanced Trend Magic analysis

    Returns:
    --------
    distance : pd.Series
        Distance from price to trend line (percentage)
    strength : pd.Series
        Trend strength (consecutive bars in same direction)
    """
    # Distance
    distance = ((close - trend_line) / trend_line) * 100

    # Strength (consecutive bars)
    n = len(trend)
    strength = pd.Series(0, index=trend.index)

    count = 0
    for i in range(1, n):
        if trend.iloc[i] == trend.iloc[i-1]:
            count += 1
        else:
            count = 1
        strength.iloc[i] = count

    return distance, strength
