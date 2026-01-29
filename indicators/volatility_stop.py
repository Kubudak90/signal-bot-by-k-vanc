"""
Volatility Stop
Based on Average True Range with adaptive trailing

Similar to ATR Trailing Stop but with different calculation method
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import atr, ema


def volatility_stop(high: pd.Series,
                    low: pd.Series,
                    close: pd.Series,
                    period: int = 20,
                    multiplier: float = 2.0) -> Tuple[pd.Series, pd.Series]:
    """
    Volatility Stop

    Trailing stop based on volatility (ATR).
    Uses highest/lowest with ATR offset.

    Parameters:
    -----------
    high : pd.Series
        High prices
    low : pd.Series
        Low prices
    close : pd.Series
        Close prices
    period : int
        Period for calculations (default 20)
    multiplier : float
        ATR multiplier (default 2.0)

    Returns:
    --------
    vstop : pd.Series
        Volatility stop level
    trend : pd.Series
        Trend direction (1 for up, -1 for down)
    """
    # Calculate ATR
    atr_val = atr(high, low, close, period)

    # Calculate highest/lowest
    highest = high.rolling(window=period).max()
    lowest = low.rolling(window=period).min()

    # Initialize arrays
    n = len(close)
    vstop = pd.Series(0.0, index=close.index)
    trend = pd.Series(1, index=close.index)

    # Initial vstop
    vstop.iloc[0] = close.iloc[0]

    for i in range(1, n):
        # Calculate potential stops
        long_stop = close.iloc[i] - atr_val.iloc[i] * multiplier
        short_stop = close.iloc[i] + atr_val.iloc[i] * multiplier

        if trend.iloc[i-1] == 1:
            # Uptrend
            vstop.iloc[i] = max(long_stop, vstop.iloc[i-1])

            # Check for reversal
            if close.iloc[i] <= vstop.iloc[i]:
                trend.iloc[i] = -1
                vstop.iloc[i] = short_stop
            else:
                trend.iloc[i] = 1
        else:
            # Downtrend
            vstop.iloc[i] = min(short_stop, vstop.iloc[i-1])

            # Check for reversal
            if close.iloc[i] >= vstop.iloc[i]:
                trend.iloc[i] = 1
                vstop.iloc[i] = long_stop
            else:
                trend.iloc[i] = -1

    return vstop, trend


def volatility_stop_signal(close: pd.Series,
                           vstop: pd.Series,
                           trend: pd.Series) -> pd.Series:
    """
    Generate trading signals from Volatility Stop

    Parameters:
    -----------
    close : pd.Series
        Close prices
    vstop : pd.Series
        Volatility stop levels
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


def volatility_stop_distance(close: pd.Series,
                             vstop: pd.Series,
                             trend: pd.Series) -> Tuple[pd.Series, pd.Series]:
    """
    Calculate distance to vstop

    Returns:
    --------
    distance : pd.Series
        Absolute distance
    distance_pct : pd.Series
        Distance as percentage
    """
    distance = pd.Series(0.0, index=close.index)

    # Distance depends on trend
    distance[trend == 1] = close[trend == 1] - vstop[trend == 1]
    distance[trend == -1] = vstop[trend == -1] - close[trend == -1]

    distance_pct = (distance / close * 100).fillna(0)

    return distance, distance_pct


def volatility_stop_adaptive(high: pd.Series,
                             low: pd.Series,
                             close: pd.Series,
                             period: int = 20,
                             base_multiplier: float = 2.0,
                             adaptive: bool = True) -> Tuple[pd.Series, pd.Series]:
    """
    Adaptive Volatility Stop

    Adjusts multiplier based on market conditions.

    Parameters:
    -----------
    high : pd.Series
        High prices
    low : pd.Series
        Low prices
    close : pd.Series
        Close prices
    period : int
        Period (default 20)
    base_multiplier : float
        Base multiplier (default 2.0)
    adaptive : bool
        Enable adaptive adjustment (default True)

    Returns:
    --------
    vstop : pd.Series
        Adaptive volatility stop
    trend : pd.Series
        Trend direction
    """
    if adaptive:
        # Calculate volatility regime
        atr_val = atr(high, low, close, period)
        atr_sma = atr_val.rolling(50).mean()
        volatility_regime = (atr_val / atr_sma).fillna(1)

        # Adjust multiplier
        # High vol = wider stops
        # Low vol = tighter stops
        adjusted_mult = base_multiplier * volatility_regime

        # Apply adaptive vstop
        vstop = pd.Series(0.0, index=close.index)
        trend = pd.Series(1, index=close.index)

        vstop.iloc[0] = close.iloc[0]

        for i in range(1, len(close)):
            long_stop = close.iloc[i] - atr_val.iloc[i] * adjusted_mult.iloc[i]
            short_stop = close.iloc[i] + atr_val.iloc[i] * adjusted_mult.iloc[i]

            if trend.iloc[i-1] == 1:
                vstop.iloc[i] = max(long_stop, vstop.iloc[i-1])
                if close.iloc[i] <= vstop.iloc[i]:
                    trend.iloc[i] = -1
                    vstop.iloc[i] = short_stop
                else:
                    trend.iloc[i] = 1
            else:
                vstop.iloc[i] = min(short_stop, vstop.iloc[i-1])
                if close.iloc[i] >= vstop.iloc[i]:
                    trend.iloc[i] = 1
                    vstop.iloc[i] = long_stop
                else:
                    trend.iloc[i] = -1

        return vstop, trend
    else:
        return volatility_stop(high, low, close, period, base_multiplier)


