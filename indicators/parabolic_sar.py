"""
Parabolic SAR (Stop and Reverse)
J. Welles Wilder

Trend-following indicator that provides entry/exit points and trailing stops
"""

import pandas as pd
import numpy as np
from typing import Tuple


def parabolic_sar(high: pd.Series,
                  low: pd.Series,
                  close: pd.Series,
                  af_start: float = 0.02,
                  af_increment: float = 0.02,
                  af_max: float = 0.20) -> Tuple[pd.Series, pd.Series]:
    """
    Parabolic SAR (Stop and Reverse)

    Provides trailing stop levels that follow price trends.
    SAR flips when price crosses it, indicating trend reversal.

    Parameters:
    -----------
    high : pd.Series
        High prices
    low : pd.Series
        Low prices
    close : pd.Series
        Close prices
    af_start : float
        Starting acceleration factor (default 0.02)
    af_increment : float
        AF increment on new extreme (default 0.02)
    af_max : float
        Maximum AF (default 0.20)

    Returns:
    --------
    sar : pd.Series
        SAR values (stop levels)
    trend : pd.Series
        Trend direction (1 for up, -1 for down)
    """
    n = len(close)
    sar = pd.Series(0.0, index=close.index)
    trend = pd.Series(1, index=close.index)
    af = af_start
    ep = high.iloc[0]  # Extreme point

    # Initialize first SAR
    sar.iloc[0] = low.iloc[0]

    for i in range(1, n):
        # Update SAR
        sar.iloc[i] = sar.iloc[i-1] + af * (ep - sar.iloc[i-1])

        # Check for trend reversal
        if trend.iloc[i-1] == 1:  # Uptrend
            # SAR should not be above prior two lows
            sar.iloc[i] = min(sar.iloc[i], low.iloc[i-1])
            if i > 1:
                sar.iloc[i] = min(sar.iloc[i], low.iloc[i-2])

            # Check for reversal (price breaks SAR)
            if low.iloc[i] < sar.iloc[i]:
                # Reverse to downtrend
                trend.iloc[i] = -1
                sar.iloc[i] = ep  # SAR becomes the extreme point
                ep = low.iloc[i]
                af = af_start
            else:
                # Continue uptrend
                trend.iloc[i] = 1
                # Update EP if new high
                if high.iloc[i] > ep:
                    ep = high.iloc[i]
                    af = min(af + af_increment, af_max)

        else:  # Downtrend
            # SAR should not be below prior two highs
            sar.iloc[i] = max(sar.iloc[i], high.iloc[i-1])
            if i > 1:
                sar.iloc[i] = max(sar.iloc[i], high.iloc[i-2])

            # Check for reversal (price breaks SAR)
            if high.iloc[i] > sar.iloc[i]:
                # Reverse to uptrend
                trend.iloc[i] = 1
                sar.iloc[i] = ep  # SAR becomes the extreme point
                ep = high.iloc[i]
                af = af_start
            else:
                # Continue downtrend
                trend.iloc[i] = -1
                # Update EP if new low
                if low.iloc[i] < ep:
                    ep = low.iloc[i]
                    af = min(af + af_increment, af_max)

    return sar, trend


def parabolic_sar_signal(close: pd.Series,
                         sar: pd.Series,
                         trend: pd.Series) -> pd.Series:
    """
    Generate trading signals from Parabolic SAR

    Parameters:
    -----------
    close : pd.Series
        Close prices
    sar : pd.Series
        SAR values
    trend : pd.Series
        Trend direction

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=close.index)

    # BUY: Trend changes to uptrend
    signal[(trend == 1) & (trend.shift(1) == -1)] = 1

    # SELL: Trend changes to downtrend
    signal[(trend == -1) & (trend.shift(1) == 1)] = -1

    return signal


def parabolic_sar_stop_loss(close: pd.Series,
                            sar: pd.Series,
                            trend: pd.Series) -> pd.Series:
    """
    Get stop loss levels from SAR

    Returns:
    --------
    stop_loss : pd.Series
        Current stop loss level
    """
    # SAR itself is the stop loss
    return sar


def parabolic_sar_distance(close: pd.Series,
                           sar: pd.Series) -> Tuple[pd.Series, pd.Series]:
    """
    Calculate distance to SAR

    Returns:
    --------
    distance : pd.Series
        Absolute distance to SAR
    distance_pct : pd.Series
        Distance as percentage
    """
    distance = (close - sar).abs()
    distance_pct = (distance / close * 100).fillna(0)

    return distance, distance_pct


def parabolic_sar_advanced(close: pd.Series,
                           sar: pd.Series,
                           trend: pd.Series) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Advanced Parabolic SAR analysis

    Returns:
    --------
    trend_duration : pd.Series
        Bars in current trend
    acceleration : pd.Series
        SAR acceleration (rate of change)
    distance_ratio : pd.Series
        Ratio of current distance to average
    """
    # Trend duration
    trend_duration = pd.Series(0, index=close.index)
    count = 0
    for i in range(1, len(trend)):
        if trend.iloc[i] == trend.iloc[i-1]:
            count += 1
        else:
            count = 1
        trend_duration.iloc[i] = count

    # Acceleration (SAR rate of change)
    acceleration = sar.diff().abs()

    # Distance ratio
    distance, _ = parabolic_sar_distance(close, sar)
    avg_distance = distance.rolling(20).mean()
    distance_ratio = (distance / avg_distance).fillna(1)

    return trend_duration, acceleration, distance_ratio


