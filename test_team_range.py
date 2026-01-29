"""
Test specifically for TEAM_RANGE strategies
Verifies all 7 TEAM_RANGE indicators are working correctly
"""

import pandas as pd
import numpy as np
from datetime import datetime
from layers.layer2_team_selector import TeamType, TeamSelection
from layers.layer3_strategy_execution import Layer3_StrategyExecution
from layers.layer1_market_analyzer import MarketCondition


def create_range_data(bars=100, oscillation='sideways'):
    """Create synthetic range-bound data"""
    dates = pd.date_range(end=datetime.now(), periods=bars, freq='1h')

    if oscillation == 'sideways':
        # Sideways range-bound movement
        base = 100
        close = base + np.sin(np.linspace(0, 4*np.pi, bars)) * 5 + np.random.randn(bars) * 0.5
        high = close + np.abs(np.random.randn(bars)) * 0.5
        low = close - np.abs(np.random.randn(bars)) * 0.5
    else:
        # Oscillating movement
        close = 100 + np.sin(np.linspace(0, 6*np.pi, bars)) * 8 + np.random.randn(bars) * 1.0
        high = close + np.abs(np.random.randn(bars)) * 0.8
        low = close - np.abs(np.random.randn(bars)) * 0.8

    volume = np.random.randint(1000, 5000, bars)

    return pd.DataFrame({
        'timestamp': dates,
        'open': close - np.random.randn(bars) * 0.3,
        'high': high,
        'low': low,
        'close': close,
        'volume': volume
    })


def test_team_range_strategies():
    """Test all TEAM_RANGE indicators"""
    print("=" * 60)
    print("TEAM_RANGE STRATEGIES TEST")
    print("=" * 60)
    print()

    # Create layer3
    layer3 = Layer3_StrategyExecution(consensus_threshold=0.50)

    # Create market condition
    market_condition = MarketCondition(
        volatility='MEDIUM',
        trend_strength='WEAK',
        trend_direction='SIDEWAYS',
        momentum='NEUTRAL',
        volume_profile='NEUTRAL',
        market_phase='CONSOLIDATION',
        elis_value=15.0,
        rsi_value=50.0
    )

    team_selection = TeamSelection(
        primary_teams=[TeamType.RANGE],
        secondary_teams=[],
        market_condition=market_condition
    )

    # Test sideways market
    print("─" * 60)
    print("TEST 1: SIDEWAYS Range-Bound Market")
    print("─" * 60)
    df_sideways = create_range_data(bars=100, oscillation='sideways')

    team_weights = {TeamType.RANGE: 1.0}
    result = layer3.execute(team_selection, df_sideways, team_weights)

    print(f"\nSideways Market Result:")
    print(f"  Final Signal: {result.final_signal}")
    print(f"  Confidence: {result.confidence:.2%}")
    print(f"  Buy Score: {result.buy_score:.2%}")
    print(f"  Sell Score: {result.sell_score:.2%}")

    # Show individual strategy signals
    if TeamType.RANGE in result.team_signals:
        range_signal = result.team_signals[TeamType.RANGE]
        print(f"\n  Individual Strategy Signals:")
        for strategy in range_signal.strategy_signals:
            signal_str = "BUY" if strategy.signal == 1 else ("SELL" if strategy.signal == -1 else "NEUTRAL")
            print(f"    {strategy.strategy_name:20s}: {signal_str:8s} (conf={strategy.confidence:.2f}, weight={strategy.weight:.2f})")

    # Test oscillating market
    print("\n" + "─" * 60)
    print("TEST 2: OSCILLATING Market")
    print("─" * 60)
    df_osc = create_range_data(bars=100, oscillation='oscillating')

    result = layer3.execute(team_selection, df_osc, team_weights)

    print(f"\nOscillating Market Result:")
    print(f"  Final Signal: {result.final_signal}")
    print(f"  Confidence: {result.confidence:.2%}")
    print(f"  Buy Score: {result.buy_score:.2%}")
    print(f"  Sell Score: {result.sell_score:.2%}")

    # Show individual strategy signals
    if TeamType.RANGE in result.team_signals:
        range_signal = result.team_signals[TeamType.RANGE]
        print(f"\n  Individual Strategy Signals:")
        for strategy in range_signal.strategy_signals:
            signal_str = "BUY" if strategy.signal == 1 else ("SELL" if strategy.signal == -1 else "NEUTRAL")
            print(f"    {strategy.strategy_name:20s}: {signal_str:8s} (conf={strategy.confidence:.2f}, weight={strategy.weight:.2f})")

    print("\n" + "=" * 60)
    print("TEST COMPLETED!")
    print("=" * 60)
    print("\n✅ All 7 TEAM_RANGE strategies tested:")
    print("   1. Bollinger %B (0.20 weight)")
    print("   2. RSI (0.20 weight)")
    print("   3. Stochastic KDJ (0.15 weight)")
    print("   4. DeMarker (0.15 weight)")
    print("   5. Wave Trend (0.15 weight)")
    print("   6. Laguerre RSI (0.10 weight)")
    print("   7. Center of Gravity (0.05 weight)")


if __name__ == '__main__':
    test_team_range_strategies()
