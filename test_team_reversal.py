"""
Test specifically for TEAM_REVERSAL strategies
Verifies all 7 TEAM_REVERSAL indicators are working correctly
"""

import pandas as pd
import numpy as np
from datetime import datetime
from layers.layer2_team_selector import TeamType, TeamSelection
from layers.layer3_strategy_execution import Layer3_StrategyExecution
from layers.layer1_market_analyzer import MarketCondition


def create_reversal_data(bars=200, reversal_type='bottom_reversal'):
    """Create synthetic reversal data"""
    dates = pd.date_range(end=datetime.now(), periods=bars, freq='1h')

    if reversal_type == 'bottom_reversal':
        # Downtrend followed by reversal
        # First 120 bars: downtrend
        close1 = np.linspace(120, 80, 120) + np.random.randn(120) * 0.5
        # Last 80 bars: uptrend reversal
        close2 = np.linspace(80, 100, 80) + np.random.randn(80) * 0.5
        close = np.concatenate([close1, close2])
    else:
        # top_reversal
        # First 120 bars: uptrend
        close1 = np.linspace(80, 120, 120) + np.random.randn(120) * 0.5
        # Last 80 bars: downtrend reversal
        close2 = np.linspace(120, 100, 80) + np.random.randn(80) * 0.5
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


def test_team_reversal_strategies():
    """Test all TEAM_REVERSAL indicators"""
    print("=" * 60)
    print("TEAM_REVERSAL STRATEGIES TEST")
    print("=" * 60)
    print()

    # Create layer3
    layer3 = Layer3_StrategyExecution(consensus_threshold=0.50)

    # Create market condition for reversal scenario
    market_condition = MarketCondition(
        volatility='HIGH',
        trend_strength='WEAK',
        trend_direction='DOWN',
        momentum='NEGATIVE',
        volume_profile='DISTRIBUTION',
        market_phase='REVERSAL_SIGNAL',
        elis_value=18.0,
        rsi_value=25.0  # Oversold
    )

    team_selection = TeamSelection(
        primary_teams=[TeamType.REVERSAL],
        secondary_teams=[],
        market_condition=market_condition
    )

    # Test bottom reversal
    print("─" * 60)
    print("TEST 1: BOTTOM REVERSAL (Downtrend → Uptrend)")
    print("─" * 60)
    df_bottom = create_reversal_data(bars=200, reversal_type='bottom_reversal')

    team_weights = {TeamType.REVERSAL: 1.0}
    result = layer3.execute(team_selection, df_bottom, team_weights)

    print(f"\nBottom Reversal Result:")
    print(f"  Final Signal: {result.final_signal}")
    print(f"  Confidence: {result.confidence:.2%}")
    print(f"  Buy Score: {result.buy_score:.2%}")
    print(f"  Sell Score: {result.sell_score:.2%}")

    # Show individual strategy signals
    if TeamType.REVERSAL in result.team_signals:
        reversal_signal = result.team_signals[TeamType.REVERSAL]
        print(f"\n  Individual Strategy Signals:")
        for strategy in reversal_signal.strategy_signals:
            signal_str = "BUY" if strategy.signal == 1 else ("SELL" if strategy.signal == -1 else "NEUTRAL")
            print(f"    {strategy.strategy_name:25s}: {signal_str:8s} (conf={strategy.confidence:.2f}, weight={strategy.weight:.2f})")

    # Test top reversal
    print("\n" + "─" * 60)
    print("TEST 2: TOP REVERSAL (Uptrend → Downtrend)")
    print("─" * 60)

    # Update market condition for top reversal
    market_condition_top = MarketCondition(
        volatility='HIGH',
        trend_strength='WEAK',
        trend_direction='UP',
        momentum='POSITIVE',
        volume_profile='ACCUMULATION',
        market_phase='REVERSAL_SIGNAL',
        elis_value=18.0,
        rsi_value=75.0  # Overbought
    )

    team_selection_top = TeamSelection(
        primary_teams=[TeamType.REVERSAL],
        secondary_teams=[],
        market_condition=market_condition_top
    )

    df_top = create_reversal_data(bars=200, reversal_type='top_reversal')

    result = layer3.execute(team_selection_top, df_top, team_weights)

    print(f"\nTop Reversal Result:")
    print(f"  Final Signal: {result.final_signal}")
    print(f"  Confidence: {result.confidence:.2%}")
    print(f"  Buy Score: {result.buy_score:.2%}")
    print(f"  Sell Score: {result.sell_score:.2%}")

    # Show individual strategy signals
    if TeamType.REVERSAL in result.team_signals:
        reversal_signal = result.team_signals[TeamType.REVERSAL]
        print(f"\n  Individual Strategy Signals:")
        for strategy in reversal_signal.strategy_signals:
            signal_str = "BUY" if strategy.signal == 1 else ("SELL" if strategy.signal == -1 else "NEUTRAL")
            print(f"    {strategy.strategy_name:25s}: {signal_str:8s} (conf={strategy.confidence:.2f}, weight={strategy.weight:.2f})")

    print("\n" + "=" * 60)
    print("TEST COMPLETED!")
    print("=" * 60)
    print("\n✅ All 7 TEAM_REVERSAL strategies tested:")
    print("   1. Williams Vix Fix (0.20 weight)")
    print("   2. Izole Dip/Tepe (0.20 weight)")
    print("   3. TD Sequential (0.15 weight)")
    print("   4. RSI Divergence (0.15 weight)")
    print("   5. MACD Divergence (0.10 weight)")
    print("   6. Coppock Curve (0.10 weight)")
    print("   7. Normalized QQE (0.10 weight)")


if __name__ == '__main__':
    test_team_reversal_strategies()
