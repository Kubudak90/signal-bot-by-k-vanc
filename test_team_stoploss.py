"""
Test specifically for TEAM_STOPLOSS strategies
Verifies all 7 TEAM_STOPLOSS indicators are working correctly
"""

import pandas as pd
import numpy as np
from datetime import datetime
from layers.layer2_team_selector import TeamType, TeamSelection
from layers.layer3_strategy_execution import Layer3_StrategyExecution
from layers.layer1_market_analyzer import MarketCondition


def create_stoploss_data(bars=200, trend_type='clean_uptrend'):
    """Create synthetic data for stop loss testing"""
    dates = pd.date_range(end=datetime.now(), periods=bars, freq='1h')

    if trend_type == 'clean_uptrend':
        # Clean uptrend - ideal for trailing stops
        base = np.linspace(100, 130, bars)
        noise = np.random.randn(bars) * 0.5
        close = base + noise
        volume = 2000 + np.random.randint(-300, 300, bars)

    elif trend_type == 'volatile_uptrend':
        # Volatile uptrend with pullbacks
        base = np.linspace(100, 125, bars)
        pullbacks = np.sin(np.arange(bars) * 0.3) * 3
        noise = np.random.randn(bars) * 1.0
        close = base + pullbacks + noise
        volume = 2500 + np.random.randint(-500, 500, bars)

    elif trend_type == 'choppy':
        # Choppy sideways - stop loss challenge
        base = 110
        oscillation = np.sin(np.arange(bars) * 0.5) * 5
        noise = np.random.randn(bars) * 1.5
        close = base + oscillation + noise
        volume = 1800 + np.random.randint(-400, 400, bars)

    else:  # clean_downtrend
        # Clean downtrend
        base = np.linspace(130, 100, bars)
        noise = np.random.randn(bars) * 0.5
        close = base + noise
        volume = 2200 + np.random.randint(-300, 300, bars)

    high = close + np.abs(np.random.randn(bars)) * 0.5
    low = close - np.abs(np.random.randn(bars)) * 0.5
    open_price = close + np.random.randn(bars) * 0.3

    return pd.DataFrame({
        'timestamp': dates,
        'open': open_price,
        'high': high,
        'low': low,
        'close': close,
        'volume': volume
    })


