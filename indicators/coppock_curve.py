"""
Coppock Curve
Edwin Coppock / Kıvanç Özbilgiç

Long-term trend reversal indicator
Originally designed for monthly data, adapted for any timeframe
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import wma


def rate_of_change(close: pd.Series, period: int) -> pd.Series:
    """
    Rate of Change (ROC) indicator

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
    roc = ((close - close.shift(period)) / close.shift(period)) * 100
    return roc


def coppock_curve(close: pd.Series,
                  short_roc: int = 11,
                  long_roc: int = 14,
                  wma_period: int = 10) -> pd.Series:
    """
    Coppock Curve Indicator

    Sum of two ROC values smoothed by WMA.
    Originally designed to identify long-term buying opportunities.

    Parameters:
    -----------
    close : pd.Series
        Close prices
    short_roc : int
        Short ROC period (default 11)
    long_roc : int
        Long ROC period (default 14)
    wma_period : int
        WMA smoothing period (default 10)

    Returns:
    --------
    coppock : pd.Series
        Coppock Curve values
    """
    # Calculate ROC values
    roc_short = rate_of_change(close, short_roc)
    roc_long = rate_of_change(close, long_roc)

    # Sum of ROCs
    roc_sum = roc_short + roc_long

    # Smooth with WMA
    coppock = wma(roc_sum, wma_period)

    return coppock


def coppock_signal(coppock: pd.Series) -> pd.Series:
    """
    Generate trading signals from Coppock Curve

    Parameters:
    -----------
    coppock : pd.Series
        Coppock Curve values

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=coppock.index)

    # BUY: Coppock crosses above zero (bullish reversal)
    buy_condition = (coppock > 0) & (coppock.shift(1) <= 0)
    signal[buy_condition] = 1

    # SELL: Coppock crosses below zero (bearish reversal)
    sell_condition = (coppock < 0) & (coppock.shift(1) >= 0)
    signal[sell_condition] = -1

    return signal


def coppock_advanced(close: pd.Series,
                     coppock: pd.Series) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Advanced Coppock analysis with momentum and trend

    Returns:
    --------
    momentum : pd.Series
        Coppock momentum (rate of change of Coppock)
    trend : pd.Series
        1 for uptrend, -1 for downtrend, 0 for neutral
    signal_strength : pd.Series
        Signal strength (0-100)
    """
    # Momentum: Rate of change of Coppock itself
    momentum = coppock.diff()

    # Trend: Based on Coppock position
    trend = pd.Series(0, index=coppock.index)
    trend[coppock > 0] = 1   # Bullish
    trend[coppock < 0] = -1  # Bearish

    # Signal strength: Based on Coppock absolute value and momentum
    coppock_abs = coppock.abs()
    momentum_abs = momentum.abs()

    # Normalize to 0-100
    coppock_norm = (coppock_abs / coppock_abs.rolling(50).max()) * 50
    momentum_norm = (momentum_abs / momentum_abs.rolling(50).max()) * 50

    signal_strength = coppock_norm + momentum_norm
    signal_strength = signal_strength.fillna(0)

    return momentum, trend, signal_strength


def coppock_divergence(close: pd.Series,
                       coppock: pd.Series,
                       lookback: int = 60) -> Tuple[pd.Series, pd.Series]:
    """
    Detect divergences between price and Coppock Curve

    Returns:
    --------
    bullish_div : pd.Series
        Bullish divergence signals
    bearish_div : pd.Series
        Bearish divergence signals
    """
    from .rsi_divergence import detect_divergence

    bullish_div, bearish_div = detect_divergence(
        close, coppock, lookback, pivot_bars=5
    )

    return bullish_div, bearish_div


def coppock_buy_zones(coppock: pd.Series, threshold: float = -2.0) -> pd.Series:
    """
    Identify Coppock buy zones (deeply negative values)

    Parameters:
    -----------
    coppock : pd.Series
        Coppock Curve values
    threshold : float
        Threshold for buy zone (default -2.0)

    Returns:
    --------
    buy_zone : pd.Series
        1 in buy zone, 0 otherwise
    """
    buy_zone = pd.Series(0, index=coppock.index)
    buy_zone[coppock < threshold] = 1

    return buy_zone
