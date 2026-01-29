"""
Follow Line Indicator
Kıvanç Özbilgiç

Bollinger Bands tabanlı trend takip indikatörü
"""

import numpy as np
import pandas as pd
from typing import Tuple
from .kivanc_base import sma, atr


def follow_line(high: pd.Series, low: pd.Series, close: pd.Series,
                bb_period: int = 21, bb_mult: float = 1.0,
                atr_period: int = 5, use_atr_filter: bool = True) -> Tuple[pd.Series, pd.Series]:
    """
    Follow Line Indicator

    Bollinger Bands kırılımlarını takip eden trend çizgisi.

    Parameters:
    -----------
    high, low, close : pd.Series
        OHLC data
    bb_period : int
        Bollinger Bands period
    bb_mult : float
        Bollinger Bands multiplier (standard deviation)
    atr_period : int
        ATR period for filter
    use_atr_filter : bool
        Use ATR-based filter for line placement

    Returns:
    --------
    follow_line : pd.Series
        Follow Line value
    direction : pd.Series
        Trend direction (1 for up, -1 for down)
    """
    # Bollinger Bands
    bb_mid = sma(close, bb_period)
    bb_std = close.rolling(window=bb_period).std()
    bb_upper = bb_mid + bb_mult * bb_std
    bb_lower = bb_mid - bb_mult * bb_std

    if use_atr_filter:
        atr_val = atr(high, low, close, atr_period)

    n = len(close)
    fl = np.zeros(n)
    direction = np.zeros(n)

    for i in range(1, n):
        if use_atr_filter and not np.isnan(atr_val.iloc[i]):
            # ATR filtered version
            if high.iloc[i] > bb_upper.iloc[i] and high.iloc[i-1] <= bb_upper.iloc[i-1]:
                fl[i] = low.iloc[i] - atr_val.iloc[i]
                direction[i] = 1
            elif low.iloc[i] < bb_lower.iloc[i] and low.iloc[i-1] >= bb_lower.iloc[i-1]:
                fl[i] = high.iloc[i] + atr_val.iloc[i]
                direction[i] = -1
            else:
                fl[i] = fl[i-1] if fl[i-1] != 0 else close.iloc[i]
                direction[i] = direction[i-1] if direction[i-1] != 0 else 1
        else:
            # Simple version
            if close.iloc[i] > bb_upper.iloc[i]:
                fl[i] = bb_lower.iloc[i]
                direction[i] = 1
            elif close.iloc[i] < bb_lower.iloc[i]:
                fl[i] = bb_upper.iloc[i]
                direction[i] = -1
            else:
                fl[i] = fl[i-1] if fl[i-1] != 0 else bb_mid.iloc[i]
                direction[i] = direction[i-1] if direction[i-1] != 0 else 1

    fl_series = pd.Series(fl, index=close.index)
    direction_series = pd.Series(direction, index=close.index)

    return fl_series, direction_series


def follow_line_signal(close: pd.Series, follow_line_val: pd.Series,
                       direction: pd.Series) -> pd.Series:
    """
    Generate trading signals from Follow Line

    Parameters:
    -----------
    close : pd.Series
        Close prices
    follow_line_val : pd.Series
        Follow Line values
    direction : pd.Series
        Trend direction

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=close.index)

    # BUY when direction changes from down to up
    signal[direction > direction.shift(1)] = 1

    # SELL when direction changes from up to down
    signal[direction < direction.shift(1)] = -1

    return signal


def follow_line_advanced(high: pd.Series, low: pd.Series, close: pd.Series,
                         bb_period: int = 21, bb_mult: float = 1.0,
                         atr_period: int = 5) -> Tuple[pd.Series, pd.Series, pd.Series, pd.Series, pd.Series]:
    """
    Advanced Follow Line with BB bands

    Returns:
    --------
    follow_line : pd.Series
        Follow Line value
    direction : pd.Series
        Trend direction
    signal : pd.Series
        Trading signal
    bb_upper : pd.Series
        Bollinger upper band
    bb_lower : pd.Series
        Bollinger lower band
    """
    # Bollinger Bands
    bb_mid = sma(close, bb_period)
    bb_std = close.rolling(window=bb_period).std()
    bb_upper = bb_mid + bb_mult * bb_std
    bb_lower = bb_mid - bb_mult * bb_std

    atr_val = atr(high, low, close, atr_period)

    n = len(close)
    fl = np.zeros(n)
    direction = np.zeros(n)

    for i in range(1, n):
        if not np.isnan(atr_val.iloc[i]):
            if high.iloc[i] > bb_upper.iloc[i] and high.iloc[i-1] <= bb_upper.iloc[i-1]:
                fl[i] = low.iloc[i] - atr_val.iloc[i]
                direction[i] = 1
            elif low.iloc[i] < bb_lower.iloc[i] and low.iloc[i-1] >= bb_lower.iloc[i-1]:
                fl[i] = high.iloc[i] + atr_val.iloc[i]
                direction[i] = -1
            else:
                fl[i] = fl[i-1] if fl[i-1] != 0 else close.iloc[i]
                direction[i] = direction[i-1] if direction[i-1] != 0 else 1

    fl_series = pd.Series(fl, index=close.index)
    direction_series = pd.Series(direction, index=close.index)

    signal = pd.Series(0, index=close.index)
    signal[direction_series > direction_series.shift(1)] = 1
    signal[direction_series < direction_series.shift(1)] = -1

    return fl_series, direction_series, signal, bb_upper, bb_lower
