"""
OTO TREND (Optimized Trend Tracker)
Kıvanç Özbilgiç

Linear regression ve trend çizgisi kombinasyonu
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import sma


def oto_trend(close: pd.Series, period: int = 144, n: int = 5) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    OTO TREND Indicator

    Linear regression tabanlı trend takip indikatörü.

    Parameters:
    -----------
    close : pd.Series
        Close prices
    period : int
        Trend period (default 144)
    n : int
        Shift period (default 5)

    Returns:
    --------
    ust : pd.Series
        Upper trend line
    alt : pd.Series
        Lower trend line
    v : pd.Series
        Middle trend value
    """
    length = len(close)

    # Initialize arrays
    per = np.zeros(length)
    yi = np.zeros(length)
    y = np.zeros(length)
    u = np.zeros(length)
    ust = np.zeros(length)
    alt = np.zeros(length)
    v = np.zeros(length)

    for i in range(period, length):
        # Calculate Cum(1) which is just the index
        cum1 = period

        # Per calculation: Pe = 1c = Cum(1)
        per[i] = cum1

        # Yi calculation: Yi = LastValue(Cum(1)-n) - Pe*1c = Cum(1)
        yi[i] = (cum1 - n) - per[i] * cum1

        # Y calculation: Y = LastValue(Cum(1)-n) - Cum(1)
        y[i] = (cum1 - n) - cum1

        # Linear regression slope calculation
        # LinRegSlope(ref(C,-n), Pe)
        if i >= period + n:
            # Get the data points
            x_vals = np.arange(period)
            y_vals = close.iloc[i-period-n:i-n].values

            if len(y_vals) == period:
                # Calculate slope using least squares
                x_mean = np.mean(x_vals)
                y_mean = np.mean(y_vals)

                numerator = np.sum((x_vals - x_mean) * (y_vals - y_mean))
                denominator = np.sum((x_vals - x_mean) ** 2)

                if denominator != 0:
                    slope = numerator / denominator
                    u[i] = slope * per[i]

        # ust calculation: ust = LastValue(highestsince(1,y1=0, -y1*(ref(C,-n)-u)))
        # This is a complex calculation - simplified version:
        if i >= period + n:
            lookback = close.iloc[i-n] if i >= n else close.iloc[i]
            ust[i] = lookback - u[i]

            # Find highest since condition
            for j in range(max(0, i-period), i):
                if y[j] == 0:
                    val = -y[j] * (close.iloc[i-n] if i >= n else close.iloc[i] - u[i])
                    if val > ust[i]:
                        ust[i] = val

        # alt calculation: alt = LastValue(highestsince(1,y1=0, -y1*(u-ref(C,-n))))
        if i >= period + n:
            lookback = close.iloc[i-n] if i >= n else close.iloc[i]
            alt[i] = u[i] - lookback

            # Find highest since condition
            for j in range(max(0, i-period), i):
                if y[j] == 0:
                    val = -y[j] * (u[i] - (close.iloc[i-n] if i >= n else close.iloc[i]))
                    if val > alt[i]:
                        alt[i] = val

        # v calculation: cross((-y1*(u-alt)),c)
        # This is trend middle line
        if i > 0:
            v[i] = -y[i] * (u[i] - alt[i])

    ust_series = pd.Series(ust, index=close.index)
    alt_series = pd.Series(alt, index=close.index)
    v_series = pd.Series(v, index=close.index)

    return ust_series, alt_series, v_series


def oto_trend_simple(close: pd.Series, period: int = 144, n: int = 5) -> Tuple[pd.Series, pd.Series]:
    """
    Simplified OTO TREND using linear regression

    Parameters:
    -----------
    close : pd.Series
        Close prices
    period : int
        Trend period (default 144)
    n : int
        Shift period (default 5)

    Returns:
    --------
    trend_line : pd.Series
        Main trend line
    direction : pd.Series
        Trend direction (1 for up, -1 for down)
    """
    # Calculate linear regression
    trend_line = pd.Series(index=close.index, dtype=float)

    for i in range(period, len(close)):
        # Linear regression over period
        x = np.arange(period)
        y = close.iloc[i-period:i].values

        # Fit line
        coeffs = np.polyfit(x, y, 1)
        slope = coeffs[0]
        intercept = coeffs[1]

        # Trend line value at current point
        trend_line.iloc[i] = slope * (period - 1) + intercept

    # Determine direction
    direction = pd.Series(0, index=close.index)
    direction[close > trend_line] = 1   # Uptrend
    direction[close < trend_line] = -1  # Downtrend

    return trend_line, direction


def oto_trend_signal(close: pd.Series, trend_line: pd.Series, direction: pd.Series) -> pd.Series:
    """
    Generate trading signals from OTO TREND

    Parameters:
    -----------
    close : pd.Series
        Close prices
    trend_line : pd.Series
        OTO trend line
    direction : pd.Series
        Trend direction

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=close.index)

    # BUY: Price crosses above trend line
    buy_condition = (
        (direction == 1) &
        (direction.shift(1) == -1)
    )

    # SELL: Price crosses below trend line
    sell_condition = (
        (direction == -1) &
        (direction.shift(1) == 1)
    )

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal
