"""
Kıvanç Özbilgiç Trading Strategies - Base Functions
====================================================

Temel utility fonksiyonlar ve helper'lar

Author: Kıvanç Özbilgiç (Original Pine Script)
Python Port: Claude AI
License: Mozilla Public License 2.0
"""

import numpy as np
import pandas as pd
from typing import Tuple, Optional


def true_range(high: pd.Series, low: pd.Series, close: pd.Series) -> pd.Series:
    """Calculate True Range"""
    tr1 = high - low
    tr2 = abs(high - close.shift(1))
    tr3 = abs(low - close.shift(1))
    return pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)


def rma(series: pd.Series, period: int) -> pd.Series:
    """Relative Moving Average (Wilder's smoothing)"""
    return series.ewm(alpha=1/period, adjust=False).mean()


def ema(series: pd.Series, period: int) -> pd.Series:
    """Exponential Moving Average"""
    return series.ewm(span=period, adjust=False).mean()


def sma(series: pd.Series, period: int) -> pd.Series:
    """Simple Moving Average"""
    return series.rolling(window=period).mean()


def wma(series: pd.Series, period: int) -> pd.Series:
    """Weighted Moving Average"""
    weights = np.arange(1, period + 1)
    return series.rolling(window=period).apply(
        lambda x: np.dot(x, weights) / weights.sum(), raw=True
    )


def hma(series: pd.Series, period: int) -> pd.Series:
    """Hull Moving Average"""
    half_period = int(period / 2)
    sqrt_period = int(np.sqrt(period))
    wmaf = wma(series, half_period)
    wmas = wma(series, period)
    return wma(2 * wmaf - wmas, sqrt_period)


def vwma(close: pd.Series, volume: pd.Series, period: int) -> pd.Series:
    """Volume Weighted Moving Average"""
    return (close * volume).rolling(window=period).sum() / volume.rolling(window=period).sum()


def atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int,
        method: str = 'rma') -> pd.Series:
    """Average True Range"""
    tr = true_range(high, low, close)
    if method == 'rma':
        return rma(tr, period)
    elif method == 'sma':
        return sma(tr, period)
    elif method == 'ema':
        return ema(tr, period)
    else:
        return rma(tr, period)


def rsi(close: pd.Series, period: int = 14) -> pd.Series:
    """Relative Strength Index"""
    delta = close.diff()
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)
    avg_gain = rma(gain, period)
    avg_loss = rma(loss, period)
    rs = avg_gain / avg_loss
    return 100 - (100 / (1 + rs))


def mfi(high: pd.Series, low: pd.Series, close: pd.Series,
        volume: pd.Series, period: int = 14) -> pd.Series:
    """Money Flow Index"""
    typical_price = (high + low + close) / 3
    money_flow = typical_price * volume

    delta = typical_price.diff()
    positive_flow = money_flow.where(delta > 0, 0)
    negative_flow = money_flow.where(delta < 0, 0)

    positive_sum = positive_flow.rolling(window=period).sum()
    negative_sum = negative_flow.rolling(window=period).sum()

    money_ratio = positive_sum / negative_sum
    return 100 - (100 / (1 + money_ratio))


def stochastic(high: pd.Series, low: pd.Series, close: pd.Series,
               k_period: int = 14, d_period: int = 3, smooth_k: int = 3) -> Tuple[pd.Series, pd.Series]:
    """Stochastic Oscillator"""
    lowest_low = low.rolling(window=k_period).min()
    highest_high = high.rolling(window=k_period).max()

    stoch_k = 100 * (close - lowest_low) / (highest_high - lowest_low)
    stoch_k = sma(stoch_k, smooth_k)
    stoch_d = sma(stoch_k, d_period)

    return stoch_k, stoch_d


def crossover(series1: pd.Series, series2: pd.Series) -> pd.Series:
    """Check if series1 crosses over series2"""
    return (series1 > series2) & (series1.shift(1) <= series2.shift(1))


def crossunder(series1: pd.Series, series2: pd.Series) -> pd.Series:
    """Check if series1 crosses under series2"""
    return (series1 < series2) & (series1.shift(1) >= series2.shift(1))
