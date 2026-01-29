"""
PMax (Profit Maximizer) Indicator
Kıvanç Özbilgiç

MOST ve SuperTrend'in kombinasyonu
"""

import numpy as np
import pandas as pd
from typing import Tuple
from .kivanc_base import atr, ema, sma, wma, hma


def pmax(high: pd.Series, low: pd.Series, close: pd.Series,
         atr_period: int = 10, atr_multiplier: float = 3.0,
         ma_type: str = 'ema', ma_period: int = 10) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    PMax (Profit Maximizer) Indicator

    Parameters:
    -----------
    high, low, close : pd.Series
        OHLC data
    atr_period : int
        ATR period
    atr_multiplier : float
        ATR multiplier
    ma_type : str
        MA type: 'ema', 'sma', 'wma', 'hma'
    ma_period : int
        MA period

    Returns:
    --------
    pmax : pd.Series
        PMax value
    direction : pd.Series
        Trend direction
    signal : pd.Series
        Trading signal
    """
    # Calculate MA
    if ma_type == 'ema':
        ma = ema(close, ma_period)
    elif ma_type == 'sma':
        ma = sma(close, ma_period)
    elif ma_type == 'wma':
        ma = wma(close, ma_period)
    elif ma_type == 'hma':
        ma = hma(close, ma_period)
    else:
        ma = ema(close, ma_period)

    atr_val = atr(high, low, close, atr_period)

    # Long/Short Stop
    long_stop = ma - atr_val * atr_multiplier
    short_stop = ma + atr_val * atr_multiplier

    n = len(close)
    pmax_val = np.zeros(n)
    direction = np.zeros(n)

    for i in range(1, n):
        # Long Stop
        if long_stop.iloc[i] > long_stop.iloc[i-1] or ma.iloc[i-1] < pmax_val[i-1]:
            long_stop_val = long_stop.iloc[i]
        else:
            long_stop_val = long_stop.iloc[i-1] if not np.isnan(long_stop.iloc[i-1]) else long_stop.iloc[i]

        # Short Stop
        if short_stop.iloc[i] < short_stop.iloc[i-1] or ma.iloc[i-1] > pmax_val[i-1]:
            short_stop_val = short_stop.iloc[i]
        else:
            short_stop_val = short_stop.iloc[i-1] if not np.isnan(short_stop.iloc[i-1]) else short_stop.iloc[i]

        # Direction
        if direction[i-1] == 1 and ma.iloc[i] < long_stop_val:
            direction[i] = -1
        elif direction[i-1] == -1 and ma.iloc[i] > short_stop_val:
            direction[i] = 1
        else:
            direction[i] = direction[i-1] if direction[i-1] != 0 else 1

        pmax_val[i] = long_stop_val if direction[i] == 1 else short_stop_val

    pmax_series = pd.Series(pmax_val, index=close.index)
    direction_series = pd.Series(direction, index=close.index)

    signal = pd.Series(0, index=close.index)
    signal[direction_series > direction_series.shift(1)] = 1
    signal[direction_series < direction_series.shift(1)] = -1

    return pmax_series, direction_series, signal
