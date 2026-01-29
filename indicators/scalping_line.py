"""
Scalping Line
Kıvanç Özbilgiç

Fast-moving average line for scalping quick price movements
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import ema, sma


def scalping_line(close: pd.Series,
                  period: int = 3,
                  smoothing: int = 2) -> pd.Series:
    """
    Scalping Line

    Fast-moving line for quick scalping entries/exits

    Parameters:
    -----------
    close : pd.Series
        Close prices
    period : int
        Line period (default 3 - very fast)
    smoothing : int
        Additional smoothing (default 2)

    Returns:
    --------
    line : pd.Series
        Scalping line values
    """
    # Fast EMA
    fast_line = ema(close, period)

    # Additional smoothing
    line = ema(fast_line, smoothing)

    return line


def scalping_line_signal(close: pd.Series, line: pd.Series) -> pd.Series:
    """
    Generate trading signals from Scalping Line

    Parameters:
    -----------
    close : pd.Series
        Close prices
    line : pd.Series
        Scalping line

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=close.index)

    # BUY: Price crosses above line
    buy_condition = (
        (close > line) &
        (close.shift(1) <= line.shift(1))
    )

    # SELL: Price crosses below line
    sell_condition = (
        (close < line) &
        (close.shift(1) >= line.shift(1))
    )

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal


def scalping_line_with_trend(close: pd.Series,
                             fast_period: int = 3,
                             slow_period: int = 8) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Scalping Line with trend filter

    Parameters:
    -----------
    close : pd.Series
        Close prices
    fast_period : int
        Fast line period (default 3)
    slow_period : int
        Slow line period for trend (default 8)

    Returns:
    --------
    fast_line : pd.Series
        Fast scalping line
    slow_line : pd.Series
        Slow trend line
    trend : pd.Series
        1 for uptrend, -1 for downtrend
    """
    fast_line = ema(close, fast_period)
    slow_line = ema(close, slow_period)

    trend = pd.Series(0, index=close.index)
    trend[fast_line > slow_line] = 1   # Uptrend
    trend[fast_line < slow_line] = -1  # Downtrend

    return fast_line, slow_line, trend


def scalping_line_filtered_signal(close: pd.Series,
                                  fast_line: pd.Series,
                                  slow_line: pd.Series,
                                  trend: pd.Series) -> pd.Series:
    """
    Generate filtered signals (only in trend direction)

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=close.index)

    # BUY: Price crosses above fast line AND uptrend
    buy_condition = (
        (close > fast_line) &
        (close.shift(1) <= fast_line.shift(1)) &
        (trend == 1)
    )

    # SELL: Price crosses below fast line AND downtrend
    sell_condition = (
        (close < fast_line) &
        (close.shift(1) >= fast_line.shift(1)) &
        (trend == -1)
    )

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal


def scalping_line_advanced(close: pd.Series,
                           line: pd.Series) -> Tuple[pd.Series, pd.Series]:
    """
    Advanced scalping line analysis

    Returns:
    --------
    distance : pd.Series
        Distance from price to line (percentage)
    momentum : pd.Series
        Line momentum (slope)
    """
    # Distance
    distance = ((close - line) / line) * 100

    # Momentum (line slope)
    momentum = line.diff()

    return distance, momentum
