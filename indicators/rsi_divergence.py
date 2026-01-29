"""
RSI Divergence
Kıvanç Özbilgiç

RSI ve fiyat arasındaki divergence (uyumsuzluk) tespiti
Reversal sinyalleri için güçlü bir gösterge
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import rsi


def find_pivots(series: pd.Series, left_bars: int = 5, right_bars: int = 5) -> Tuple[pd.Series, pd.Series]:
    """
    Find pivot highs and pivot lows in a series

    Parameters:
    -----------
    series : pd.Series
        Data series (price or indicator)
    left_bars : int
        Number of bars to the left
    right_bars : int
        Number of bars to the right

    Returns:
    --------
    pivot_highs : pd.Series
        1 where pivot high exists, 0 otherwise
    pivot_lows : pd.Series
        1 where pivot low exists, 0 otherwise
    """
    n = len(series)
    pivot_highs = pd.Series(0, index=series.index)
    pivot_lows = pd.Series(0, index=series.index)

    for i in range(left_bars, n - right_bars):
        # Check if current point is highest in the window
        window = series.iloc[i - left_bars:i + right_bars + 1]
        if series.iloc[i] == window.max():
            pivot_highs.iloc[i] = 1

        # Check if current point is lowest in the window
        if series.iloc[i] == window.min():
            pivot_lows.iloc[i] = 1

    return pivot_highs, pivot_lows


def detect_divergence(price: pd.Series,
                      indicator: pd.Series,
                      lookback: int = 60,
                      pivot_bars: int = 5) -> Tuple[pd.Series, pd.Series]:
    """
    Detect bullish and bearish divergences

    Parameters:
    -----------
    price : pd.Series
        Price series (typically close)
    indicator : pd.Series
        Oscillator series (RSI, MACD, etc.)
    lookback : int
        Lookback period for finding divergences
    pivot_bars : int
        Bars for pivot detection

    Returns:
    --------
    bullish_div : pd.Series
        1 where bullish divergence detected
    bearish_div : pd.Series
        1 where bearish divergence detected
    """
    # Find pivots
    price_highs, price_lows = find_pivots(price, pivot_bars, pivot_bars)
    ind_highs, ind_lows = find_pivots(indicator, pivot_bars, pivot_bars)

    bullish_div = pd.Series(0, index=price.index)
    bearish_div = pd.Series(0, index=price.index)

    n = len(price)

    for i in range(lookback, n):
        # Bullish Divergence: Price makes lower low, but indicator makes higher low
        if price_lows.iloc[i] == 1 and ind_lows.iloc[i] == 1:
            # Look back for previous low
            for j in range(i - lookback, i):
                if price_lows.iloc[j] == 1 and ind_lows.iloc[j] == 1:
                    # Price lower low
                    if price.iloc[i] < price.iloc[j]:
                        # Indicator higher low
                        if indicator.iloc[i] > indicator.iloc[j]:
                            bullish_div.iloc[i] = 1
                            break

        # Bearish Divergence: Price makes higher high, but indicator makes lower high
        if price_highs.iloc[i] == 1 and ind_highs.iloc[i] == 1:
            # Look back for previous high
            for j in range(i - lookback, i):
                if price_highs.iloc[j] == 1 and ind_highs.iloc[j] == 1:
                    # Price higher high
                    if price.iloc[i] > price.iloc[j]:
                        # Indicator lower high
                        if indicator.iloc[i] < indicator.iloc[j]:
                            bearish_div.iloc[i] = 1
                            break

    return bullish_div, bearish_div


def rsi_divergence(high: pd.Series,
                   low: pd.Series,
                   close: pd.Series,
                   rsi_period: int = 14,
                   lookback: int = 60,
                   pivot_bars: int = 5) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    RSI Divergence Indicator

    Detects bullish and bearish divergences between price and RSI

    Parameters:
    -----------
    high : pd.Series
        High prices
    low : pd.Series
        Low prices
    close : pd.Series
        Close prices
    rsi_period : int
        RSI calculation period (default 14)
    lookback : int
        Lookback period for divergence detection (default 60)
    pivot_bars : int
        Bars for pivot detection (default 5)

    Returns:
    --------
    rsi_values : pd.Series
        RSI values
    bullish_divergence : pd.Series
        1 where bullish divergence detected (buy signal)
    bearish_divergence : pd.Series
        1 where bearish divergence detected (sell signal)
    """
    # Calculate RSI
    rsi_values = rsi(close, rsi_period)

    # Detect divergences
    bullish_div, bearish_div = detect_divergence(
        close, rsi_values, lookback, pivot_bars
    )

    return rsi_values, bullish_div, bearish_div


def rsi_divergence_signal(bullish_div: pd.Series, bearish_div: pd.Series) -> pd.Series:
    """
    Generate trading signals from RSI divergence

    Parameters:
    -----------
    bullish_div : pd.Series
        Bullish divergence series
    bearish_div : pd.Series
        Bearish divergence series

    Returns:
    --------
    signal : pd.Series
        1 for BUY (bullish divergence), -1 for SELL (bearish divergence), 0 for HOLD
    """
    signal = pd.Series(0, index=bullish_div.index)

    # BUY: Bullish divergence detected
    signal[bullish_div == 1] = 1

    # SELL: Bearish divergence detected
    signal[bearish_div == 1] = -1

    return signal


def rsi_divergence_strength(rsi_values: pd.Series,
                            bullish_div: pd.Series,
                            bearish_div: pd.Series) -> pd.Series:
    """
    Calculate divergence strength based on RSI levels

    Returns:
    --------
    strength : pd.Series
        Divergence strength (0-100)
        Higher values indicate stronger divergence
    """
    strength = pd.Series(0.0, index=rsi_values.index)

    # Bullish divergence strength
    # Stronger when RSI is oversold (<30)
    bullish_mask = bullish_div == 1
    strength[bullish_mask] = 100 - rsi_values[bullish_mask]

    # Bearish divergence strength
    # Stronger when RSI is overbought (>70)
    bearish_mask = bearish_div == 1
    strength[bearish_mask] = rsi_values[bearish_mask]

    return strength
