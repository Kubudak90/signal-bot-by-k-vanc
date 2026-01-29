"""
Darvas Box
Nicolas Darvas / Kıvanç Özbilgiç

Box (kutu) teorisi - breakout tespiti
"""

import pandas as pd
import numpy as np
from typing import Tuple


def darvas_box(high: pd.Series, low: pd.Series, close: pd.Series,
               box_period: int = 5) -> Tuple[pd.Series, pd.Series, pd.Series]:
    """
    Darvas Box Indicator

    Box üstü/altı oluşturur. Fiyat box'ı kırdığında breakout sinyali.

    Parameters:
    -----------
    high, low, close : pd.Series
        OHLC data
    box_period : int
        Period for box formation (default 5)

    Returns:
    --------
    box_top : pd.Series
        Box top (resistance)
    box_bottom : pd.Series
        Box bottom (support)
    in_box : pd.Series
        1: Price in box, 0: Outside box
    """
    n = len(close)
    box_top = np.zeros(n)
    box_bottom = np.zeros(n)
    in_box = np.ones(n)

    # Initialize first box
    if n > box_period:
        box_top[box_period] = high.iloc[:box_period+1].max()
        box_bottom[box_period] = low.iloc[:box_period+1].min()

    for i in range(box_period + 1, n):
        # Check if price is still in box
        if high.iloc[i] <= box_top[i-1] and low.iloc[i] >= box_bottom[i-1]:
            # Still in box
            box_top[i] = box_top[i-1]
            box_bottom[i] = box_bottom[i-1]
            in_box[i] = 1
        else:
            # Breakout occurred
            in_box[i] = 0

            # Form new box
            lookback_high = high.iloc[max(0, i-box_period):i+1].max()
            lookback_low = low.iloc[max(0, i-box_period):i+1].min()

            # Check if new box is valid (no breakout in lookback period)
            valid_box = True
            for j in range(max(0, i-box_period), i):
                if high.iloc[j] > lookback_high or low.iloc[j] < lookback_low:
                    valid_box = False
                    break

            if valid_box:
                box_top[i] = lookback_high
                box_bottom[i] = lookback_low
            else:
                box_top[i] = box_top[i-1]
                box_bottom[i] = box_bottom[i-1]

    box_top_series = pd.Series(box_top, index=close.index)
    box_bottom_series = pd.Series(box_bottom, index=close.index)
    in_box_series = pd.Series(in_box, index=close.index)

    return box_top_series, box_bottom_series, in_box_series


def darvas_box_signal(close: pd.Series, box_top: pd.Series, box_bottom: pd.Series) -> pd.Series:
    """
    Generate trading signals from Darvas Box

    Parameters:
    -----------
    close : pd.Series
        Close prices
    box_top, box_bottom : pd.Series
        Darvas Box boundaries

    Returns:
    --------
    signal : pd.Series
        1 for BUY (upward breakout), -1 for SELL (downward breakout), 0 for HOLD
    """
    signal = pd.Series(0, index=close.index)

    # BUY: Price breaks above box top
    buy_condition = (
        (close > box_top) &
        (close.shift(1) <= box_top.shift(1))
    )

    # SELL: Price breaks below box bottom
    sell_condition = (
        (close < box_bottom) &
        (close.shift(1) >= box_bottom.shift(1))
    )

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal


def darvas_box_advanced(high: pd.Series, low: pd.Series, close: pd.Series,
                        box_period: int = 5) -> Tuple[pd.Series, pd.Series, pd.Series, pd.Series]:
    """
    Advanced Darvas Box with box strength

    Returns:
    --------
    box_top, box_bottom : pd.Series
        Box boundaries
    signal : pd.Series
        Trading signal
    box_strength : pd.Series
        Box strength (how long price stayed in box)
    """
    box_top, box_bottom, in_box = darvas_box(high, low, close, box_period)

    signal = darvas_box_signal(close, box_top, box_bottom)

    # Calculate box strength (number of consecutive bars in box)
    box_strength = pd.Series(0, index=close.index)
    consecutive_count = 0

    for i in range(len(in_box)):
        if in_box.iloc[i] == 1:
            consecutive_count += 1
        else:
            consecutive_count = 0
        box_strength.iloc[i] = consecutive_count

    return box_top, box_bottom, signal, box_strength