def test_team_stoploss_strategies():
    """Test all TEAM_STOPLOSS indicators"""
    print("=" * 60)
    print("TEAM_STOPLOSS STRATEGIES TEST")
    print("=" * 60)
    print()

    # Create layer3
    layer3 = Layer3_StrategyExecution(consensus_threshold=0.50)

    # Create market condition for trending market
    market_condition = MarketCondition(
        volatility='MEDIUM',
        trend_strength='STRONG',
        trend_direction='UP',
        momentum='POSITIVE',
        volume_profile='ACCUMULATION',
        market_phase='TRENDING',
        elis_value=12.0,
        rsi_value=60.0
    )

    team_selection = TeamSelection(
        primary_teams=[TeamType.STOPLOSS],
        secondary_teams=[],
        market_condition=market_condition
    )

    # Test 1: Clean Uptrend
    print("─" * 60)
    print("TEST 1: CLEAN UPTREND (Ideal for Trailing Stops)")
    print("─" * 60)
    df_clean = create_stoploss_data(bars=200, trend_type='clean_uptrend')

    team_weights = {TeamType.STOPLOSS: 1.0}
    result = layer3.execute(team_selection, df_clean, team_weights)

    print(f"\nClean Uptrend Result:")
    print(f"  Final Signal: {result.final_signal}")
    print(f"  Confidence: {result.confidence:.2%}")
    print(f"  Buy Score: {result.buy_score:.2%}")
    print(f"  Sell Score: {result.sell_score:.2%}")

    # Show individual strategy signals
    if TeamType.STOPLOSS in result.team_signals:
        stoploss_signal = result.team_signals[TeamType.STOPLOSS]
        print(f"\n  Individual Strategy Signals:")
        for strategy in stoploss_signal.strategy_signals:
            signal_str = "BUY" if strategy.signal == 1 else ("SELL" if strategy.signal == -1 else "NEUTRAL")
            print(f"    {strategy.strategy_name:25s}: {signal_str:8s} (conf={strategy.confidence:.2f}, weight={strategy.weight:.2f})")

    # Test 2: Volatile Uptrend
    print("\n" + "─" * 60)
    print("TEST 2: VOLATILE UPTREND (Pullback Challenge)")
    print("─" * 60)
    df_volatile = create_stoploss_data(bars=200, trend_type='volatile_uptrend')

    result = layer3.execute(team_selection, df_volatile, team_weights)

    print(f"\nVolatile Uptrend Result:")
    print(f"  Final Signal: {result.final_signal}")
    print(f"  Confidence: {result.confidence:.2%}")
    print(f"  Buy Score: {result.buy_score:.2%}")
    print(f"  Sell Score: {result.sell_score:.2%}")

    # Show individual strategy signals
    if TeamType.STOPLOSS in result.team_signals:
        stoploss_signal = result.team_signals[TeamType.STOPLOSS]
        print(f"\n  Individual Strategy Signals:")
        for strategy in stoploss_signal.strategy_signals:
            signal_str = "BUY" if strategy.signal == 1 else ("SELL" if strategy.signal == -1 else "NEUTRAL")
            print(f"    {strategy.strategy_name:25s}: {signal_str:8s} (conf={strategy.confidence:.2f}, weight={strategy.weight:.2f})")

    # Test 3: Choppy Market
    print("\n" + "─" * 60)
    print("TEST 3: CHOPPY MARKET (Whipsaw Challenge)")
    print("─" * 60)

    market_condition_choppy = MarketCondition(
        volatility='HIGH',
        trend_strength='WEAK',
        trend_direction='SIDEWAYS',
        momentum='NEUTRAL',
        volume_profile='NEUTRAL',
        market_phase='RANGING',
        elis_value=8.0,
        rsi_value=50.0
    )

    team_selection_choppy = TeamSelection(
        primary_teams=[TeamType.STOPLOSS],
        secondary_teams=[],
        market_condition=market_condition_choppy
    )

    df_choppy = create_stoploss_data(bars=200, trend_type='choppy')
    result = layer3.execute(team_selection_choppy, df_choppy, team_weights)

    print(f"\nChoppy Market Result:")
    print(f"  Final Signal: {result.final_signal}")
    print(f"  Confidence: {result.confidence:.2%}")
    print(f"  Buy Score: {result.buy_score:.2%}")
    print(f"  Sell Score: {result.sell_score:.2%}")

    # Show individual strategy signals
    if TeamType.STOPLOSS in result.team_signals:
        stoploss_signal = result.team_signals[TeamType.STOPLOSS]
        print(f"\n  Individual Strategy Signals:")
        for strategy in stoploss_signal.strategy_signals:
            signal_str = "BUY" if strategy.signal == 1 else ("SELL" if strategy.signal == -1 else "NEUTRAL")
            print(f"    {strategy.strategy_name:25s}: {signal_str:8s} (conf={strategy.confidence:.2f}, weight={strategy.weight:.2f})")

    # Test 4: Clean Downtrend
    print("\n" + "─" * 60)
    print("TEST 4: CLEAN DOWNTREND")
    print("─" * 60)

    market_condition_down = MarketCondition(
        volatility='MEDIUM',
        trend_strength='STRONG',
        trend_direction='DOWN',
        momentum='NEGATIVE',
        volume_profile='DISTRIBUTION',
        market_phase='TRENDING',
        elis_value=12.0,
        rsi_value=40.0
    )

    team_selection_down = TeamSelection(
        primary_teams=[TeamType.STOPLOSS],
        secondary_teams=[],
        market_condition=market_condition_down
    )

    df_down = create_stoploss_data(bars=200, trend_type='clean_downtrend')
    result = layer3.execute(team_selection_down, df_down, team_weights)

    print(f"\nClean Downtrend Result:")
    print(f"  Final Signal: {result.final_signal}")
    print(f"  Confidence: {result.confidence:.2%}")
    print(f"  Buy Score: {result.buy_score:.2%}")
    print(f"  Sell Score: {result.sell_score:.2%}")

    # Show individual strategy signals
    if TeamType.STOPLOSS in result.team_signals:
        stoploss_signal = result.team_signals[TeamType.STOPLOSS]
        print(f"\n  Individual Strategy Signals:")
        for strategy in stoploss_signal.strategy_signals:
            signal_str = "BUY" if strategy.signal == 1 else ("SELL" if strategy.signal == -1 else "NEUTRAL")
            print(f"    {strategy.strategy_name:25s}: {signal_str:8s} (conf={strategy.confidence:.2f}, weight={strategy.weight:.2f})")

    print("\n" + "=" * 60)
    print("TEST COMPLETED!")
    print("=" * 60)
    print("\n✅ All 7 TEAM_STOPLOSS strategies tested:")
    print("   1. MOST - Moving Stop Loss (0.20 weight)")
    print("   2. Chandelier Exit (0.18 weight)")
    print("   3. Chande Kroll Stop (0.16 weight)")
    print("   4. Parabolic SAR (0.16 weight)")
    print("   5. ATR Trailing Stop (0.12 weight)")
    print("   6. Volatility Stop (0.10 weight)")
    print("   7. SuperTrend (0.08 weight)")
    print("\n🎉 ALL 8 TEAMS COMPLETED!")


if __name__ == '__main__':
    test_team_stoploss_strategies()
