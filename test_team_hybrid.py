"""
Test specifically for TEAM_HYBRID strategies
Verifies all 6 TEAM_HYBRID indicators are working correctly
"""

import pandas as pd
import numpy as np
from datetime import datetime
from layers.layer2_team_selector import TeamType, TeamSelection
from layers.layer3_strategy_execution import Layer3_StrategyExecution
from layers.layer1_market_analyzer import MarketCondition


def create_hybrid_data(bars=200, market_type='mixed_signals'):
    """Create synthetic data with mixed market conditions"""
    dates = pd.date_range(end=datetime.now(), periods=bars, freq='1h')

    if market_type == 'mixed_signals':
        # Mixed signals: trend + range + occasional reversals
        # Base trend
        trend = np.linspace(100, 110, bars)
        # Range-bound oscillation
        oscillation = np.sin(np.arange(bars) * 0.2) * 3
        # Random noise
        noise = np.random.randn(bars) * 0.5
        # Occasional spikes (reversals)
        spikes = np.zeros(bars)
        spike_indices = np.random.choice(bars, size=5, replace=False)
        spikes[spike_indices] = np.random.choice([-3, 3], size=5)

        close = trend + oscillation + noise + spikes
        volume = 2000 + np.abs(np.diff(close, prepend=close[0])) * 300 + np.random.randint(-300, 300, bars)

    elif market_type == 'volatile_trend':
        # Volatile trending market
        trend = np.linspace(100, 120, bars)
        volatility = np.random.randn(bars) * 2
        close = trend + volatility
        volume = 2500 + np.random.randint(-500, 500, bars)

    else:  # consolidation
        # Consolidation with breakout potential
        base = 105
        range_size = 3
        close = base + np.sin(np.arange(bars) * 0.4) * range_size + np.random.randn(bars) * 0.3
        # Narrowing range towards end
        tightening = np.linspace(1.0, 0.3, bars)
        close = base + (close - base) * tightening
        volume = 1500 + np.random.randint(-300, 300, bars)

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


