"""
Isolated Peaks and Troughs
Kıvanç Özbilgiç

Tespit eder:
- İzole tepe (isolated peak): Yüksek nokta etrafında daha düşük noktalar
- İzole dip (isolated trough): Düşük nokta etrafında daha yüksek noktalar
"""

import pandas as pd
import numpy as np
from typing import Tuple


def find_isolated_peaks(high: pd.Series,
                        low: pd.Series,
                        left_bars: int = 5,
                        right_bars: int = 5) -> Tuple[pd.Series, pd.Series]:
    """
    Find isolated peaks (highs) and troughs (lows)

    Parameters:
    -----------
    high : pd.Series
        High prices
    low : pd.Series
        Low prices
    left_bars : int
        Number of bars to the left (default 5)
    right_bars : int
        Number of bars to the right (default 5)

    Returns:
    --------
    isolated_peaks : pd.Series
        1 where isolated peak exists (potential reversal from uptrend)
    isolated_troughs : pd.Series
        1 where isolated trough exists (potential reversal from downtrend)
    """
    n = len(high)
    isolated_peaks = pd.Series(0, index=high.index)
    isolated_troughs = pd.Series(0, index=low.index)

    for i in range(left_bars, n - right_bars):
        # Check for isolated peak
        # Current high must be highest in window
        is_peak = True
        for j in range(i - left_bars, i + right_bars + 1):
            if j != i and high.iloc[j] >= high.iloc[i]:
                is_peak = False
                break

        if is_peak:
            isolated_peaks.iloc[i] = 1

        # Check for isolated trough
        # Current low must be lowest in window
        is_trough = True
        for j in range(i - left_bars, i + right_bars + 1):
            if j != i and low.iloc[j] <= low.iloc[i]:
                is_trough = False
                break

        if is_trough:
            isolated_troughs.iloc[i] = 1

    return isolated_peaks, isolated_troughs


def isolated_peaks_with_confirmation(high: pd.Series,
                                     low: pd.Series,
                                     close: pd.Series,
                                     left_bars: int = 5,
                                     right_bars: int = 5,
                                     confirmation_bars: int = 2) -> Tuple[pd.Series, pd.Series]:
    """
    Find isolated peaks/troughs with price confirmation

    Confirmation: Price must move away from peak/trough

    Parameters:
    -----------
    high : pd.Series
        High prices
    low : pd.Series
        Low prices
    close : pd.Series
        Close prices
    left_bars : int
        Bars to the left
    right_bars : int
        Bars to the right
    confirmation_bars : int
        Bars for confirmation (default 2)

    Returns:
    --------
    confirmed_peaks : pd.Series
        Confirmed isolated peaks
    confirmed_troughs : pd.Series
        Confirmed isolated troughs
    """
    # Find basic peaks/troughs
    peaks, troughs = find_isolated_peaks(high, low, left_bars, right_bars)

    n = len(close)
    confirmed_peaks = pd.Series(0, index=high.index)
    confirmed_troughs = pd.Series(0, index=low.index)

    for i in range(n - confirmation_bars):
        # Confirm peak: Close moves below peak
        if peaks.iloc[i] == 1:
            peak_high = high.iloc[i]
            # Check if price moved down after peak
            if i + confirmation_bars < n:
                future_closes = close.iloc[i + 1:i + confirmation_bars + 1]
                if all(future_closes < peak_high):
                    confirmed_peaks.iloc[i] = 1

        # Confirm trough: Close moves above trough
        if troughs.iloc[i] == 1:
            trough_low = low.iloc[i]
            # Check if price moved up after trough
            if i + confirmation_bars < n:
                future_closes = close.iloc[i + 1:i + confirmation_bars + 1]
                if all(future_closes > trough_low):
                    confirmed_troughs.iloc[i] = 1

    return confirmed_peaks, confirmed_troughs


def isolated_peaks_signal(peaks: pd.Series, troughs: pd.Series) -> pd.Series:
    """
    Generate trading signals from isolated peaks/troughs

    Parameters:
    -----------
    peaks : pd.Series
        Isolated peaks (sell signals)
    troughs : pd.Series
        Isolated troughs (buy signals)

    Returns:
    --------
    signal : pd.Series
        1 for BUY (isolated trough), -1 for SELL (isolated peak), 0 for HOLD
    """
    signal = pd.Series(0, index=peaks.index)

    # BUY: Isolated trough detected (reversal from downtrend)
    signal[troughs == 1] = 1

    # SELL: Isolated peak detected (reversal from uptrend)
    signal[peaks == 1] = -1

    return signal


def isolated_peaks_strength(high: pd.Series,
                            low: pd.Series,
                            peaks: pd.Series,
                            troughs: pd.Series,
                            lookback: int = 20) -> pd.Series:
    """
    Calculate strength of isolated peaks/troughs

    Strength based on how extreme the peak/trough is compared to recent range

    Returns:
    --------
    strength : pd.Series
        Signal strength (0-100)
    """
    strength = pd.Series(0.0, index=high.index)

    # Calculate rolling range
    rolling_high = high.rolling(lookback).max()
    rolling_low = low.rolling(lookback).min()
    rolling_range = rolling_high - rolling_low

    # Peak strength: How far above recent prices
    peak_mask = peaks == 1
    if peak_mask.any():
        peak_distance = (high[peak_mask] - rolling_low[peak_mask]) / rolling_range[peak_mask]
        strength[peak_mask] = peak_distance * 100

    # Trough strength: How far below recent prices
    trough_mask = troughs == 1
    if trough_mask.any():
        trough_distance = (rolling_high[trough_mask] - low[trough_mask]) / rolling_range[trough_mask]
        strength[trough_mask] = trough_distance * 100

    strength = strength.fillna(0)
    strength = strength.clip(0, 100)

    return strength


def isolated_peaks_advanced(high: pd.Series,
                            low: pd.Series,
                            close: pd.Series,
                            left_bars: int = 5,
                            right_bars: int = 5) -> Tuple[pd.Series, pd.Series, pd.Series, pd.Series]:
    """
    Advanced isolated peaks analysis

    Returns both basic and confirmed signals

    Returns:
    --------
    basic_peaks : pd.Series
        Basic isolated peaks
    basic_troughs : pd.Series
        Basic isolated troughs
    confirmed_peaks : pd.Series
        Confirmed isolated peaks
    confirmed_troughs : pd.Series
        Confirmed isolated troughs
    """
    # Basic signals
    basic_peaks, basic_troughs = find_isolated_peaks(high, low, left_bars, right_bars)

    # Confirmed signals
    confirmed_peaks, confirmed_troughs = isolated_peaks_with_confirmation(
        high, low, close, left_bars, right_bars, confirmation_bars=2
    )

    return basic_peaks, basic_troughs, confirmed_peaks, confirmed_troughs


def count_recent_peaks_troughs(peaks: pd.Series,
                               troughs: pd.Series,
                               window: int = 50) -> Tuple[pd.Series, pd.Series]:
    """
    Count recent peaks and troughs in rolling window

    Useful for identifying choppy vs trending markets

    Returns:
    --------
    peak_count : pd.Series
        Number of peaks in recent window
    trough_count : pd.Series
        Number of troughs in recent window
    """
    peak_count = peaks.rolling(window).sum()
    trough_count = troughs.rolling(window).sum()

    return peak_count, trough_count
