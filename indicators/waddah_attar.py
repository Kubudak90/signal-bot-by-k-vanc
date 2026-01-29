"""
Waddah Attar Explosion
Waddah Attar / Kıvanç Özbilgiç

MACD ve Bollinger Bands kombinasyonu - güçlü breakout tespiti
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import ema, sma


def waddah_attar_explosion(close: pd.Series,
                           sensitivity: int = 150,
                           fast_period: int = 20,
                           slow_period: int = 40,
                           bb_period: int = 20,
                           bb_mult: float = 2.0) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Waddah Attar Explosion

    MACD histogram ve Bollinger Bands genişliğini birleştirerek
    güçlü trend breakout'ları tespit eder.

    Parameters:
    -----------
    close : pd.Series
        Close prices
    sensitivity : int
        Sensitivity multiplier (default 150)
    fast_period : int
        Fast MACD period (default 20)
    slow_period : int
        Slow MACD period (default 40)
    bb_period : int
        Bollinger Bands period (default 20)
    bb_mult : float
        BB multiplier (default 2.0)

    Returns:
    --------
    trend_up : pd.Series
        Uptrend explosion strength
    trend_down : pd.Series
        Downtrend explosion strength
    dead_zone : pd.Series
        Dead zone (low volatility threshold)
    """
    # MACD calculation
    macd_line = ema(close, fast_period) - ema(close, slow_period)
    signal_line = ema(macd_line, 9)
    macd_hist = macd_line - signal_line

    # Bollinger Bands
    bb_mid = sma(close, bb_period)
    bb_std = close.rolling(window=bb_period).std()
    bb_upper = bb_mid + bb_mult * bb_std
    bb_lower = bb_mid - bb_mult * bb_std

    # Explosion calculation
    # e1 = MACD histogram * sensitivity
    e1 = macd_hist * sensitivity

    # Dead zone (BB width)
    dead_zone = (bb_upper - bb_lower)

    # Trend Up/Down
    trend_up = pd.Series(0.0, index=close.index)
    trend_down = pd.Series(0.0, index=close.index)

    # Positive explosion
    trend_up[e1 >= 0] = e1[e1 >= 0]

    # Negative explosion
    trend_down[e1 < 0] = -e1[e1 < 0]

    return trend_up, trend_down, dead_zone


def waddah_attar_signal(trend_up: pd.Series,
                        trend_down: pd.Series,
                        dead_zone: pd.Series) -> pd.Series:
    """
    Generate trading signals from Waddah Attar Explosion

    Parameters:
    -----------
    trend_up : pd.Series
        Uptrend explosion strength
    trend_down : pd.Series
        Downtrend explosion strength
    dead_zone : pd.Series
        Dead zone threshold

    Returns:
    --------
    signal : pd.Series
        1 for BUY (upward explosion), -1 for SELL (downward explosion), 0 for HOLD
    """
    signal = pd.Series(0, index=trend_up.index)

    # BUY: Uptrend explosion breaks above dead zone
    buy_condition = (
        (trend_up > dead_zone) &
        (trend_up.shift(1) <= dead_zone.shift(1))
    )

    # SELL: Downtrend explosion breaks above dead zone
    sell_condition = (
        (trend_down > dead_zone) &
        (trend_down.shift(1) <= dead_zone.shift(1))
    )

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal


def waddah_attar_advanced(close: pd.Series,
                          sensitivity: int = 150) -> Tuple[pd.Series, pd.Series, pd.Series, pd.Series]:
    """
    Advanced Waddah Attar with explosion strength classification

    Returns:
    --------
    trend_up, trend_down, dead_zone : pd.Series
        Main indicator values
    explosion_strength : pd.Series
        -2: Strong down, -1: Weak down, 0: No explosion, 1: Weak up, 2: Strong up
    """
    trend_up, trend_down, dead_zone = waddah_attar_explosion(close, sensitivity)

    explosion_strength = pd.Series(0, index=close.index)

    # Strong upward explosion
    explosion_strength[trend_up > dead_zone * 1.5] = 2

    # Weak upward explosion
    explosion_strength[(trend_up > dead_zone) & (trend_up <= dead_zone * 1.5)] = 1

    # Strong downward explosion
    explosion_strength[trend_down > dead_zone * 1.5] = -2

    # Weak downward explosion
    explosion_strength[(trend_down > dead_zone) & (trend_down <= dead_zone * 1.5)] = -1

    return trend_up, trend_down, dead_zone, explosion_strength
