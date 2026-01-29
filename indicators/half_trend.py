"""
Half Trend Indicator
Alex Orekhov (everget)

Trend değişimlerini tespit eden görsel indikatör
"""

import numpy as np
import pandas as pd
from typing import Tuple
from .kivanc_base import atr, sma


def half_trend(high: pd.Series, low: pd.Series, close: pd.Series,
               amplitude: int = 2, channel_deviation: float = 2.0) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Half Trend Indicator

    Trend değişimlerini tespit eder ve trend çizgisi sağlar.

    Parameters:
    -----------
    high, low, close : pd.Series
        OHLC data
    amplitude : int
        Genlik (lookback period)
    channel_deviation : float
        Kanal sapma çarpanı

    Returns:
    --------
    half_trend : pd.Series
        HalfTrend line
    direction : pd.Series
        Trend direction (1 for up, -1 for down)
    signal : pd.Series
        Trading signal (1 for BUY, -1 for SELL)
    """
    atr_val = atr(high, low, close, 100) / 2
    dev = channel_deviation * atr_val

    high_price = high.rolling(window=amplitude).max()
    low_price = low.rolling(window=amplitude).min()
    high_ma = sma(high, amplitude)
    low_ma = sma(low, amplitude)

    n = len(close)
    trend = np.zeros(n)
    ht = np.zeros(n)

    for i in range(amplitude, n):
        if i == amplitude:
            trend[i] = 1 if close.iloc[i] > low_ma.iloc[i] else -1
            ht[i] = (high_price.iloc[i] + low_price.iloc[i]) / 2
        else:
            next_trend = trend[i-1]

            if trend[i-1] == 1:
                ht[i] = max(ht[i-1], low_price.iloc[i])
                if close.iloc[i] < ht[i] - dev.iloc[i]:
                    next_trend = -1
                    ht[i] = (high_price.iloc[i] + low_price.iloc[i]) / 2
            else:
                ht[i] = min(ht[i-1], high_price.iloc[i])
                if close.iloc[i] > ht[i] + dev.iloc[i]:
                    next_trend = 1
                    ht[i] = (high_price.iloc[i] + low_price.iloc[i]) / 2

            trend[i] = next_trend

    ht_series = pd.Series(ht, index=close.index)
    direction_series = pd.Series(trend, index=close.index)

    # Generate signals on trend change
    signal = pd.Series(0, index=close.index)
    signal[direction_series > direction_series.shift(1)] = 1
    signal[direction_series < direction_series.shift(1)] = -1

    return ht_series, direction_series, signal


def half_trend_with_channels(high: pd.Series, low: pd.Series, close: pd.Series,
                              amplitude: int = 2,
                              channel_deviation: float = 2.0) -> Tuple[pd.Series, pd.Series, pd.Series, pd.Series, pd.Series]:
    """
    Half Trend with Upper/Lower Channels

    Parameters:
    -----------
    high, low, close : pd.Series
        OHLC data
    amplitude : int
        Amplitude
    channel_deviation : float
        Channel deviation

    Returns:
    --------
    half_trend : pd.Series
        HalfTrend line
    direction : pd.Series
        Trend direction
    signal : pd.Series
        Trading signal
    upper_channel : pd.Series
        Upper channel line
    lower_channel : pd.Series
        Lower channel line
    """
    atr_val = atr(high, low, close, 100) / 2
    dev = channel_deviation * atr_val

    high_price = high.rolling(window=amplitude).max()
    low_price = low.rolling(window=amplitude).min()
    high_ma = sma(high, amplitude)
    low_ma = sma(low, amplitude)

    n = len(close)
    trend = np.zeros(n)
    ht = np.zeros(n)
    channel_high = np.zeros(n)
    channel_low = np.zeros(n)

    for i in range(amplitude, n):
        if i == amplitude:
            trend[i] = 1 if close.iloc[i] > low_ma.iloc[i] else -1
            ht[i] = (high_price.iloc[i] + low_price.iloc[i]) / 2
        else:
            next_trend = trend[i-1]

            if trend[i-1] == 1:
                ht[i] = max(ht[i-1], low_price.iloc[i])
                if close.iloc[i] < ht[i] - dev.iloc[i]:
                    next_trend = -1
                    ht[i] = (high_price.iloc[i] + low_price.iloc[i]) / 2
            else:
                ht[i] = min(ht[i-1], high_price.iloc[i])
                if close.iloc[i] > ht[i] + dev.iloc[i]:
                    next_trend = 1
                    ht[i] = (high_price.iloc[i] + low_price.iloc[i]) / 2

            trend[i] = next_trend

        # Channel lines
        channel_high[i] = ht[i] + dev.iloc[i] if trend[i] == 1 else ht[i]
        channel_low[i] = ht[i] if trend[i] == 1 else ht[i] - dev.iloc[i]

    ht_series = pd.Series(ht, index=close.index)
    direction_series = pd.Series(trend, index=close.index)

    signal = pd.Series(0, index=close.index)
    signal[direction_series > direction_series.shift(1)] = 1
    signal[direction_series < direction_series.shift(1)] = -1

    return (ht_series, direction_series, signal,
            pd.Series(channel_high, index=close.index),
            pd.Series(channel_low, index=close.index))
