"""
Keltner Channels
Chester Keltner / Kıvanç Özbilgiç

ATR bazlı kanal indikatörü - trend ve breakout tespiti
"""

import pandas as pd
from typing import Tuple
from .kivanc_base import ema, atr


def keltner_channels(high: pd.Series, low: pd.Series, close: pd.Series,
                     period: int = 20, atr_mult: float = 2.0,
                     atr_period: int = 10) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Keltner Channels

    Üst/Alt bantlar ATR kullanılarak hesaplanır.
    Fiyat bantları kırdığında trend veya breakout sinyali.

    Parameters:
    -----------
    high, low, close : pd.Series
        OHLC data
    period : int
        EMA period for middle line
    atr_mult : float
        ATR multiplier for bands
    atr_period : int
        ATR period

    Returns:
    --------
    kc_upper : pd.Series
        Upper Keltner Channel
    kc_mid : pd.Series
        Middle line (EMA)
    kc_lower : pd.Series
        Lower Keltner Channel
    """
    # Middle line: EMA of close
    kc_mid = ema(close, period)

    # ATR
    atr_val = atr(high, low, close, atr_period)

    # Upper and Lower bands
    kc_upper = kc_mid + atr_mult * atr_val
    kc_lower = kc_mid - atr_mult * atr_val

    return kc_upper, kc_mid, kc_lower


def keltner_channels_signal(close: pd.Series,
                             kc_upper: pd.Series,
                             kc_mid: pd.Series,
                             kc_lower: pd.Series) -> pd.Series:
    """
    Generate trading signals from Keltner Channels

    Parameters:
    -----------
    close : pd.Series
        Close prices
    kc_upper, kc_mid, kc_lower : pd.Series
        Keltner Channel bands

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=close.index)

    # BUY: Price breaks above upper channel
    buy_condition = (
        (close > kc_upper) &
        (close.shift(1) <= kc_upper.shift(1))
    )

    # SELL: Price breaks below lower channel
    sell_condition = (
        (close < kc_lower) &
        (close.shift(1) >= kc_lower.shift(1))
    )

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal


def keltner_channels_advanced(high: pd.Series, low: pd.Series, close: pd.Series,
                               period: int = 20,
                               atr_mult: float = 2.0) -> Tuple[pd.Series, pd.Series, pd.Series, pd.Series]:
    """
    Advanced Keltner Channels with position indicator

    Returns:
    --------
    kc_upper, kc_mid, kc_lower : pd.Series
        Keltner Channel bands
    position : pd.Series
        1: Above upper band (strong uptrend)
        0: Between bands
        -1: Below lower band (strong downtrend)
    """
    kc_upper, kc_mid, kc_lower = keltner_channels(high, low, close, period, atr_mult)

    position = pd.Series(0, index=close.index)
    position[close > kc_upper] = 1   # Above upper - strong uptrend
    position[close < kc_lower] = -1  # Below lower - strong downtrend

    return kc_upper, kc_mid, kc_lower, position
