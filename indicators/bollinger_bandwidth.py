"""
Bollinger BandWidth
John Bollinger / Kıvanç Özbilgiç

Bollinger Bands genişliğini ölçer - volatilite ve squeeze tespiti
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import sma


def bollinger_bandwidth(close: pd.Series, period: int = 20, mult: float = 2.0) -> pd.Series:
    """
    Bollinger BandWidth Indicator

    BandWidth = (Upper Band - Lower Band) / Middle Band
    Düşük BandWidth = squeeze (sıkışma) - breakout için hazır
    Yüksek BandWidth = yüksek volatilite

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
    bandwidth : pd.Series
        BandWidth value (0-100+ arası, genellikle 0-20 arası)
    """
    # Bollinger Bands
    bb_mid = sma(close, period)
    bb_std = close.rolling(window=period).std()
    bb_upper = bb_mid + mult * bb_std
    bb_lower = bb_mid - mult * bb_std

    # BandWidth calculation
    bandwidth = ((bb_upper - bb_lower) / bb_mid) * 100

    return bandwidth


def bollinger_bandwidth_signal(bandwidth: pd.Series, squeeze_threshold: float = 5.0) -> pd.Series:
    """
    Generate trading signals from Bollinger BandWidth

    Parameters:
    -----------
    bandwidth : pd.Series
        BandWidth values
    squeeze_threshold : float
        Threshold for squeeze detection (default 5.0)

    Returns:
    --------
    signal : pd.Series
        1 for BUY (squeeze release upward), -1 for SELL (squeeze release downward), 0 for HOLD
    """
    signal = pd.Series(0, index=bandwidth.index)

    # Squeeze: BandWidth is very low
    squeeze = bandwidth < squeeze_threshold

    # Squeeze release: BandWidth starts expanding after squeeze
    squeeze_release = (bandwidth > bandwidth.shift(1)) & (bandwidth.shift(1) <= squeeze_threshold)

    # Need price direction to determine signal
    # This is a placeholder - real implementation needs price data
    signal[squeeze_release] = 0  # Neutral until we have price direction

    return signal


def bollinger_bandwidth_advanced(close: pd.Series,
                                  period: int = 20,
                                  mult: float = 2.0) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Advanced Bollinger BandWidth with squeeze zones

    Returns:
    --------
    bandwidth : pd.Series
        BandWidth value
    squeeze_zone : pd.Series
        1: In squeeze zone, 0: Normal, -1: High volatility
    signal : pd.Series
        Trading signal
    """
    bandwidth = bollinger_bandwidth(close, period, mult)

    # Calculate percentile thresholds
    bw_low = bandwidth.rolling(window=125).quantile(0.20)   # 20th percentile
    bw_high = bandwidth.rolling(window=125).quantile(0.80)  # 80th percentile

    # Squeeze zones
    squeeze_zone = pd.Series(0, index=close.index)
    squeeze_zone[bandwidth < bw_low] = 1     # Squeeze - breakout potential
    squeeze_zone[bandwidth > bw_high] = -1   # High volatility

    # Signal: Squeeze release with price direction
    signal = pd.Series(0, index=close.index)

    # Detect squeeze release
    for i in range(1, len(bandwidth)):
        if squeeze_zone.iloc[i-1] == 1 and squeeze_zone.iloc[i] == 0:
            # Squeeze released - check price direction
            if close.iloc[i] > close.iloc[i-5]:
                signal.iloc[i] = 1   # Upward breakout
            else:
                signal.iloc[i] = -1  # Downward breakout

    return bandwidth, squeeze_zone, signal
