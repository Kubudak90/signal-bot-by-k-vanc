"""
AlphaTrend Indicator
Kıvanç Özbilgiç

Trend Magic'in geliştirilmiş versiyonu
Yatay piyasalarda daha az yanlış sinyal
"""

import numpy as np
import pandas as pd
from typing import Tuple, Optional
from .kivanc_base import sma, rsi, mfi, true_range, crossover, crossunder


def alphatrend(high: pd.Series, low: pd.Series, close: pd.Series,
               volume: Optional[pd.Series] = None,
               period: int = 14, multiplier: float = 1.0,
               use_mfi: bool = True) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    AlphaTrend Indicator

    Parameters:
    -----------
    high, low, close : pd.Series
        OHLC data
    volume : pd.Series, optional
        Volume data (required if use_mfi=True)
    period : int
        Calculation period
    multiplier : float
        ATR multiplier
    use_mfi : bool
        Use MFI (True) or RSI (False)

    Returns:
    --------
    alphatrend : pd.Series
        AlphaTrend line
    direction : pd.Series
        Trend direction
    signal : pd.Series
        Trading signal
    """
    hlc3 = (high + low + close) / 3
    atr_val = sma(true_range(high, low, close), period)

    up_t = low - atr_val * multiplier
    down_t = high + atr_val * multiplier

    # Momentum check
    if use_mfi and volume is not None:
        momentum = mfi(high, low, close, volume, period)
    else:
        momentum = rsi(close, period)

    n = len(close)
    alpha_trend = np.zeros(n)

    for i in range(1, n):
        if momentum.iloc[i] >= 50:
            # Uptrend
            if up_t.iloc[i] < alpha_trend[i-1]:
                alpha_trend[i] = alpha_trend[i-1]
            else:
                alpha_trend[i] = up_t.iloc[i]
        else:
            # Downtrend
            if down_t.iloc[i] > alpha_trend[i-1]:
                alpha_trend[i] = alpha_trend[i-1]
            else:
                alpha_trend[i] = down_t.iloc[i]

    alpha_series = pd.Series(alpha_trend, index=close.index)

    # Direction based on AlphaTrend[0] vs AlphaTrend[2]
    direction = np.where(alpha_series > alpha_series.shift(2), 1, -1)
    direction_series = pd.Series(direction, index=close.index)

    # Signals from crossovers
    buy_signal = crossover(low, alpha_series)
    sell_signal = crossunder(high, alpha_series)

    signal = pd.Series(0, index=close.index)
    signal[buy_signal] = 1
    signal[sell_signal] = -1

    return alpha_series, direction_series, signal
