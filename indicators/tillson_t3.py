"""
Tillson T3 Moving Average
Tim Tillson

Geleneksel MA'lardan daha yumuşak ve duyarlı
6 kez EMA uygulanarak hesaplanır
"""

import pandas as pd
from .kivanc_base import ema


def tillson_t3(close: pd.Series, period: int = 5,
               vfactor: float = 0.7) -> pd.Series:
    """
    Tillson T3 Moving Average

    Parameters:
    -----------
    close : pd.Series
        Close prices
    period : int
        T3 period
    vfactor : float
        Volume factor (0-1)
        0.7 = default (balanced)
        Higher = smoother but slower
        Lower = faster but noisier

    Returns:
    --------
    t3 : pd.Series
        T3 moving average
    """
    # T3 coefficients
    c1 = -vfactor ** 3
    c2 = 3 * vfactor ** 2 + 3 * vfactor ** 3
    c3 = -6 * vfactor ** 2 - 3 * vfactor - 3 * vfactor ** 3
    c4 = 1 + 3 * vfactor + vfactor ** 3 + 3 * vfactor ** 2

    # 6 levels of EMA
    e1 = ema(close, period)
    e2 = ema(e1, period)
    e3 = ema(e2, period)
    e4 = ema(e3, period)
    e5 = ema(e4, period)
    e6 = ema(e5, period)

    # T3 calculation
    t3 = c1 * e6 + c2 * e5 + c3 * e4 + c4 * e3

    return t3


def t3_signal(close: pd.Series, t3: pd.Series) -> pd.Series:
    """
    Generate trading signals from T3

    Parameters:
    -----------
    close : pd.Series
        Close prices
    t3 : pd.Series
        T3 line

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=close.index)

    # BUY when close crosses above T3
    signal[(close > t3) & (close.shift(1) <= t3.shift(1))] = 1

    # SELL when close crosses below T3
    signal[(close < t3) & (close.shift(1) >= t3.shift(1))] = -1

    return signal


def t3_trend(close: pd.Series, t3: pd.Series) -> pd.Series:
    """
    Determine trend direction from T3

    Parameters:
    -----------
    close : pd.Series
        Close prices
    t3 : pd.Series
        T3 line

    Returns:
    --------
    trend : pd.Series
        1 for uptrend, -1 for downtrend
    """
    # Trend direction based on price vs T3
    trend = pd.Series(0, index=close.index)
    trend[close > t3] = 1
    trend[close < t3] = -1

    return trend
