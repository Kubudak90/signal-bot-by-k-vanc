"""
Bollinger %B Indicator
Kıvanç Özbilgiç

Bollinger Bands içinde fiyatın pozisyonunu gösterir (0-1 arası)
"""

import pandas as pd
from typing import Tuple
from .kivanc_base import sma


def bollinger_b(close: pd.Series, period: int = 20, mult: float = 2.0) -> Tuple[pd.Series, pd.Series, pd.Series, pd.Series]:
    """
    Bollinger %B Indicator

    Fiyatın Bollinger Bands içindeki pozisyonunu gösterir.
    %B = 0 -> Fiyat alt bantta
    %B = 0.5 -> Fiyat orta bantta
    %B = 1 -> Fiyat üst bantta

    Parameters:
    -----------
    close : pd.Series
        Close prices
    period : int
        Bollinger Bands period
    mult : float
        Standard deviation multiplier

    Returns:
    --------
    percent_b : pd.Series
        Bollinger %B value (0-1 arası, bazen dışına çıkabilir)
    bb_upper : pd.Series
        Upper Bollinger Band
    bb_mid : pd.Series
        Middle Bollinger Band (SMA)
    bb_lower : pd.Series
        Lower Bollinger Band
    """
    # Bollinger Bands
    bb_mid = sma(close, period)
    bb_std = close.rolling(window=period).std()
    bb_upper = bb_mid + mult * bb_std
    bb_lower = bb_mid - mult * bb_std

    # %B calculation
    # %B = (Close - Lower) / (Upper - Lower)
    percent_b = (close - bb_lower) / (bb_upper - bb_lower)

    return percent_b, bb_upper, bb_mid, bb_lower


def bollinger_b_signal(percent_b: pd.Series,
                        oversold: float = 0.0,
                        overbought: float = 1.0) -> pd.Series:
    """
    Generate trading signals from Bollinger %B

    Parameters:
    -----------
    percent_b : pd.Series
        Bollinger %B values
    oversold : float
        Oversold threshold (default 0.0)
    overbought : float
        Overbought threshold (default 1.0)

    Returns:
    --------
    signal : pd.Series
        1 for BUY (oversold bounce), -1 for SELL (overbought reversal), 0 for HOLD
    """
    signal = pd.Series(0, index=percent_b.index)

    # BUY signal: %B crosses above oversold level
    buy_condition = (
        (percent_b > oversold) &
        (percent_b.shift(1) <= oversold)
    )

    # SELL signal: %B crosses below overbought level
    sell_condition = (
        (percent_b < overbought) &
        (percent_b.shift(1) >= overbought)
    )

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal


def bollinger_b_advanced(close: pd.Series,
                          period: int = 20,
                          mult: float = 2.0) -> Tuple[pd.Series, pd.Series]:
    """
    Advanced Bollinger %B with range classification

    Returns:
    --------
    percent_b : pd.Series
        Bollinger %B value
    range_signal : pd.Series
        -1: Oversold (< 0.2)
         0: Neutral (0.2 - 0.8)
         1: Overbought (> 0.8)
    """
    percent_b, _, _, _ = bollinger_b(close, period, mult)

    range_signal = pd.Series(0, index=close.index)
    range_signal[percent_b < 0.2] = -1  # Oversold
    range_signal[percent_b > 0.8] = 1   # Overbought

    return percent_b, range_signal
