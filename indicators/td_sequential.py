"""
TD Sequential
Tom DeMark / Kıvanç Özbilgiç

Sequential pattern recognition for trend exhaustion and reversal
"""

import pandas as pd
import numpy as np
from typing import Tuple


def td_setup(close: pd.Series, lookback: int = 4) -> Tuple[pd.Series, pd.Series]:
    """
    TD Setup Phase

    Identifies consecutive closes higher/lower than 4 bars ago.
    Setup completes at 9 consecutive bars.

    Parameters:
    -----------
    close : pd.Series
        Close prices
    lookback : int
        Lookback period for comparison (default 4)

    Returns:
    --------
    buy_setup : pd.Series
        Buy setup count (1-9), 0 otherwise
    sell_setup : pd.Series
        Sell setup count (1-9), 0 otherwise
    """
    n = len(close)
    buy_setup = pd.Series(0, index=close.index)
    sell_setup = pd.Series(0, index=close.index)

    buy_count = 0
    sell_count = 0

    for i in range(lookback, n):
        # Buy Setup: Close < Close[4]
        if close.iloc[i] < close.iloc[i - lookback]:
            buy_count += 1
            sell_count = 0
            buy_setup.iloc[i] = min(buy_count, 9)
        # Sell Setup: Close > Close[4]
        elif close.iloc[i] > close.iloc[i - lookback]:
            sell_count += 1
            buy_count = 0
            sell_setup.iloc[i] = min(sell_count, 9)
        else:
            buy_count = 0
            sell_count = 0

    return buy_setup, sell_setup


def td_countdown(close: pd.Series,
                 high: pd.Series,
                 low: pd.Series,
                 buy_setup: pd.Series,
                 sell_setup: pd.Series) -> Tuple[pd.Series, pd.Series]:
    """
    TD Countdown Phase

    Follows setup completion. Counts bars where:
    - Buy: Close <= Low[2]
    - Sell: Close >= High[2]

    Countdown completes at 13.

    Parameters:
    -----------
    close : pd.Series
        Close prices
    high : pd.Series
        High prices
    low : pd.Series
        Low prices
    buy_setup : pd.Series
        Buy setup values
    sell_setup : pd.Series
        Sell setup values

    Returns:
    --------
    buy_countdown : pd.Series
        Buy countdown (1-13), 0 otherwise
    sell_countdown : pd.Series
        Sell countdown (1-13), 0 otherwise
    """
    n = len(close)
    buy_countdown = pd.Series(0, index=close.index)
    sell_countdown = pd.Series(0, index=close.index)

    buy_count = 0
    sell_count = 0
    buy_active = False
    sell_active = False

    for i in range(2, n):
        # Activate countdown after setup completion
        if buy_setup.iloc[i] == 9:
            buy_active = True
            buy_count = 0

        if sell_setup.iloc[i] == 9:
            sell_active = True
            sell_count = 0

        # Buy countdown
        if buy_active:
            if close.iloc[i] <= low.iloc[i - 2]:
                buy_count += 1
                buy_countdown.iloc[i] = min(buy_count, 13)

                if buy_count >= 13:
                    buy_active = False
            else:
                buy_countdown.iloc[i] = buy_count

        # Sell countdown
        if sell_active:
            if close.iloc[i] >= high.iloc[i - 2]:
                sell_count += 1
                sell_countdown.iloc[i] = min(sell_count, 13)

                if sell_count >= 13:
                    sell_active = False
            else:
                sell_countdown.iloc[i] = sell_count

    return buy_countdown, sell_countdown