def volatility_stop_bands(high: pd.Series,
                         low: pd.Series,
                         close: pd.Series,
                         vstop: pd.Series,
                         trend: pd.Series,
                         band_multiplier: float = 1.0) -> Tuple[pd.Series, pd.Series]:
    """
    Create upper and lower bands around vstop

    Returns:
    --------
    upper_band : pd.Series
        Upper volatility band
    lower_band : pd.Series
        Lower volatility band
    """
    atr_val = atr(high, low, close, 20)

    upper_band = vstop + atr_val * band_multiplier
    lower_band = vstop - atr_val * band_multiplier

    return upper_band, lower_band


def volatility_stop_advanced(high: pd.Series,
                             low: pd.Series,
                             close: pd.Series,
                             vstop: pd.Series,
                             trend: pd.Series) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Advanced Volatility Stop analysis

    Returns:
    --------
    volatility_ratio : pd.Series
        Current volatility vs average
    trend_quality : pd.Series
        Quality of current trend
    stop_efficiency : pd.Series
        Stop loss efficiency score
    """
    # Volatility ratio
    atr_val = atr(high, low, close, 20)
    atr_avg = atr_val.rolling(50).mean()
    volatility_ratio = (atr_val / atr_avg).fillna(1)

    # Trend quality (duration + consistency)
    trend_duration = pd.Series(0, index=close.index)
    count = 0
    for i in range(1, len(trend)):
        if trend.iloc[i] == trend.iloc[i-1]:
            count += 1
        else:
            count = 1
        trend_duration.iloc[i] = count

    # Distance consistency
    distance, _ = volatility_stop_distance(close, vstop, trend)
    distance_std = distance.rolling(10).std()
    distance_mean = distance.rolling(10).mean()
    consistency = (1 - (distance_std / distance_mean).clip(0, 1)).fillna(0.5) * 100

    trend_quality = (trend_duration / 20 * 100).clip(0, 100) * 0.5 + consistency * 0.5

    # Stop efficiency (risk-reward)
    stop_distance = distance
    potential_profit = stop_distance * 2  # Assume 2:1 reward
    stop_efficiency = (potential_profit / stop_distance).clip(0, 5) / 5 * 100

    return volatility_ratio, trend_quality, stop_efficiency


def volatility_stop_profit_target(close: pd.Series,
                                  vstop: pd.Series,
                                  trend: pd.Series,
                                  risk_reward: float = 2.0) -> pd.Series:
    """
    Calculate profit targets based on vstop risk

    Parameters:
    -----------
    close : pd.Series
        Close prices
    vstop : pd.Series
        Volatility stop levels
    trend : pd.Series
        Trend direction
    risk_reward : float
        Risk-reward ratio (default 2.0)

    Returns:
    --------
    target : pd.Series
        Profit target levels
    """
    # Calculate risk
    distance, _ = volatility_stop_distance(close, vstop, trend)

    # Calculate target
    target = pd.Series(0.0, index=close.index)
    target[trend == 1] = close[trend == 1] + distance[trend == 1] * risk_reward
    target[trend == -1] = close[trend == -1] - distance[trend == -1] * risk_reward

    return target


def volatility_stop_multi_timeframe(high: pd.Series,
                                    low: pd.Series,
                                    close: pd.Series,
                                    short_period: int = 10,
                                    long_period: int = 30) -> Tuple[pd.Series, pd.Series]:
    """
    Multi-timeframe Volatility Stop

    Returns:
    --------
    short_trend : pd.Series
        Short-term trend
    long_trend : pd.Series
        Long-term trend
    """
    # Short-term
    vstop_s, trend_s = volatility_stop(high, low, close, short_period, 2.0)

    # Long-term
    vstop_l, trend_l = volatility_stop(high, low, close, long_period, 2.5)

    return trend_s, trend_l


def volatility_stop_with_ma_filter(high: pd.Series,
                                   low: pd.Series,
                                   close: pd.Series,
                                   ma_period: int = 50) -> pd.Series:
    """
    Volatility Stop with moving average filter

    Only take signals in direction of MA trend.

    Returns:
    --------
    signal : pd.Series
        Filtered signals
    """
    vstop, trend = volatility_stop(high, low, close, 20, 2.0)
    signal = volatility_stop_signal(close, vstop, trend)

    # MA filter
    ma = close.rolling(window=ma_period).mean()
    ma_trend = pd.Series(0, index=close.index)
    ma_trend[close > ma] = 1
    ma_trend[close < ma] = -1

    # Filter signals
    filtered = pd.Series(0, index=close.index)
    filtered[(signal == 1) & (ma_trend == 1)] = 1
    filtered[(signal == -1) & (ma_trend == -1)] = -1

    return filtered
