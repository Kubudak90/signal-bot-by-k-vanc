"""
MOST (Moving Stop Loss)
Anıl Özekşi / Kıvanç Özbilgiç

ATR-based trailing stop loss indicator
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import atr, ema


def most(high: pd.Series,
         low: pd.Series,
         close: pd.Series,
         period: int = 10,
         multiplier: float = 2.5,
         method: str = 'EMA') -> Tuple[pd.Series, pd.Series]:
    """
    MOST (Moving Stop Loss)

    Dynamically adjusts stop loss levels based on volatility (ATR).
    Trails price movement and provides trend direction.

    Parameters:
    -----------
    high : pd.Series
        High prices
    low : pd.Series
        Low prices
    close : pd.Series
        Close prices
    period : int
        ATR calculation period (default 10)
    multiplier : float
        ATR multiplier for stop distance (default 2.5)
    method : str
        Moving average method: 'EMA' or 'SMA' (default 'EMA')

    Returns:
    --------
    most_line : pd.Series
        MOST trailing stop line
    trend : pd.Series
        Trend direction (1 for up, -1 for down)
    """
    # Calculate ATR
    atr_val = atr(high, low, close, period)

    # Calculate moving average based on method
    if method == 'EMA':
        from .kivanc_base import ema
        ma = ema(close, period)
    else:  # SMA
        ma = close.rolling(window=period).mean()

    # Initialize arrays
    n = len(close)
    most_line = pd.Series(0.0, index=close.index)
    trend = pd.Series(1, index=close.index)

    # Calculate MOST
    for i in range(1, n):
        if trend.iloc[i-1] == 1:
            # Uptrend: MOST below price
            most_line.iloc[i] = max(
                ma.iloc[i] - atr_val.iloc[i] * multiplier,
                most_line.iloc[i-1] if i > 1 else 0
            )
            # Check for trend change
            if close.iloc[i] < most_line.iloc[i]:
                trend.iloc[i] = -1
                most_line.iloc[i] = ma.iloc[i] + atr_val.iloc[i] * multiplier
            else:
                trend.iloc[i] = 1
        else:
            # Downtrend: MOST above price
            most_line.iloc[i] = min(
                ma.iloc[i] + atr_val.iloc[i] * multiplier,
                most_line.iloc[i-1] if i > 1 else float('inf')
            )
            # Check for trend change
            if close.iloc[i] > most_line.iloc[i]:
                trend.iloc[i] = 1
                most_line.iloc[i] = ma.iloc[i] - atr_val.iloc[i] * multiplier
            else:
                trend.iloc[i] = -1

    return most_line, trend


def most_signal(close: pd.Series,
                most_line: pd.Series,
                trend: pd.Series) -> pd.Series:
    """
    Generate trading signals from MOST

    Parameters:
    -----------
    close : pd.Series
        Close prices
    most_line : pd.Series
        MOST line
    trend : pd.Series
        Trend direction

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=close.index)

    # BUY: Trend changes to uptrend
    signal[(trend == 1) & (trend.shift(1) == -1)] = 1

    # SELL: Trend changes to downtrend
    signal[(trend == -1) & (trend.shift(1) == 1)] = -1

    return signal


def most_stop_loss(close: pd.Series,
                   most_line: pd.Series,
                   trend: pd.Series,
                   position: str = 'long') -> pd.Series:
    """
    Calculate stop loss levels for positions

    Parameters:
    -----------
    close : pd.Series
        Close prices
    most_line : pd.Series
        MOST line
    trend : pd.Series
        Trend direction
    position : str
        'long' or 'short' (default 'long')

    Returns:
    --------
    stop_loss : pd.Series
        Stop loss levels
    """
    stop_loss = pd.Series(0.0, index=close.index)

    if position == 'long':
        # Long position: use MOST as stop loss when in uptrend
        stop_loss[trend == 1] = most_line[trend == 1]
    else:  # short
        # Short position: use MOST as stop loss when in downtrend
        stop_loss[trend == -1] = most_line[trend == -1]

    return stop_loss


def most_profit_target(close: pd.Series,
                       most_line: pd.Series,
                       trend: pd.Series,
                       risk_reward: float = 2.0) -> Tuple[pd.Series, pd.Series]:
    """
    Calculate profit targets based on risk-reward ratio

    Parameters:
    -----------
    close : pd.Series
        Close prices
    most_line : pd.Series
        MOST line
    trend : pd.Series
        Trend direction
    risk_reward : float
        Risk-reward ratio (default 2.0)

    Returns:
    --------
    long_target : pd.Series
        Long position profit target
    short_target : pd.Series
        Short position profit target
    """
    # Calculate risk (distance to MOST)
    risk = (close - most_line).abs()

    # Profit target = entry + (risk * risk_reward)
    long_target = pd.Series(0.0, index=close.index)
    short_target = pd.Series(0.0, index=close.index)

    # Long targets (when in uptrend)
    long_target[trend == 1] = close[trend == 1] + risk[trend == 1] * risk_reward

    # Short targets (when in downtrend)
    short_target[trend == -1] = close[trend == -1] - risk[trend == -1] * risk_reward

    return long_target, short_target


def most_advanced(close: pd.Series,
                  most_line: pd.Series,
                  trend: pd.Series) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Advanced MOST analysis

    Returns:
    --------
    distance : pd.Series
        Distance between price and MOST (risk)
    distance_pct : pd.Series
        Distance as percentage of price
    trend_strength : pd.Series
        Trend strength based on distance
    """
    # Distance to MOST
    distance = (close - most_line).abs()

    # Distance as percentage
    distance_pct = (distance / close * 100).fillna(0)

    # Trend strength: larger distance = stronger trend
    # Normalize to 0-100
    max_distance = distance.rolling(50).max()
    trend_strength = (distance / max_distance * 100).fillna(0).clip(0, 100)

    return distance, distance_pct, trend_strength


def most_multi_timeframe(high: pd.Series,
                         low: pd.Series,
                         close: pd.Series,
                         short_period: int = 10,
                         long_period: int = 20) -> Tuple[pd.Series, pd.Series]:
    """
    Multi-timeframe MOST analysis

    Returns:
    --------
    short_trend : pd.Series
        Short-term trend
    long_trend : pd.Series
        Long-term trend
    """
    # Short-term MOST
    most_short, trend_short = most(high, low, close, short_period, 2.5)

    # Long-term MOST
    most_long, trend_long = most(high, low, close, long_period, 2.5)

    return trend_short, trend_long


def most_with_confirmation(close: pd.Series,
                           most_line: pd.Series,
                           trend: pd.Series,
                           confirmation_bars: int = 2) -> pd.Series:
    """
    MOST signals with trend confirmation

    Returns:
    --------
    signal : pd.Series
        1 for confirmed BUY, -1 for confirmed SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=close.index)

    # Confirm trend after N bars
    for i in range(confirmation_bars, len(trend)):
        # BUY: Uptrend confirmed for N bars
        if (trend.iloc[i-confirmation_bars:i+1] == 1).all():
            # And trend just changed
            if trend.iloc[i-confirmation_bars-1] == -1:
                signal.iloc[i] = 1

        # SELL: Downtrend confirmed for N bars
        elif (trend.iloc[i-confirmation_bars:i+1] == -1).all():
            # And trend just changed
            if trend.iloc[i-confirmation_bars-1] == 1:
                signal.iloc[i] = -1

    return signal
