"""
Wave Trend Oscillator
LazyBear / Kıvanç Özbilgiç

Momentum ve trend yönünü gösteren osilatör
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import ema


def wave_trend(high: pd.Series, low: pd.Series, close: pd.Series,
               channel_length: int = 10, average_length: int = 21) -> Tuple[pd.Series, pd.Series]:
    """
    Wave Trend Oscillator

    Parameters:
    -----------
    high, low, close : pd.Series
        OHLC data
    channel_length : int
        Channel period
    average_length : int
        Average period

    Returns:
    --------
    wt1 : pd.Series
        Wave Trend 1 (main line)
    wt2 : pd.Series
        Wave Trend 2 (signal line)
    """
    # Average Price
    ap = (high + low + close) / 3

    # ESA (Exponential Simple Average)
    esa = ema(ap, channel_length)

    # Absolute difference
    d = ema((ap - esa).abs(), channel_length)

    # CI (Commodity Index)
    ci = (ap - esa) / (0.015 * d)

    # Wave Trend 1 (main line)
    wt1 = ema(ci, average_length)

    # Wave Trend 2 (signal line - SMA of wt1)
    wt2 = wt1.rolling(window=4).mean()

    return wt1, wt2


def wave_trend_signal(wt1: pd.Series, wt2: pd.Series,
                      overbought: float = 60,
                      oversold: float = -60) -> pd.Series:
    """
    Generate trading signals from Wave Trend

    Parameters:
    -----------
    wt1 : pd.Series
        Wave Trend 1 (main line)
    wt2 : pd.Series
        Wave Trend 2 (signal line)
    overbought : float
        Overbought level (default 60)
    oversold : float
        Oversold level (default -60)

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=wt1.index)

    # BUY: WT1 crosses above WT2 in oversold area
    buy_condition = (
        (wt1 > wt2) &
        (wt1.shift(1) <= wt2.shift(1)) &
        (wt1 < oversold)
    )

    # SELL: WT1 crosses below WT2 in overbought area
    sell_condition = (
        (wt1 < wt2) &
        (wt1.shift(1) >= wt2.shift(1)) &
        (wt1 > overbought)
    )

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal


def wave_trend_advanced(high: pd.Series, low: pd.Series, close: pd.Series,
                        channel_length: int = 10,
                        average_length: int = 21) -> Tuple[pd.Series, pd.Series, pd.Series, pd.Series]:
    """
    Advanced Wave Trend with divergence detection

    Returns:
    --------
    wt1 : pd.Series
        Wave Trend 1
    wt2 : pd.Series
        Wave Trend 2
    signal : pd.Series
        Trading signal
    divergence : pd.Series
        1: Bullish divergence, -1: Bearish divergence, 0: None
    """
    wt1, wt2 = wave_trend(high, low, close, channel_length, average_length)

    # Trading signal
    signal = wave_trend_signal(wt1, wt2)

    # Simple divergence detection
    # Bullish divergence: price makes lower low, but WT1 makes higher low
    # Bearish divergence: price makes higher high, but WT1 makes lower high
    divergence = pd.Series(0, index=close.index)

    # Look back period for divergence
    lookback = 14

    for i in range(lookback, len(close)):
        # Bullish divergence check
        recent_low_price = close.iloc[i-lookback:i+1].min()
        recent_low_wt1 = wt1.iloc[i-lookback:i+1].min()

        if (close.iloc[i] <= recent_low_price and
            wt1.iloc[i] > recent_low_wt1 and
            wt1.iloc[i] < -40):
            divergence.iloc[i] = 1

        # Bearish divergence check
        recent_high_price = close.iloc[i-lookback:i+1].max()
        recent_high_wt1 = wt1.iloc[i-lookback:i+1].max()

        if (close.iloc[i] >= recent_high_price and
            wt1.iloc[i] < recent_high_wt1 and
            wt1.iloc[i] > 40):
            divergence.iloc[i] = -1

    return wt1, wt2, signal, divergence
