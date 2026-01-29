"""
SuperTrend Indicator
Kıvanç Özbilgiç

ATR tabanlı trailing stop indikatörü
"""

import numpy as np
import pandas as pd
from typing import Tuple
from .kivanc_base import atr


def supertrend(high: pd.Series, low: pd.Series, close: pd.Series,
               period: int = 10, multiplier: float = 3.0,
               atr_method: str = 'rma') -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    SuperTrend Indicator

    Parameters:
    -----------
    high, low, close : pd.Series
        OHLC data
    period : int
        ATR period
    multiplier : float
        ATR multiplier
    atr_method : str
        'rma', 'sma', or 'ema'

    Returns:
    --------
    supertrend : pd.Series
        SuperTrend line value
    direction : pd.Series
        1 for uptrend, -1 for downtrend
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    hl2 = (high + low) / 2
    atr_val = atr(high, low, close, period, atr_method)

    # Basic bands
    basic_upper = hl2 + (multiplier * atr_val)
    basic_lower = hl2 - (multiplier * atr_val)

    # Initialize
    n = len(close)
    upper_band = np.zeros(n)
    lower_band = np.zeros(n)
    supertrend_val = np.zeros(n)
    direction = np.zeros(n)

    for i in range(n):
        if i == 0:
            upper_band[i] = basic_upper.iloc[i]
            lower_band[i] = basic_lower.iloc[i]
            supertrend_val[i] = basic_upper.iloc[i]
            direction[i] = 1
        else:
            # Upper band
            if basic_upper.iloc[i] < upper_band[i-1] or close.iloc[i-1] > upper_band[i-1]:
                upper_band[i] = basic_upper.iloc[i]
            else:
                upper_band[i] = upper_band[i-1]

            # Lower band
            if basic_lower.iloc[i] > lower_band[i-1] or close.iloc[i-1] < lower_band[i-1]:
                lower_band[i] = basic_lower.iloc[i]
            else:
                lower_band[i] = lower_band[i-1]

            # Direction and SuperTrend
            if direction[i-1] == -1 and close.iloc[i] > upper_band[i-1]:
                direction[i] = 1
            elif direction[i-1] == 1 and close.iloc[i] < lower_band[i-1]:
                direction[i] = -1
            else:
                direction[i] = direction[i-1]

            supertrend_val[i] = lower_band[i] if direction[i] == 1 else upper_band[i]

    supertrend_series = pd.Series(supertrend_val, index=close.index)
    direction_series = pd.Series(direction, index=close.index)

    # Generate signals
    signal = pd.Series(0, index=close.index)
    signal[direction_series > direction_series.shift(1)] = 1   # Buy
    signal[direction_series < direction_series.shift(1)] = -1  # Sell

    return supertrend_series, direction_series, signal
