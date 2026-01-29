"""
Williams Vix Fix
Larry Williams / Kıvanç Özbilgiç

Market bottoms (dip) tespiti için indikatör
"""

import pandas as pd
from typing import Tuple
from .kivanc_base import sma


def williams_vix_fix(close: pd.Series, period: int = 22,
                     bb_length: int = 20, bb_mult: float = 2.0) -> Tuple[pd.Series, pd.Series]:
    """
    Williams Vix Fix - Market Bottoms Indicator

    Parameters:
    -----------
    close : pd.Series
        Close prices
    period : int
        Lookback period for highest close
    bb_length : int
        Bollinger Bands length
    bb_mult : float
        Bollinger Bands multiplier

    Returns:
    --------
    wvf : pd.Series
        Williams Vix Fix value
    signal : pd.Series
        1 when potential bottom detected
    """
    highest_close = close.rolling(window=period).max()
    wvf = ((highest_close - close) / highest_close) * 100

    # Bollinger Bands on WVF
    wvf_sma = sma(wvf, bb_length)
    wvf_std = wvf.rolling(window=bb_length).std()
    wvf_upper = wvf_sma + bb_mult * wvf_std

    # Signal when WVF crosses above upper band (potential bottom)
    signal = (wvf > wvf_upper).astype(int)

    return wvf, signal


def williams_vix_fix_advanced(close: pd.Series,
                               period: int = 22,
                               bb_length: int = 20,
                               bb_mult: float = 2.0,
                               lookback_period: int = 60,
                               high_threshold: float = 80) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Advanced Williams Vix Fix with additional filters

    Parameters:
    -----------
    close : pd.Series
        Close prices
    period : int
        Lookback period
    bb_length : int
        BB length
    bb_mult : float
        BB multiplier
    lookback_period : int
        Lookback for range high/low
    high_threshold : float
        Percentile threshold

    Returns:
    --------
    wvf : pd.Series
        WVF value
    signal : pd.Series
        Trading signal
    strength : pd.Series
        Signal strength (0-100)
    """
    highest_close = close.rolling(window=period).max()
    wvf = ((highest_close - close) / highest_close) * 100

    # Bollinger Bands
    wvf_sma = sma(wvf, bb_length)
    wvf_std = wvf.rolling(window=bb_length).std()
    wvf_upper = wvf_sma + bb_mult * wvf_std

    # Range filter
    wvf_highest = wvf.rolling(window=lookback_period).max()
    wvf_lowest = wvf.rolling(window=lookback_period).min()
    wvf_range = wvf_highest - wvf_lowest

    # Range high filter
    range_high = wvf_lowest + wvf_range * (high_threshold / 100)

    # Signal conditions
    above_upper = wvf > wvf_upper
    above_range_high = wvf > range_high

    signal = pd.Series(0, index=close.index)
    signal[above_upper & above_range_high] = 1

    # Signal strength (0-100)
    strength = ((wvf - wvf_upper) / wvf_std).clip(0, 5) * 20

    return wvf, signal, strength