def parabolic_sar_with_filter(high: pd.Series,
                              low: pd.Series,
                              close: pd.Series,
                              filter_sma_period: int = 50) -> pd.Series:
    """
    Parabolic SAR with trend filter

    Only take signals in direction of longer-term trend.

    Parameters:
    -----------
    high : pd.Series
        High prices
    low : pd.Series
        Low prices
    close : pd.Series
        Close prices
    filter_sma_period : int
        SMA period for trend filter (default 50)

    Returns:
    --------
    signal : pd.Series
        Filtered signals
    """
    sar, trend = parabolic_sar(high, low, close)
    signal = parabolic_sar_signal(close, sar, trend)

    # Trend filter
    sma = close.rolling(window=filter_sma_period).mean()
    long_term_trend = pd.Series(0, index=close.index)
    long_term_trend[close > sma] = 1
    long_term_trend[close < sma] = -1

    # Filter signals
    filtered_signal = pd.Series(0, index=close.index)
    filtered_signal[(signal == 1) & (long_term_trend == 1)] = 1
    filtered_signal[(signal == -1) & (long_term_trend == -1)] = -1

    return filtered_signal


def parabolic_sar_trailing_profit(close: pd.Series,
                                  sar: pd.Series,
                                  trend: pd.Series,
                                  entry_price: float) -> Tuple[pd.Series, pd.Series]:
    """
    Calculate trailing profit using SAR

    Parameters:
    -----------
    close : pd.Series
        Close prices
    sar : pd.Series
        SAR values
    trend : pd.Series
        Trend direction
    entry_price : float
        Entry price

    Returns:
    --------
    profit : pd.Series
        Current profit
    protected_profit : pd.Series
        Profit protected by SAR stop
    """
    # Current profit
    profit = close - entry_price

    # Protected profit (difference between current price and SAR)
    protected_profit = pd.Series(0.0, index=close.index)
    protected_profit[trend == 1] = close[trend == 1] - sar[trend == 1]
    protected_profit[trend == -1] = sar[trend == -1] - close[trend == -1]

    return profit, protected_profit


def parabolic_sar_optimized(high: pd.Series,
                            low: pd.Series,
                            close: pd.Series,
                            volatility_adjusted: bool = True) -> Tuple[pd.Series, pd.Series]:
    """
    Optimized Parabolic SAR with volatility adjustment

    Parameters:
    -----------
    high : pd.Series
        High prices
    low : pd.Series
        Low prices
    close : pd.Series
        Close prices
    volatility_adjusted : bool
        Adjust AF based on volatility (default True)

    Returns:
    --------
    sar : pd.Series
        SAR values
    trend : pd.Series
        Trend direction
    """
    if volatility_adjusted:
        # Calculate ATR-based volatility
        from .kivanc_base import atr
        atr_val = atr(high, low, close, 14)
        avg_atr = atr_val.rolling(50).mean()

        # Adjust AF parameters based on volatility
        # Higher volatility = slower AF to avoid whipsaws
        volatility_ratio = (atr_val / avg_atr).fillna(1)

        af_start = 0.02 / volatility_ratio.iloc[-1]
        af_increment = 0.02 / volatility_ratio.iloc[-1]
        af_max = 0.20 / volatility_ratio.iloc[-1]
    else:
        af_start = 0.02
        af_increment = 0.02
        af_max = 0.20

    return parabolic_sar(high, low, close, af_start, af_increment, af_max)
