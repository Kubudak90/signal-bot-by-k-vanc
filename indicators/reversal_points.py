"""
Reversal Points
Kıvanç Özbilgiç

Multi-method reversal detection combining pivots, divergence, and exhaustion
"""

import pandas as pd
import numpy as np
from typing import Tuple
from .kivanc_base import rsi, ema


def reversal_points(high: pd.Series,
                    low: pd.Series,
                    close: pd.Series,
                    pivot_length: int = 5,
                    rsi_length: int = 14,
                    rsi_threshold: float = 30.0) -> Tuple[pd.Series, pd.Series]:
    """
    Reversal Points Detection

    Combines multiple reversal detection methods:
    - Pivot highs/lows
    - RSI extremes
    - Price exhaustion patterns

    Parameters:
    -----------
    high : pd.Series
        High prices
    low : pd.Series
        Low prices
    close : pd.Series
        Close prices
    pivot_length : int
        Bars on each side for pivot detection (default 5)
    rsi_length : int
        RSI period (default 14)
    rsi_threshold : float
        RSI extreme threshold (default 30, opposite 70)

    Returns:
    --------
    bullish_reversal : pd.Series
        1 where bullish reversal detected, 0 otherwise
    bearish_reversal : pd.Series
        1 where bearish reversal detected, 0 otherwise
    """
    bullish_reversal = pd.Series(0, index=close.index)
    bearish_reversal = pd.Series(0, index=close.index)

    # 1. Pivot detection
    pivot_lows, pivot_highs = _detect_pivots(high, low, pivot_length)

    # 2. RSI extremes
    rsi_values = rsi(close, rsi_length)
    rsi_oversold = rsi_values < rsi_threshold
    rsi_overbought = rsi_values > (100 - rsi_threshold)

    # 3. Price exhaustion (wide candles after move)
    price_range = high - low
    avg_range = price_range.rolling(20).mean()
    wide_candle = price_range > avg_range * 1.5

    # 4. Momentum shift
    momentum = close.diff()
    momentum_shift_up = (momentum > 0) & (momentum.shift(1) < 0)
    momentum_shift_down = (momentum < 0) & (momentum.shift(1) > 0)

    # Combine signals
    # Bullish reversal: pivot low + RSI oversold + momentum shift up
    bullish_reversal[pivot_lows & rsi_oversold & momentum_shift_up] = 1

    # Bearish reversal: pivot high + RSI overbought + momentum shift down
    bearish_reversal[pivot_highs & rsi_overbought & momentum_shift_down] = 1

    return bullish_reversal, bearish_reversal


def _detect_pivots(high: pd.Series,
                   low: pd.Series,
                   length: int) -> Tuple[pd.Series, pd.Series]:
    """
    Detect pivot highs and lows

    Returns:
    --------
    pivot_lows : pd.Series
        True at pivot low points
    pivot_highs : pd.Series
        True at pivot high points
    """
    pivot_lows = pd.Series(False, index=low.index)
    pivot_highs = pd.Series(False, index=high.index)

    for i in range(length, len(low) - length):
        # Pivot low: current low is lowest in window
        left_lows = low.iloc[i - length:i]
        right_lows = low.iloc[i + 1:i + length + 1]
        if (low.iloc[i] <= left_lows.min()) and (low.iloc[i] <= right_lows.min()):
            pivot_lows.iloc[i] = True

        # Pivot high: current high is highest in window
        left_highs = high.iloc[i - length:i]
        right_highs = high.iloc[i + 1:i + length + 1]
        if (high.iloc[i] >= left_highs.max()) and (high.iloc[i] >= right_highs.max()):
            pivot_highs.iloc[i] = True

    return pivot_lows, pivot_highs