def td_sequential(high: pd.Series,
                  low: pd.Series,
                  close: pd.Series) -> Tuple[pd.Series, pd.Series, pd.Series, pd.Series]:
    """
    Complete TD Sequential Indicator

    Combines Setup and Countdown phases.

    Parameters:
    -----------
    high : pd.Series
        High prices
    low : pd.Series
        Low prices
    close : pd.Series
        Close prices

    Returns:
    --------
    buy_setup : pd.Series
        Buy setup count (1-9)
    sell_setup : pd.Series
        Sell setup count (1-9)
    buy_countdown : pd.Series
        Buy countdown (1-13)
    sell_countdown : pd.Series
        Sell countdown (1-13)
    """
    # Phase 1: Setup
    buy_setup, sell_setup = td_setup(close)

    # Phase 2: Countdown
    buy_countdown, sell_countdown = td_countdown(
        close, high, low, buy_setup, sell_setup
    )

    return buy_setup, sell_setup, buy_countdown, sell_countdown


def td_sequential_signal(buy_setup: pd.Series,
                         sell_setup: pd.Series,
                         buy_countdown: pd.Series,
                         sell_countdown: pd.Series) -> pd.Series:
    """
    Generate trading signals from TD Sequential

    Parameters:
    -----------
    buy_setup : pd.Series
        Buy setup values
    sell_setup : pd.Series
        Sell setup values
    buy_countdown : pd.Series
        Buy countdown values
    sell_countdown : pd.Series
        Sell countdown values

    Returns:
    --------
    signal : pd.Series
        1 for BUY (downtrend exhaustion), -1 for SELL (uptrend exhaustion), 0 for HOLD
    """
    signal = pd.Series(0, index=buy_setup.index)

    # BUY: Buy countdown completes (13)
    # This indicates downtrend exhaustion
    buy_condition = (buy_countdown == 13) & (buy_countdown.shift(1) < 13)
    signal[buy_condition] = 1

    # SELL: Sell countdown completes (13)
    # This indicates uptrend exhaustion
    sell_condition = (sell_countdown == 13) & (sell_countdown.shift(1) < 13)
    signal[sell_condition] = -1

    return signal


def td_sequential_early_signal(buy_setup: pd.Series,
                                sell_setup: pd.Series,
                                buy_countdown: pd.Series,
                                sell_countdown: pd.Series) -> pd.Series:
    """
    Generate early signals from TD Sequential

    Signals at setup completion (9) rather than waiting for countdown (13)

    Returns:
    --------
    signal : pd.Series
        1 for early BUY, -1 for early SELL, 0 for HOLD
    """
    signal = pd.Series(0, index=buy_setup.index)

    # Early BUY: Buy setup completes (9)
    early_buy = (buy_setup == 9) & (buy_setup.shift(1) < 9)
    signal[early_buy] = 1

    # Early SELL: Sell setup completes (9)
    early_sell = (sell_setup == 9) & (sell_setup.shift(1) < 9)
    signal[early_sell] = -1

    return signal


def td_sequential_advanced(buy_setup: pd.Series,
                           sell_setup: pd.Series,
                           buy_countdown: pd.Series,
                           sell_countdown: pd.Series) -> Tuple[pd.Series, pd.Series]:
    """
    Advanced TD Sequential analysis

    Returns:
    --------
    phase : pd.Series
        0: No pattern, 1: Buy setup, 2: Buy countdown, -1: Sell setup, -2: Sell countdown
    progress : pd.Series
        Pattern progress percentage (0-100)
    """
    phase = pd.Series(0, index=buy_setup.index)
    progress = pd.Series(0.0, index=buy_setup.index)

    # Buy setup phase
    buy_setup_active = buy_setup > 0
    phase[buy_setup_active] = 1
    progress[buy_setup_active] = (buy_setup[buy_setup_active] / 9) * 100

    # Buy countdown phase
    buy_countdown_active = buy_countdown > 0
    phase[buy_countdown_active] = 2
    progress[buy_countdown_active] = (buy_countdown[buy_countdown_active] / 13) * 100

    # Sell setup phase
    sell_setup_active = sell_setup > 0
    phase[sell_setup_active] = -1
    progress[sell_setup_active] = (sell_setup[sell_setup_active] / 9) * 100

    # Sell countdown phase
    sell_countdown_active = sell_countdown > 0
    phase[sell_countdown_active] = -2
    progress[sell_countdown_active] = (sell_countdown[sell_countdown_active] / 13) * 100

    return phase, progress