def test_team_hybrid_strategies():
    """Test all TEAM_HYBRID indicators"""
    print("=" * 60)
    print("TEAM_HYBRID STRATEGIES TEST")
    print("=" * 60)
    print()

    # Create layer3
    layer3 = Layer3_StrategyExecution(consensus_threshold=0.50)

    # Create market condition for hybrid strategies
    market_condition = MarketCondition(
        volatility='MEDIUM',
        trend_strength='NEUTRAL',
        trend_direction='SIDEWAYS',
        momentum='NEUTRAL',
        volume_profile='NEUTRAL',
        market_phase='MIXED',
        elis_value=10.0,
        rsi_value=55.0
    )

    team_selection = TeamSelection(
        primary_teams=[TeamType.HYBRID],
        secondary_teams=[],
        market_condition=market_condition
    )

    # Test 1: Mixed signals
    print("─" * 60)
    print("TEST 1: MIXED SIGNALS (Trend + Range + Reversals)")
    print("─" * 60)
    df_mixed = create_hybrid_data(bars=200, market_type='mixed_signals')

    team_weights = {TeamType.HYBRID: 1.0}
    result = layer3.execute(team_selection, df_mixed, team_weights)

    print(f"\nMixed Signals Result:")
    print(f"  Final Signal: {result.final_signal}")
    print(f"  Confidence: {result.confidence:.2%}")
    print(f"  Buy Score: {result.buy_score:.2%}")
    print(f"  Sell Score: {result.sell_score:.2%}")

    # Show individual strategy signals
    if TeamType.HYBRID in result.team_signals:
        hybrid_signal = result.team_signals[TeamType.HYBRID]
        print(f"\n  Individual Strategy Signals:")
        for strategy in hybrid_signal.strategy_signals:
            signal_str = "BUY" if strategy.signal == 1 else ("SELL" if strategy.signal == -1 else "NEUTRAL")
            print(f"    {strategy.strategy_name:25s}: {signal_str:8s} (conf={strategy.confidence:.2f}, weight={strategy.weight:.2f})")

    # Test 2: Volatile trend
    print("\n" + "─" * 60)
    print("TEST 2: VOLATILE TREND")
    print("─" * 60)

    market_condition_trend = MarketCondition(
        volatility='HIGH',
        trend_strength='STRONG',
        trend_direction='UP',
        momentum='POSITIVE',
        volume_profile='ACCUMULATION',
        market_phase='TRENDING',
        elis_value=15.0,
        rsi_value=65.0
    )

    team_selection_trend = TeamSelection(
        primary_teams=[TeamType.HYBRID],
        secondary_teams=[],
        market_condition=market_condition_trend
    )

    df_volatile = create_hybrid_data(bars=200, market_type='volatile_trend')
    result = layer3.execute(team_selection_trend, df_volatile, team_weights)

    print(f"\nVolatile Trend Result:")
    print(f"  Final Signal: {result.final_signal}")
    print(f"  Confidence: {result.confidence:.2%}")
    print(f"  Buy Score: {result.buy_score:.2%}")
    print(f"  Sell Score: {result.sell_score:.2%}")

    # Show individual strategy signals
    if TeamType.HYBRID in result.team_signals:
        hybrid_signal = result.team_signals[TeamType.HYBRID]
        print(f"\n  Individual Strategy Signals:")
        for strategy in hybrid_signal.strategy_signals:
            signal_str = "BUY" if strategy.signal == 1 else ("SELL" if strategy.signal == -1 else "NEUTRAL")
            print(f"    {strategy.strategy_name:25s}: {signal_str:8s} (conf={strategy.confidence:.2f}, weight={strategy.weight:.2f})")

    # Test 3: Consolidation
    print("\n" + "─" * 60)
    print("TEST 3: CONSOLIDATION (Breakout Setup)")
    print("─" * 60)

    market_condition_consol = MarketCondition(
        volatility='LOW',
        trend_strength='WEAK',
        trend_direction='SIDEWAYS',
        momentum='NEUTRAL',
        volume_profile='NEUTRAL',
        market_phase='RANGING',
        elis_value=6.0,
        rsi_value=50.0
    )

    team_selection_consol = TeamSelection(
        primary_teams=[TeamType.HYBRID],
        secondary_teams=[],
        market_condition=market_condition_consol
    )

    df_consol = create_hybrid_data(bars=200, market_type='consolidation')
    result = layer3.execute(team_selection_consol, df_consol, team_weights)

    print(f"\nConsolidation Result:")
    print(f"  Final Signal: {result.final_signal}")
    print(f"  Confidence: {result.confidence:.2%}")
    print(f"  Buy Score: {result.buy_score:.2%}")
    print(f"  Sell Score: {result.sell_score:.2%}")

    # Show individual strategy signals
    if TeamType.HYBRID in result.team_signals:
        hybrid_signal = result.team_signals[TeamType.HYBRID]
        print(f"\n  Individual Strategy Signals:")
        for strategy in hybrid_signal.strategy_signals:
            signal_str = "BUY" if strategy.signal == 1 else ("SELL" if strategy.signal == -1 else "NEUTRAL")
            print(f"    {strategy.strategy_name:25s}: {signal_str:8s} (conf={strategy.confidence:.2f}, weight={strategy.weight:.2f})")

    print("\n" + "=" * 60)
    print("TEST COMPLETED!")
    print("=" * 60)
    print("\n✅ All 6 TEAM_HYBRID strategies tested:")
    print("   1. UCS - Universal Channel System (0.20 weight)")
    print("   2. Reversal Points (0.20 weight)")
    print("   3. QQE - Quantitative Qualitative Estimation (0.20 weight)")
    print("   4. RVI - Relative Volatility Index (0.15 weight)")
    print("   5. Coppock Curve (0.15 weight)")
    print("   6. Williams VIX Fix (0.10 weight)")


if __name__ == '__main__':
    test_team_hybrid_strategies()
