"""
TEMA (Triple Exponential Moving Average)

TEMA = 3*EMA - 3*EMA(EMA) + EMA(EMA(EMA))

Hızlı ve düşük gecikmeli trend göstergesi
"""

import pandas as pd
from .kivanc_base import ema


def tema(close: pd.Series, period: int = 20) -> pd.Series:
    """
    Triple Exponential Moving Average (TEMA)

    TEMA is designed to smooth price fluctuations and
    reduce lag compared to traditional EMAs.

    Parameters:
    -----------
    close : pd.Series
        Close prices
    period : int
        TEMA period

    Returns:
    --------
    tema : pd.Series
        TEMA values
    """
    ema1 = ema(close, period)
    ema2 = ema(ema1, period)
    ema3 = ema(ema2, period)

    tema_val = 3 * ema1 - 3 * ema2 + ema3

    return tema_val


def dema(close: pd.Series, period: int = 20) -> pd.Series:
    """
    Double Exponential Moving Average (DEMA)

    DEMA = 2*EMA - EMA(EMA)

    Parameters:
    -----------
    close : pd.Series
        Close prices
    period : int
        DEMA period

    Returns:
    --------
    dema : pd.Series
        DEMA values
    """
    ema1 = ema(close, period)
    ema2 = ema(ema1, period)

    dema_val = 2 * ema1 - ema2

    return dema_val


def tema_signal(close: pd.Series, tema_line: pd.Series) -> pd.Series:
    """
    Generate trading signals from TEMA

    Parameters:
    -----------
    close : pd.Series
        Close prices
    tema_line : pd.Series
        TEMA line

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=close.index)

    # BUY when close crosses above TEMA
    signal[(close > tema_line) & (close.shift(1) <= tema_line.shift(1))] = 1

    # SELL when close crosses below TEMA
    signal[(close < tema_line) & (close.shift(1) >= tema_line.shift(1))] = -1

    return signal


def tema_trend(close: pd.Series, tema_line: pd.Series) -> pd.Series:
    """
    Determine trend from TEMA

    Parameters:
    -----------
    close : pd.Series
        Close prices
    tema_line : pd.Series
        TEMA line

    Returns:
    --------
    trend : pd.Series
        1 for uptrend, -1 for downtrend
    """
    trend = pd.Series(0, index=close.index)
    trend[close > tema_line] = 1
    trend[close < tema_line] = -1

    # Additional filter: TEMA slope
    tema_slope = tema_line.diff()
    trend[(close > tema_line) & (tema_slope > 0)] = 1
    trend[(close < tema_line) & (tema_slope < 0)] = -1

    return trend


def tema_crossover_signal(fast_period: int, slow_period: int,
                          close: pd.Series) -> pd.Series:
    """
    TEMA crossover strategy (fast vs slow)

    Parameters:
    -----------
    fast_period : int
        Fast TEMA period
    slow_period : int
        Slow TEMA period
    close : pd.Series
        Close prices

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    tema_fast = tema(close, fast_period)
    tema_slow = tema(close, slow_period)

    signal = pd.Series(0, index=close.index)

    # BUY when fast crosses above slow
    signal[(tema_fast > tema_slow) & (tema_fast.shift(1) <= tema_slow.shift(1))] = 1

    # SELL when fast crosses below slow
    signal[(tema_fast < tema_slow) & (tema_fast.shift(1) >= tema_slow.shift(1))] = -1

    return signal
