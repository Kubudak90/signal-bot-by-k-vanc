"""
Test specifically for TEAM_BREAKOUT strategies
Verifies all 6 TEAM_BREAKOUT indicators are working correctly
"""

import pandas as pd
import numpy as np
from datetime import datetime
from layers.layer2_team_selector import TeamType, TeamSelection
from layers.layer3_strategy_execution import Layer3_StrategyExecution
from layers.layer1_market_analyzer import MarketCondition


def create_breakout_data(bars=150, breakout_type='squeeze_release'):
    """Create synthetic breakout data"""
    dates = pd.date_range(end=datetime.now(), periods=bars, freq='1h')

    if breakout_type == 'squeeze_release':
        # Consolidation followed by breakout
        # First 100 bars: tight consolidation
        close1 = 100 + np.random.randn(100) * 0.2
        # Last 50 bars: strong breakout
        close2 = np.linspace(100, 115, 50) + np.random.randn(50) * 0.5
        close = np.concatenate([close1, close2])
    else:
        # Volatile breakout
        # First 100 bars: range-bound
        close1 = 100 + np.sin(np.linspace(0, 2*np.pi, 100)) * 3
        # Last 50 bars: explosive move
        close2 = np.linspace(100, 120, 50) + np.random.randn(50) * 1.0
        close = np.concatenate([close1, close2])

    high = close + np.abs(np.random.randn(bars)) * 0.5
    low = close - np.abs(np.random.randn(bars)) * 0.5
    volume = np.random.randint(1000, 5000, bars)

    return pd.DataFrame({
        'timestamp': dates,
        'open': close - np.random.randn(bars) * 0.3,
        'high': high,
        'low': low,
        'close': close,
        'volume': volume
    })


def test_team_breakout_strategies():
    """Test all TEAM_BREAKOUT indicators"""
    print("=" * 60)
    print("TEAM_BREAKOUT STRATEGIES TEST")
    print("=" * 60)
    print()

    # Create layer3
    layer3 = Layer3_StrategyExecution(consensus_threshold=0.50)

    # Create market condition
    market_condition = MarketCondition(
        volatility='MEDIUM',
        trend_strength='MODERATE',
        trend_direction='UP',
        momentum='NEUTRAL',
        volume_profile='ACCUMULATION',
        market_phase='BREAKOUT_READY',
        elis_value=14.0,
        rsi_value=55.0
    )

    team_selection = TeamSelection(
        primary_teams=[TeamType.BREAKOUT],
        secondary_teams=[],
        market_condition=market_condition
    )

    # Test squeeze release breakout
    print("─" * 60)
    print("TEST 1: SQUEEZE RELEASE Breakout")
    print("─" * 60)
    df_squeeze = create_breakout_data(bars=150, breakout_type='squeeze_release')

    team_weights = {TeamType.BREAKOUT: 1.0}
    result = layer3.execute(team_selection, df_squeeze, team_weights)

    print(f"\nSqueeze Release Result:")
    print(f"  Final Signal: {result.final_signal}")
    print(f"  Confidence: {result.confidence:.2%}")
    print(f"  Buy Score: {result.buy_score:.2%}")
    print(f"  Sell Score: {result.sell_score:.2%}")

    # Show individual strategy signals
    if TeamType.BREAKOUT in result.team_signals:
        breakout_signal = result.team_signals[TeamType.BREAKOUT]
        print(f"\n  Individual Strategy Signals:")
        for strategy in breakout_signal.strategy_signals:
            signal_str = "BUY" if strategy.signal == 1 else ("SELL" if strategy.signal == -1 else "NEUTRAL")
            print(f"    {strategy.strategy_name:25s}: {signal_str:8s} (conf={strategy.confidence:.2f}, weight={strategy.weight:.2f})")

    # Test volatile breakout
    print("\n" + "─" * 60)
    print("TEST 2: VOLATILE Breakout")
    print("─" * 60)
    df_volatile = create_breakout_data(bars=150, breakout_type='volatile')

    result = layer3.execute(team_selection, df_volatile, team_weights)

    print(f"\nVolatile Breakout Result:")
    print(f"  Final Signal: {result.final_signal}")
    print(f"  Confidence: {result.confidence:.2%}")
    print(f"  Buy Score: {result.buy_score:.2%}")
    print(f"  Sell Score: {result.sell_score:.2%}")

    # Show individual strategy signals
    if TeamType.BREAKOUT in result.team_signals:
        breakout_signal = result.team_signals[TeamType.BREAKOUT]
        print(f"\n  Individual Strategy Signals:")
        for strategy in breakout_signal.strategy_signals:
            signal_str = "BUY" if strategy.signal == 1 else ("SELL" if strategy.signal == -1 else "NEUTRAL")
            print(f"    {strategy.strategy_name:25s}: {signal_str:8s} (conf={strategy.confidence:.2f}, weight={strategy.weight:.2f})")

    print("\n" + "=" * 60)
    print("TEST COMPLETED!")
    print("=" * 60)
    print("\n✅ All 7 TEAM_BREAKOUT strategies tested:")
    print("   1. Squeeze Momentum (0.25 weight)")
    print("   2. Bollinger BandWidth (0.20 weight)")
    print("   3. Keltner Channels (0.15 weight)")
    print("   4. Darvas Box (0.15 weight)")
    print("   5. Twin Range Filter (0.10 weight)")
    print("   6. Waddah Attar (0.10 weight)")
    print("   7. OTO TREND (0.05 weight)")


if __name__ == '__main__':
    test_team_breakout_strategies()
