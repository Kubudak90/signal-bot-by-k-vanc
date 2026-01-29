"""
Squeeze Momentum Indicator
LazyBear / Kıvanç Özbilgiç

Bollinger Bands ve Keltner Channel sıkışmasını tespit eder
"""

import pandas as pd
from typing import Tuple
from .kivanc_base import sma, atr


def squeeze_momentum(high: pd.Series, low: pd.Series, close: pd.Series,
                     bb_length: int = 20, bb_mult: float = 2.0,
                     kc_length: int = 20, kc_mult: float = 1.5) -> Tuple[pd.Series, pd.Series]:
    """
    Squeeze Momentum Indicator

    Parameters:
    -----------
    high, low, close : pd.Series
        OHLC data
    bb_length : int
        Bollinger Bands length
    bb_mult : float
        Bollinger Bands multiplier
    kc_length : int
        Keltner Channel length
    kc_mult : float
        Keltner Channel multiplier

    Returns:
    --------
    momentum : pd.Series
        Squeeze momentum value
    squeeze_status : pd.Series
        1 = squeeze on, 0 = normal, -1 = squeeze off
    """
    # Bollinger Bands
    bb_basis = sma(close, bb_length)
    bb_dev = close.rolling(window=bb_length).std() * bb_mult
    bb_upper = bb_basis + bb_dev
    bb_lower = bb_basis - bb_dev

    # Keltner Channel
    kc_basis = sma(close, kc_length)
    kc_range = atr(high, low, close, kc_length) * kc_mult
    kc_upper = kc_basis + kc_range
    kc_lower = kc_basis - kc_range

    # Squeeze detection
    squeeze_on = (bb_lower > kc_lower) & (bb_upper < kc_upper)
    squeeze_off = (bb_lower < kc_lower) & (bb_upper > kc_upper)

    # Momentum
    highest_high = high.rolling(window=kc_length).max()
    lowest_low = low.rolling(window=kc_length).min()
    mean_hl = (highest_high + lowest_low) / 2
    mean_close = sma(close, kc_length)

    momentum = close - (mean_hl + mean_close) / 2
    momentum = sma(momentum, kc_length)

    # Squeeze status
    squeeze_status = pd.Series(0, index=close.index)
    squeeze_status[squeeze_on] = 1
    squeeze_status[squeeze_off] = -1

    return momentum, squeeze_status


def squeeze_signal(momentum: pd.Series, squeeze_status: pd.Series) -> pd.Series:
    """
    Generate trading signals from squeeze momentum

    Parameters:
    -----------
    momentum : pd.Series
        Squeeze momentum
    squeeze_status : pd.Series
        Squeeze status

    Returns:
    --------
    signal : pd.Series
        1 for BUY, -1 for SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=momentum.index)

    # BUY: Squeeze fired (off) + momentum positive and increasing
    buy_condition = (
        (squeeze_status == -1) &
        (squeeze_status.shift(1) == 1) &
        (momentum > 0) &
        (momentum > momentum.shift(1))
    )

    # SELL: Squeeze fired (off) + momentum negative and decreasing
    sell_condition = (
        (squeeze_status == -1) &
        (squeeze_status.shift(1) == 1) &
        (momentum < 0) &
        (momentum < momentum.shift(1))
    )

    signal[buy_condition] = 1
    signal[sell_condition] = -1

    return signal
