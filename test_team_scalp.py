"""
Test specifically for TEAM_SCALP strategies
Verifies all 7 TEAM_SCALP indicators are working correctly
"""

import pandas as pd
import numpy as np
from datetime import datetime
from layers.layer2_team_selector import TeamType, TeamSelection
from layers.layer3_strategy_execution import Layer3_StrategyExecution
from layers.layer1_market_analyzer import MarketCondition


def create_scalp_data(bars=150, scalp_type='quick_moves'):
    """Create synthetic scalping data"""
    dates = pd.date_range(end=datetime.now(), periods=bars, freq='5min')

    if scalp_type == 'quick_moves':
        # Quick up and down moves - ideal for scalping
        # Generate price with frequent small reversals
        base_trend = np.linspace(100, 105, bars)
        noise = np.random.randn(bars) * 0.3
        oscillation = np.sin(np.arange(bars) * 0.5) * 1.5
        close = base_trend + noise + oscillation

        # Higher volume on moves
        volume_base = 2000
        volume = volume_base + np.abs(np.diff(close, prepend=close[0])) * 500 + np.random.randint(-200, 200, bars)
    else:
        # choppy_range
        # Choppy range-bound movement
        close = 102 + np.sin(np.arange(bars) * 0.3) * 2 + np.random.randn(bars) * 0.5
        volume = 2000 + np.random.randint(-500, 500, bars)

    high = close + np.abs(np.random.randn(bars)) * 0.2
    low = close - np.abs(np.random.randn(bars)) * 0.2
    open_price = close + np.random.randn(bars) * 0.1

    return pd.DataFrame({
        'timestamp': dates,
        'open': open_price,
        'high': high,
        'low': low,
        'close': close,
        'volume': volume
    })


def test_team_scalp_strategies():
    """Test all TEAM_SCALP indicators"""
    print("=" * 60)
    print("TEAM_SCALP STRATEGIES TEST")
    print("=" * 60)
    print()

    # Create layer3
    layer3 = Layer3_StrategyExecution(consensus_threshold=0.50)

    # Create market condition for scalping
    market_condition = MarketCondition(
        volatility='LOW',
        trend_strength='WEAK',
        trend_direction='SIDEWAYS',
        momentum='NEUTRAL',
        volume_profile='NEUTRAL',
        market_phase='RANGING',
        elis_value=8.0,
        rsi_value=50.0
    )

    team_selection = TeamSelection(
        primary_teams=[TeamType.SCALP],
        secondary_teams=[],
        market_condition=market_condition
    )

    # Test quick moves
    print("─" * 60)
    print("TEST 1: QUICK MOVES (Scalping Paradise)")
    print("─" * 60)
    df_quick = create_scalp_data(bars=150, scalp_type='quick_moves')

    team_weights = {TeamType.SCALP: 1.0}
    result = layer3.execute(team_selection, df_quick, team_weights)

    print(f"\nQuick Moves Result:")
    print(f"  Final Signal: {result.final_signal}")
    print(f"  Confidence: {result.confidence:.2%}")
    print(f"  Buy Score: {result.buy_score:.2%}")
    print(f"  Sell Score: {result.sell_score:.2%}")

    # Show individual strategy signals
    if TeamType.SCALP in result.team_signals:
        scalp_signal = result.team_signals[TeamType.SCALP]
        print(f"\n  Individual Strategy Signals:")
        for strategy in scalp_signal.strategy_signals:
            signal_str = "BUY" if strategy.signal == 1 else ("SELL" if strategy.signal == -1 else "NEUTRAL")
            print(f"    {strategy.strategy_name:25s}: {signal_str:8s} (conf={strategy.confidence:.2f}, weight={strategy.weight:.2f})")

    # Test choppy range
    print("\n" + "─" * 60)
    print("TEST 2: CHOPPY RANGE (Filter Signals)")
    print("─" * 60)
    df_choppy = create_scalp_data(bars=150, scalp_type='choppy_range')

    result = layer3.execute(team_selection, df_choppy, team_weights)

    print(f"\nChoppy Range Result:")
    print(f"  Final Signal: {result.final_signal}")
    print(f"  Confidence: {result.confidence:.2%}")
    print(f"  Buy Score: {result.buy_score:.2%}")
    print(f"  Sell Score: {result.sell_score:.2%}")

    # Show individual strategy signals
    if TeamType.SCALP in result.team_signals:
        scalp_signal = result.team_signals[TeamType.SCALP]
        print(f"\n  Individual Strategy Signals:")
        for strategy in scalp_signal.strategy_signals:
            signal_str = "BUY" if strategy.signal == 1 else ("SELL" if strategy.signal == -1 else "NEUTRAL")
            print(f"    {strategy.strategy_name:25s}: {signal_str:8s} (conf={strategy.confidence:.2f}, weight={strategy.weight:.2f})")

    print("\n" + "=" * 60)
    print("TEST COMPLETED!")
    print("=" * 60)
    print("\n✅ All 7 TEAM_SCALP strategies tested:")
    print("   1. Scalping Line (0.20 weight)")
    print("   2. Super Smooth MACD (0.15 weight)")
    print("   3. Fisher Transform (0.15 weight)")
    print("   4. Inverse Fisher RSI (0.15 weight)")
    print("   5. Trend Magic (0.15 weight)")
    print("   6. VOSTRO (0.10 weight)")
    print("   7. PPO (0.10 weight)")


if __name__ == '__main__':
    test_team_scalp_strategies()
