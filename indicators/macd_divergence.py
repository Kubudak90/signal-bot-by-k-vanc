"""
MACD Divergence
Kıvanç Özbilgiç

MACD histogram ve fiyat arasındaki divergence tespiti
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import ema
from .rsi_divergence import detect_divergence


def macd(close: pd.Series,
         fast_period: int = 12,
         slow_period: int = 26,
         signal_period: int = 9) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    MACD Indicator

    Parameters:
    -----------
    close : pd.Series
        Close prices
    fast_period : int
        Fast EMA period (default 12)
    slow_period : int
        Slow EMA period (default 26)
    signal_period : int
        Signal line period (default 9)

    Returns:
    --------
    macd_line : pd.Series
        MACD line (fast EMA - slow EMA)
    signal_line : pd.Series
        Signal line (EMA of MACD)
    histogram : pd.Series
        MACD histogram (MACD - Signal)
    """
    fast_ema = ema(close, fast_period)
    slow_ema = ema(close, slow_period)

    macd_line = fast_ema - slow_ema
    signal_line = ema(macd_line, signal_period)
    histogram = macd_line - signal_line

    return macd_line, signal_line, histogram


def macd_divergence(high: pd.Series,
                    low: pd.Series,
                    close: pd.Series,
                    fast_period: int = 12,
                    slow_period: int = 26,
                    signal_period: int = 9,
                    lookback: int = 60,
                    pivot_bars: int = 5) -> Tuple[pd.Series, pd.Series, pd.Series, pd.Series, pd.Series]:
    """
    MACD Divergence Indicator

    Detects bullish and bearish divergences between price and MACD histogram

    Parameters:
    -----------
    high : pd.Series
        High prices
    low : pd.Series
        Low prices
    close : pd.Series
        Close prices
    fast_period : int
        Fast EMA period (default 12)
    slow_period : int
        Slow EMA period (default 26)
    signal_period : int
        Signal line period (default 9)
    lookback : int
        Lookback period for divergence detection (default 60)
    pivot_bars : int
        Bars for pivot detection (default 5)

    Returns:
    --------
    macd_line : pd.Series
        MACD line
    signal_line : pd.Series
        Signal line
    histogram : pd.Series
        MACD histogram
    bullish_divergence : pd.Series
        1 where bullish divergence detected
    bearish_divergence : pd.Series
        1 where bearish divergence detected
    """
    # Calculate MACD
    macd_line, signal_line, histogram = macd(close, fast_period, slow_period, signal_period)

    # Detect divergences using histogram
    bullish_div, bearish_div = detect_divergence(
        close, histogram, lookback, pivot_bars
    )

    return macd_line, signal_line, histogram, bullish_div, bearish_div


def macd_divergence_signal(bullish_div: pd.Series,
                           bearish_div: pd.Series,
                           histogram: pd.Series) -> pd.Series:
    """
    Generate trading signals from MACD divergence

    Parameters:
    -----------
    bullish_div : pd.Series
        Bullish divergence series
    bearish_div : pd.Series
        Bearish divergence series
    histogram : pd.Series
        MACD histogram

    Returns:
    --------
    signal : pd.Series
        1 for BUY (bullish divergence), -1 for SELL (bearish divergence), 0 for HOLD
    """
    signal = pd.Series(0, index=bullish_div.index)

    # BUY: Bullish divergence + histogram turning positive
    buy_condition = (bullish_div == 1) & (histogram > 0)
    signal[buy_condition] = 1

    # SELL: Bearish divergence + histogram turning negative
    sell_condition = (bearish_div == 1) & (histogram < 0)
    signal[sell_condition] = -1

    return signal


def macd_divergence_advanced(close: pd.Series,
                             histogram: pd.Series,
                             bullish_div: pd.Series,
                             bearish_div: pd.Series) -> Tuple[pd.Series, pd.Series]:
    """
    Advanced MACD divergence with strength classification

    Returns:
    --------
    divergence_type : pd.Series
        -2: Strong bearish, -1: Weak bearish, 0: None, 1: Weak bullish, 2: Strong bullish
    divergence_strength : pd.Series
        Absolute strength of divergence
    """
    divergence_type = pd.Series(0, index=close.index)
    divergence_strength = pd.Series(0.0, index=close.index)

    # Calculate histogram absolute value for strength
    hist_abs = histogram.abs()

    # Strong bullish: Bullish divergence + histogram > mean
    strong_bullish = (bullish_div == 1) & (hist_abs > hist_abs.rolling(20).mean())
    divergence_type[strong_bullish] = 2
    divergence_strength[strong_bullish] = hist_abs[strong_bullish]

    # Weak bullish: Bullish divergence + histogram <= mean
    weak_bullish = (bullish_div == 1) & (hist_abs <= hist_abs.rolling(20).mean())
    divergence_type[weak_bullish] = 1
    divergence_strength[weak_bullish] = hist_abs[weak_bullish]

    # Strong bearish: Bearish divergence + histogram > mean
    strong_bearish = (bearish_div == 1) & (hist_abs > hist_abs.rolling(20).mean())
    divergence_type[strong_bearish] = -2
    divergence_strength[strong_bearish] = hist_abs[strong_bearish]

    # Weak bearish: Bearish divergence + histogram <= mean
    weak_bearish = (bearish_div == 1) & (hist_abs <= hist_abs.rolling(20).mean())
    divergence_type[weak_bearish] = -1
    divergence_strength[weak_bearish] = hist_abs[weak_bearish]

    return divergence_type, divergence_strength
