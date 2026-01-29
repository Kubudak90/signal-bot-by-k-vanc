"""
RVI (Relative Volatility Index)
Donald Dorsey

Measures the direction of volatility using standard deviation
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import ema


def rvi(close: pd.Series,
        period: int = 10,
        std_period: int = 10) -> Tuple[pd.Series, pd.Series]:
    """
    Relative Volatility Index (RVI)

    Similar to RSI but uses standard deviation instead of price changes.
    Measures the direction of volatility.

    Parameters:
    -----------
    close : pd.Series
        Close prices
    period : int
        RVI calculation period (default 10)
    std_period : int
        Standard deviation period (default 10)

    Returns:
    --------
    rvi_value : pd.Series
        RVI values (0-100)
    rvi_signal : pd.Series
        Signal line (EMA of RVI)
    """
    # Calculate standard deviation
    std_dev = close.rolling(window=std_period).std()

    # Split into up and down moves based on close direction
    up_std = pd.Series(0.0, index=close.index)
    down_std = pd.Series(0.0, index=close.index)

    # When close goes up, use std_dev; when down, assign to down_std
    price_change = close.diff()
    up_std[price_change > 0] = std_dev[price_change > 0]
    down_std[price_change <= 0] = std_dev[price_change <= 0]

    # Calculate EMA of up and down standard deviations
    up_avg = ema(up_std, period)
    down_avg = ema(down_std, period)

    # RVI calculation (similar to RSI formula)
    rvi_value = 100 * up_avg / (up_avg + down_avg)
    rvi_value = rvi_value.fillna(50)

    # Signal line
    rvi_signal = ema(rvi_value, 14)

    return rvi_value, rvi_signal


def rvi_signal_generate(rvi_value: pd.Series,
                        rvi_signal: pd.Series,
                        overbought: float = 70.0,
                        oversold: float = 30.0) -> pd.Series:
    """
    Generate trading signals from RVI

    Parameters:
    -----------
    rvi_value : pd.Series
        RVI values
    rvi_signal : pd.Series
        RVI signal line
    overbought : float
        Overbought threshold (default 70)
    oversold : float
        Oversold threshold (default 30)

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=rvi_value.index)

    # Method 1: Crossover signals
    cross_up = (rvi_value > rvi_signal) & (rvi_value.shift(1) <= rvi_signal.shift(1))
    cross_down = (rvi_value < rvi_signal) & (rvi_value.shift(1) >= rvi_signal.shift(1))

    # Method 2: Overbought/oversold conditions
    in_oversold = rvi_value < oversold
    in_overbought = rvi_value > overbought

    # BUY: Cross up from oversold region
    signal[cross_up & (rvi_value.shift(1) < oversold + 10)] = 1

    # SELL: Cross down from overbought region
    signal[cross_down & (rvi_value.shift(1) > overbought - 10)] = -1

    return signal


def rvi_midline_cross(rvi_value: pd.Series,
                      midline: float = 50.0) -> pd.Series:
    """
    Generate signals from midline crossovers

    Returns:
    --------
    signal : pd.Series
        1 for BUY (cross above 50), -1 for SELL (cross below 50)
    """
    signal = pd.Series(0, index=rvi_value.index)

    signal[(rvi_value > midline) & (rvi_value.shift(1) <= midline)] = 1
    signal[(rvi_value < midline) & (rvi_value.shift(1) >= midline)] = -1

    return signal


def rvi_divergence(close: pd.Series,
                   rvi_value: pd.Series,
                   lookback: int = 60) -> Tuple[pd.Series, pd.Series]:
    """
    Detect divergences between price and RVI

    Returns:
    --------
    bullish_div : pd.Series
        Bullish divergence signals
    bearish_div : pd.Series
        Bearish divergence signals
    """
    from .rsi_divergence import detect_divergence

    bullish_div, bearish_div = detect_divergence(
        close, rvi_value, lookback, pivot_bars=5
    )

    return bullish_div, bearish_div


def rvi_zones(rvi_value: pd.Series) -> pd.Series:
    """
    Classify RVI into zones

    Returns:
    --------
    zone : pd.Series
        2: Strong bullish (>70)
        1: Bullish (50-70)
        0: Neutral (30-50)
        -1: Bearish (30-50)
        -2: Strong bearish (<30)
    """
    zone = pd.Series(0, index=rvi_value.index)

    zone[rvi_value > 70] = 2
    zone[(rvi_value > 50) & (rvi_value <= 70)] = 1
    zone[(rvi_value >= 30) & (rvi_value <= 50)] = 0
    zone[rvi_value < 30] = -1

    return zone


def rvi_advanced(rvi_value: pd.Series,
                 rvi_signal: pd.Series) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Advanced RVI analysis

    Returns:
    --------
    histogram : pd.Series
        RVI - Signal Line
    momentum : pd.Series
        RVI rate of change
    volatility_trend : pd.Series
        Direction of volatility (smoothed RVI momentum)
    """
    # Histogram
    histogram = rvi_value - rvi_signal

    # Momentum
    momentum = rvi_value.diff()

    # Volatility trend (smoothed momentum)
    volatility_trend = ema(momentum, 5)

    return histogram, momentum, volatility_trend


def rvi_multi_timeframe(close: pd.Series,
                        short_period: int = 10,
                        long_period: int = 20) -> Tuple[pd.Series, pd.Series]:
    """
    Multi-timeframe RVI analysis

    Returns:
    --------
    short_rvi : pd.Series
        Short-term RVI
    long_rvi : pd.Series
        Long-term RVI
    """
    short_rvi, _ = rvi(close, short_period, short_period)
    long_rvi, _ = rvi(close, long_period, long_period)

    return short_rvi, long_rvi


def rvi_confirmation(rvi_value: pd.Series,
                    close: pd.Series,
                    confirmation_bars: int = 3) -> pd.Series:
    """
    RVI signals with price confirmation

    Returns:
    --------
    signal : pd.Series
        1 for confirmed BUY, -1 for confirmed SELL
    """
    signal = pd.Series(0, index=rvi_value.index)

    # RVI trending up
    rvi_uptrend = rvi_value > rvi_value.shift(1)
    rvi_downtrend = rvi_value < rvi_value.shift(1)

    # Price confirmation
    for i in range(confirmation_bars, len(close)):
        # BUY: RVI rising + price making higher lows
        if rvi_uptrend.iloc[i]:
            recent_lows = close.iloc[i - confirmation_bars:i]
            if close.iloc[i] > recent_lows.min() * 1.001:  # Higher low
                signal.iloc[i] = 1

        # SELL: RVI falling + price making lower highs
        elif rvi_downtrend.iloc[i]:
            recent_highs = close.iloc[i - confirmation_bars:i]
            if close.iloc[i] < recent_highs.max() * 0.999:  # Lower high
                signal.iloc[i] = -1

    return signal
