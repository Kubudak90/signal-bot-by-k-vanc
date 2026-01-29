"""
DeMarker Indicator
Tom DeMark / Kıvanç Özbilgiç

Momentum osilatörü - aşırı alım/satım bölgelerini tespit eder
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import sma


def demarker(high: pd.Series, low: pd.Series, period: int = 14) -> pd.Series:
    """
    DeMarker Indicator

    0-1 arası değer alır:
    - > 0.7: Aşırı alım (overbought)
    - < 0.3: Aşırı satım (oversold)

    Parameters:
    -----------
    high : pd.Series
        High prices
    low : pd.Series
        Low prices
    period : int
        Calculation period

    Returns:
    --------
    demarker : pd.Series
        DeMarker value (0-1)
    """
    # DeMax = Max(High[i] - High[i-1], 0)
    demax = pd.Series(0.0, index=high.index)
    demax_values = high.diff()
    demax[demax_values > 0] = demax_values[demax_values > 0]

    # DeMin = Max(Low[i-1] - Low[i], 0)
    demin = pd.Series(0.0, index=low.index)
    demin_values = -low.diff()
    demin[demin_values > 0] = demin_values[demin_values > 0]

    # Moving averages
    demax_ma = demax.rolling(window=period).mean()
    demin_ma = demin.rolling(window=period).mean()

    # DeMarker = DeMax MA / (DeMax MA + DeMin MA)
    demarker_val = demax_ma / (demax_ma + demin_ma)

    # Handle division by zero
    demarker_val = demarker_val.fillna(0.5)

    return demarker_val


def demarker_signal(demarker: pd.Series,
                    oversold: float = 0.3,
                    overbought: float = 0.7) -> pd.Series:
    """
    Generate trading signals from DeMarker

    Parameters:
    -----------
    demarker : pd.Series
        DeMarker values
    oversold : float
        Oversold threshold (default 0.3)
    overbought : float
        Overbought threshold (default 0.7)

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=demarker.index)

    # BUY: DeMarker crosses above oversold level
    buy_condition = (
        (demarker > oversold) &
        (demarker.shift(1) <= oversold)
    )

    # SELL: DeMarker crosses below overbought level
    sell_condition = (
        (demarker < overbought) &
        (demarker.shift(1) >= overbought)
    )

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal


def demarker_advanced(high: pd.Series, low: pd.Series,
                      period: int = 14) -> Tuple[pd.Series, pd.Series]:
    """
    Advanced DeMarker with zone classification

    Returns:
    --------
    demarker : pd.Series
        DeMarker value
    zone : pd.Series
        -1: Oversold zone (< 0.3)
         0: Neutral zone
         1: Overbought zone (> 0.7)
    """
    demarker_val = demarker(high, low, period)

    zone = pd.Series(0, index=demarker_val.index)
    zone[demarker_val < 0.3] = -1  # Oversold
    zone[demarker_val > 0.7] = 1   # Overbought

    return demarker_val, zone
