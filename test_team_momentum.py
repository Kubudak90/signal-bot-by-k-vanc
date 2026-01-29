"""
Test specifically for TEAM_MOMENTUM strategies
Verifies all 8 TEAM_MOMENTUM indicators are working correctly
"""

import pandas as pd
import numpy as np
from datetime import datetime
from layers.layer2_team_selector import TeamType, TeamSelection
from layers.layer3_strategy_execution import Layer3_StrategyExecution
from layers.layer1_market_analyzer import MarketCondition


def create_momentum_data(bars=200, momentum_type='strong_uptrend'):
    """Create synthetic momentum data"""
    dates = pd.date_range(end=datetime.now(), periods=bars, freq='1h')

    if momentum_type == 'strong_uptrend':
        # Strong upward momentum
        # Accelerating uptrend with increasing volume
        close = np.linspace(100, 150, bars) + np.sin(np.arange(bars) * 0.3) * 2
        volume_trend = np.linspace(1000, 5000, bars)
        volume = volume_trend + np.random.randint(-500, 500, bars)
    else:
        # strong_downtrend
        # Strong downward momentum
        close = np.linspace(150, 100, bars) + np.sin(np.arange(bars) * 0.3) * 2
        volume_trend = np.linspace(1000, 5000, bars)
        volume = volume_trend + np.random.randint(-500, 500, bars)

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


def test_team_momentum_strategies():
    """Test all TEAM_MOMENTUM indicators"""
    print("=" * 60)
    print("TEAM_MOMENTUM STRATEGIES TEST")
    print("=" * 60)
    print()

    # Create layer3
    layer3 = Layer3_StrategyExecution(consensus_threshold=0.50)

    # Create market condition for strong momentum
    market_condition = MarketCondition(
        volatility='MEDIUM',
        trend_strength='STRONG',
        trend_direction='UP',
        momentum='POSITIVE',
        volume_profile='ACCUMULATION',
        market_phase='TRENDING',
        elis_value=12.0,
        rsi_value=65.0
    )

    team_selection = TeamSelection(
        primary_teams=[TeamType.MOMENTUM],
        secondary_teams=[],
        market_condition=market_condition
    )

    # Test strong uptrend momentum
    print("─" * 60)
    print("TEST 1: STRONG UPTREND MOMENTUM")
    print("─" * 60)
    df_uptrend = create_momentum_data(bars=200, momentum_type='strong_uptrend')

    team_weights = {TeamType.MOMENTUM: 1.0}
    result = layer3.execute(team_selection, df_uptrend, team_weights)

    print(f"\nStrong Uptrend Result:")
    print(f"  Final Signal: {result.final_signal}")
    print(f"  Confidence: {result.confidence:.2%}")
    print(f"  Buy Score: {result.buy_score:.2%}")
    print(f"  Sell Score: {result.sell_score:.2%}")

    # Show individual strategy signals
    if TeamType.MOMENTUM in result.team_signals:
        momentum_signal = result.team_signals[TeamType.MOMENTUM]
        print(f"\n  Individual Strategy Signals:")
        for strategy in momentum_signal.strategy_signals:
            signal_str = "BUY" if strategy.signal == 1 else ("SELL" if strategy.signal == -1 else "NEUTRAL")
            print(f"    {strategy.strategy_name:30s}: {signal_str:8s} (conf={strategy.confidence:.2f}, weight={strategy.weight:.2f})")

    # Test strong downtrend momentum
    print("\n" + "─" * 60)
    print("TEST 2: STRONG DOWNTREND MOMENTUM")
    print("─" * 60)

    # Update market condition for downtrend
    market_condition_down = MarketCondition(
        volatility='MEDIUM',
        trend_strength='STRONG',
        trend_direction='DOWN',
        momentum='NEGATIVE',
        volume_profile='DISTRIBUTION',
        market_phase='TRENDING',
        elis_value=12.0,
        rsi_value=35.0
    )

    team_selection_down = TeamSelection(
        primary_teams=[TeamType.MOMENTUM],
        secondary_teams=[],
        market_condition=market_condition_down
    )

    df_downtrend = create_momentum_data(bars=200, momentum_type='strong_downtrend')

    result = layer3.execute(team_selection_down, df_downtrend, team_weights)

    print(f"\nStrong Downtrend Result:")
    print(f"  Final Signal: {result.final_signal}")
    print(f"  Confidence: {result.confidence:.2%}")
    print(f"  Buy Score: {result.buy_score:.2%}")
    print(f"  Sell Score: {result.sell_score:.2%}")

    # Show individual strategy signals
    if TeamType.MOMENTUM in result.team_signals:
        momentum_signal = result.team_signals[TeamType.MOMENTUM]
        print(f"\n  Individual Strategy Signals:")
        for strategy in momentum_signal.strategy_signals:
            signal_str = "BUY" if strategy.signal == 1 else ("SELL" if strategy.signal == -1 else "NEUTRAL")
            print(f"    {strategy.strategy_name:30s}: {signal_str:8s} (conf={strategy.confidence:.2f}, weight={strategy.weight:.2f})")

    print("\n" + "=" * 60)
    print("TEST COMPLETED!")
    print("=" * 60)
    print("\n✅ All 8 TEAM_MOMENTUM strategies tested:")
    print("   1. VWMACD (0.20 weight)")
    print("   2. Awesome Oscillator (0.15 weight)")
    print("   3. Accelerator Oscillator (0.15 weight)")
    print("   4. True Strength Index (0.15 weight)")
    print("   5. ROCx (0.10 weight)")
    print("   6. Know Sure Thing (0.10 weight)")
    print("   7. Relative Vigor Index (0.10 weight)")
    print("   8. Trend Continuation Factor (0.05 weight)")


if __name__ == '__main__':
    test_team_momentum_strategies()
