"""
Laguerre RSI
John Ehlers / Kıvanç Özbilgiç

Lag azaltılmış RSI versiyonu - daha hızlı sinyaller
"""

import pandas as pd
import numpy as np
from typing import Tuple


def laguerre_rsi(close: pd.Series, gamma: float = 0.5) -> pd.Series:
    """
    Laguerre RSI Indicator

    Gamma parametresi ile lag ayarlanabilir RSI.
    0-1 arası değer alır.

    Parameters:
    -----------
    close : pd.Series
        Close prices
    gamma : float
        Lag control parameter (0-1)
        Lower gamma = less lag, more responsive
        Higher gamma = more lag, smoother

    Returns:
    --------
    lrsi : pd.Series
        Laguerre RSI value (0-1)
    """
    n = len(close)

    # Initialize Laguerre filter components
    l0 = np.zeros(n)
    l1 = np.zeros(n)
    l2 = np.zeros(n)
    l3 = np.zeros(n)

    # Laguerre filter
    for i in range(1, n):
        l0[i] = (1 - gamma) * close.iloc[i] + gamma * l0[i-1]
        l1[i] = -gamma * l0[i] + l0[i-1] + gamma * l1[i-1]
        l2[i] = -gamma * l1[i] + l1[i-1] + gamma * l2[i-1]
        l3[i] = -gamma * l2[i] + l2[i-1] + gamma * l3[i-1]

    # Calculate Laguerre RSI
    lrsi = np.zeros(n)

    for i in range(n):
        cu = 0.0  # Close Up
        cd = 0.0  # Close Down

        if l0[i] >= l1[i]:
            cu += l0[i] - l1[i]
        else:
            cd += l1[i] - l0[i]

        if l1[i] >= l2[i]:
            cu += l1[i] - l2[i]
        else:
            cd += l2[i] - l1[i]

        if l2[i] >= l3[i]:
            cu += l2[i] - l3[i]
        else:
            cd += l3[i] - l2[i]

        # Calculate RSI
        total = cu + cd
        if total != 0:
            lrsi[i] = cu / total
        else:
            lrsi[i] = 0.5

    return pd.Series(lrsi, index=close.index)


def laguerre_rsi_signal(lrsi: pd.Series,
                        oversold: float = 0.2,
                        overbought: float = 0.8) -> pd.Series:
    """
    Generate trading signals from Laguerre RSI

    Parameters:
    -----------
    lrsi : pd.Series
        Laguerre RSI values
    oversold : float
        Oversold threshold (default 0.2)
    overbought : float
        Overbought threshold (default 0.8)

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=lrsi.index)

    # BUY: LRSI crosses above oversold level
    buy_condition = (
        (lrsi > oversold) &
        (lrsi.shift(1) <= oversold)
    )

    # SELL: LRSI crosses below overbought level
    sell_condition = (
        (lrsi < overbought) &
        (lrsi.shift(1) >= overbought)
    )

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal


def laguerre_rsi_advanced(close: pd.Series, gamma: float = 0.5) -> Tuple[pd.Series, pd.Series]:
    """
    Advanced Laguerre RSI with trend classification

    Returns:
    --------
    lrsi : pd.Series
        Laguerre RSI value
    trend : pd.Series
        1: Uptrend (> 0.5)
        -1: Downtrend (< 0.5)
        0: Neutral (= 0.5)
    """
    lrsi = laguerre_rsi(close, gamma)

    trend = pd.Series(0, index=close.index)
    trend[lrsi > 0.5] = 1   # Uptrend
    trend[lrsi < 0.5] = -1  # Downtrend

    return lrsi, trend
