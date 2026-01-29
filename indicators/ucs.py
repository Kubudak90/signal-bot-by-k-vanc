"""
Universal Channel System (UCS)
Kıvanç Özbilgiç

Multi-purpose channel system combining support/resistance with trend
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import ema, atr


def ucs(high: pd.Series,
        low: pd.Series,
        close: pd.Series,
        length: int = 20,
        multiplier: float = 2.0,
        use_atr: bool = True) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Universal Channel System

    Creates dynamic support/resistance channels using either ATR or standard deviation.
    Combines trend following with mean reversion capabilities.

    Parameters:
    -----------
    high : pd.Series
        High prices
    low : pd.Series
        Low prices
    close : pd.Series
        Close prices
    length : int
        Period for channel calculation (default 20)
    multiplier : float
        Channel width multiplier (default 2.0)
    use_atr : bool
        Use ATR for channel width (True) or StdDev (False)

    Returns:
    --------
    upper_channel : pd.Series
        Upper channel line
    middle_line : pd.Series
        Middle line (basis)
    lower_channel : pd.Series
        Lower channel line
    """
    # Middle line (basis)
    middle_line = ema(close, length)

    if use_atr:
        # ATR-based channels
        atr_val = atr(high, low, close, length)
        channel_width = atr_val * multiplier
    else:
        # Standard deviation based channels
        std_dev = close.rolling(window=length).std()
        channel_width = std_dev * multiplier

    upper_channel = middle_line + channel_width
    lower_channel = middle_line - channel_width

    return upper_channel, middle_line, lower_channel


def ucs_signal(close: pd.Series,
               upper_channel: pd.Series,
               middle_line: pd.Series,
               lower_channel: pd.Series) -> pd.Series:
    """
    Generate trading signals from UCS

    Parameters:
    -----------
    close : pd.Series
        Close prices
    upper_channel : pd.Series
        Upper channel
    middle_line : pd.Series
        Middle line
    lower_channel : pd.Series
        Lower channel

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=close.index)

    # BUY: Price crosses above lower channel (oversold bounce)
    buy_condition = (
        (close > lower_channel) &
        (close.shift(1) <= lower_channel.shift(1))
    )

    # SELL: Price crosses below upper channel (overbought rejection)
    sell_condition = (
        (close < upper_channel) &
        (close.shift(1) >= upper_channel.shift(1))
    )

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal


def ucs_trend_signal(close: pd.Series,
                     middle_line: pd.Series) -> pd.Series:
    """
    Generate trend-following signals from UCS middle line

    Returns:
    --------
    signal : pd.Series
        1 for BUY (uptrend), -1 for SELL (downtrend), 0 for HOLD
    """
    signal = pd.Series(0, index=close.index)

    # BUY: Price crosses above middle line
    signal[(close > middle_line) & (close.shift(1) <= middle_line.shift(1))] = 1

    # SELL: Price crosses below middle line
    signal[(close < middle_line) & (close.shift(1) >= middle_line.shift(1))] = -1

    return signal


def ucs_channel_position(close: pd.Series,
                         upper_channel: pd.Series,
                         lower_channel: pd.Series) -> pd.Series:
    """
    Calculate position within channel (like Bollinger %B)

    Returns:
    --------
    position : pd.Series
        0.0 at lower channel, 0.5 at middle, 1.0 at upper channel
    """
    channel_width = upper_channel - lower_channel
    position = (close - lower_channel) / channel_width
    position = position.clip(0, 1)  # Limit to 0-1 range

    return position


def ucs_breakout_signal(close: pd.Series,
                        upper_channel: pd.Series,
                        lower_channel: pd.Series,
                        volume: pd.Series = None) -> pd.Series:
    """
    Generate breakout signals when price breaks channels

    Returns:
    --------
    signal : pd.Series
        1 for bullish breakout, -1 for bearish breakout, 0 for no breakout
    """
    signal = pd.Series(0, index=close.index)

    # Bullish breakout: Close above upper channel
    bullish_breakout = (
        (close > upper_channel) &
        (close.shift(1) <= upper_channel.shift(1))
    )

    # Bearish breakdown: Close below lower channel
    bearish_breakdown = (
        (close < lower_channel) &
        (close.shift(1) >= lower_channel.shift(1))
    )

    # Volume confirmation (optional)
    if volume is not None:
        avg_volume = volume.rolling(20).mean()
        volume_surge = volume > avg_volume * 1.5

        bullish_breakout = bullish_breakout & volume_surge
        bearish_breakdown = bearish_breakdown & volume_surge

    signal[bullish_breakout] = 1
    signal[bearish_breakdown] = -1

    return signal


def ucs_advanced(close: pd.Series,
                 upper_channel: pd.Series,
                 middle_line: pd.Series,
                 lower_channel: pd.Series) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Advanced UCS analysis

    Returns:
    --------
    channel_width : pd.Series
        Distance between upper and lower channels (volatility)
    trend_strength : pd.Series
        Distance of price from middle line (normalized)
    squeeze_indicator : pd.Series
        Channel width relative to recent average (squeeze detection)
    """
    # Channel width (volatility measure)
    channel_width = upper_channel - lower_channel

    # Trend strength (normalized distance from middle)
    distance_from_middle = close - middle_line
    trend_strength = distance_from_middle / channel_width * 100

    # Squeeze indicator (narrow channels = potential breakout)
    avg_width = channel_width.rolling(50).mean()
    squeeze_indicator = (channel_width / avg_width * 100).fillna(100)

    return channel_width, trend_strength, squeeze_indicator


def ucs_multi_timeframe(high: pd.Series,
                        low: pd.Series,
                        close: pd.Series,
                        short_length: int = 10,
                        long_length: int = 50) -> Tuple[pd.Series, pd.Series]:
    """
    Multi-timeframe UCS analysis

    Returns:
    --------
    short_signal : pd.Series
        Short-term UCS signal
    long_signal : pd.Series
        Long-term UCS signal
    """
    # Short-term UCS
    upper_s, middle_s, lower_s = ucs(high, low, close, short_length, 2.0)
    short_signal = ucs_trend_signal(close, middle_s)

    # Long-term UCS
    upper_l, middle_l, lower_l = ucs(high, low, close, long_length, 2.0)
    long_signal = ucs_trend_signal(close, middle_l)

    return short_signal, long_signal