def reversal_points_signal(bullish_reversal: pd.Series,
                           bearish_reversal: pd.Series,
                           confirmation_bars: int = 2) -> pd.Series:
    """
    Generate trading signals from reversal points

    Parameters:
    -----------
    bullish_reversal : pd.Series
        Bullish reversal indicators
    bearish_reversal : pd.Series
        Bearish reversal indicators
    confirmation_bars : int
        Number of bars to confirm reversal (default 2)

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=bullish_reversal.index)

    # Look for confirmed reversals
    for i in range(confirmation_bars, len(signal)):
        # BUY: Bullish reversal in recent bars
        if bullish_reversal.iloc[i - confirmation_bars:i + 1].any():
            signal.iloc[i] = 1

        # SELL: Bearish reversal in recent bars
        elif bearish_reversal.iloc[i - confirmation_bars:i + 1].any():
            signal.iloc[i] = -1

    return signal


def reversal_points_with_divergence(high: pd.Series,
                                    low: pd.Series,
                                    close: pd.Series,
                                    rsi_values: pd.Series,
                                    lookback: int = 60) -> Tuple[pd.Series, pd.Series]:
    """
    Enhanced reversal detection with price-RSI divergence

    Returns:
    --------
    bullish_reversal : pd.Series
        Bullish reversal signals (including divergence)
    bearish_reversal : pd.Series
        Bearish reversal signals (including divergence)
    """
    bullish_reversal = pd.Series(0, index=close.index)
    bearish_reversal = pd.Series(0, index=close.index)

    # Get pivot points
    pivot_lows, pivot_highs = _detect_pivots(high, low, 5)

    # Check for divergences at pivots
    for i in range(lookback, len(close)):
        if pivot_lows.iloc[i]:
            # Bullish divergence: price making lower low, RSI making higher low
            recent_pivot_lows = pivot_lows.iloc[i - lookback:i]
            if recent_pivot_lows.any():
                prev_pivot_idx = recent_pivot_lows[::-1].idxmax()
                prev_pivot_loc = close.index.get_loc(prev_pivot_idx)

                if (low.iloc[i] < low.iloc[prev_pivot_loc] and
                    rsi_values.iloc[i] > rsi_values.iloc[prev_pivot_loc]):
                    bullish_reversal.iloc[i] = 1

        if pivot_highs.iloc[i]:
            # Bearish divergence: price making higher high, RSI making lower high
            recent_pivot_highs = pivot_highs.iloc[i - lookback:i]
            if recent_pivot_highs.any():
                prev_pivot_idx = recent_pivot_highs[::-1].idxmax()
                prev_pivot_loc = close.index.get_loc(prev_pivot_idx)

                if (high.iloc[i] > high.iloc[prev_pivot_loc] and
                    rsi_values.iloc[i] < rsi_values.iloc[prev_pivot_loc]):
                    bearish_reversal.iloc[i] = 1

    return bullish_reversal, bearish_reversal


def reversal_points_strength(high: pd.Series,
                             low: pd.Series,
                             close: pd.Series,
                             volume: pd.Series) -> Tuple[pd.Series, pd.Series]:
    """
    Calculate reversal strength using multiple factors

    Returns:
    --------
    bullish_strength : pd.Series
        Bullish reversal strength (0-100)
    bearish_strength : pd.Series
        Bearish reversal strength (0-100)
    """
    bullish_strength = pd.Series(0.0, index=close.index)
    bearish_strength = pd.Series(0.0, index=close.index)

    # RSI component
    rsi_values = rsi(close, 14)
    rsi_bullish = (70 - rsi_values.clip(0, 30)) / 70 * 100
    rsi_bearish = (rsi_values.clip(70, 100) - 30) / 70 * 100

    # Volume component
    avg_volume = volume.rolling(20).mean()
    volume_strength = (volume / avg_volume).clip(0, 3) / 3 * 100

    # Price momentum component
    momentum = close.pct_change(5) * 100
    momentum_bullish = (-momentum.clip(-10, 0)) * 10
    momentum_bearish = (momentum.clip(0, 10)) * 10

    # Combine components
    bullish_strength = (rsi_bullish + volume_strength + momentum_bullish) / 3
    bearish_strength = (rsi_bearish + volume_strength + momentum_bearish) / 3

    return bullish_strength, bearish_strength


def reversal_points_advanced(high: pd.Series,
                             low: pd.Series,
                             close: pd.Series,
                             volume: pd.Series) -> pd.Series:
    """
    Advanced reversal scoring system

    Returns:
    --------
    reversal_score : pd.Series
        Composite reversal score (-100 to +100)
        Positive = bullish reversal
        Negative = bearish reversal
    """
    # Get basic reversal points
    bullish_rev, bearish_rev = reversal_points(high, low, close)

    # Get strength
    bull_strength, bear_strength = reversal_points_strength(high, low, close, volume)

    # Calculate composite score
    reversal_score = pd.Series(0.0, index=close.index)
    reversal_score[bullish_rev == 1] = bull_strength[bullish_rev == 1]
    reversal_score[bearish_rev == 1] = -bear_strength[bearish_rev == 1]

    # Smooth the score
    reversal_score = ema(reversal_score, 3)

    return reversal_score
