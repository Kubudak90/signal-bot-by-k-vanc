"""
MavilimW Indicator
Kıvanç Özbilgiç

İki WMA'nın kombinasyonu ile trend göstergesi
"""

import pandas as pd
from .kivanc_base import wma


def mavilimw(close: pd.Series, first_period: int = 3,
             second_period: int = 5) -> pd.Series:
    """
    MavilimW Indicator

    İki farklı periyotlu WMA'nın 5'er kez yumuşatılması

    Parameters:
    -----------
    close : pd.Series
        Close prices
    first_period : int
        First WMA period
    second_period : int
        Second WMA period

    Returns:
    --------
    mavilimw : pd.Series
        MavilimW line
    """
    # First WMA chain (5 times)
    first_wma = wma(close, first_period)
    tma1 = wma(first_wma, first_period)
    tma2 = wma(tma1, first_period)
    tma3 = wma(tma2, first_period)
    tma4 = wma(tma3, first_period)
    tma5 = wma(tma4, first_period)

    # Second WMA chain (5 times)
    second_wma = wma(close, second_period)
    stma1 = wma(second_wma, second_period)
    stma2 = wma(stma1, second_period)
    stma3 = wma(stma2, second_period)
    stma4 = wma(stma3, second_period)
    stma5 = wma(stma4, second_period)

    return (tma5 + stma5) / 2


def mavilimw_signal(close: pd.Series, mavilim: pd.Series) -> pd.Series:
    """
    MavilimW trading signals

    Parameters:
    -----------
    close : pd.Series
        Close prices
    mavilim : pd.Series
        MavilimW line

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=close.index)

    # BUY when close crosses above MavilimW
    signal[(close > mavilim) & (close.shift(1) <= mavilim.shift(1))] = 1

    # SELL when close crosses below MavilimW
    signal[(close < mavilim) & (close.shift(1) >= mavilim.shift(1))] = -1

    return signal
