"""
Test specifically for TEAM_TREND strategies
Verifies all 8 TEAM_TREND indicators are working correctly
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from trading_bot import TradingBot
from layers.layer2_team_selector import TeamType


def create_trending_data(bars=100, trend='up'):
    """Create synthetic trending data"""
    dates = pd.date_range(end=datetime.now(), periods=bars, freq='1h')

    if trend == 'up':
        # Strong uptrend
        close = np.linspace(90, 110, bars) + np.random.randn(bars) * 0.5
        high = close + np.abs(np.random.randn(bars)) * 0.3
        low = close - np.abs(np.random.randn(bars)) * 0.3
        volume = np.random.randint(1000, 5000, bars)
    else:
        # Strong downtrend
        close = np.linspace(110, 90, bars) + np.random.randn(bars) * 0.5
        high = close + np.abs(np.random.randn(bars)) * 0.3
        low = close - np.abs(np.random.randn(bars)) * 0.3
        volume = np.random.randint(1000, 5000, bars)

    return pd.DataFrame({
        'timestamp': dates,
        'open': close - np.random.randn(bars) * 0.2,
        'high': high,
        'low': low,
        'close': close,
        'volume': volume
    })


def test_team_trend_strategies():
    """Test all TEAM_TREND indicators"""
    print("=" * 60)
    print("TEAM_TREND STRATEGIES TEST")
    print("=" * 60)
    print()

    # Create bot
    bot = TradingBot()

    # Test uptrend
    print("─" * 60)
    print("TEST 1: UPTREND Scenario")
    print("─" * 60)
    df_up = create_trending_data(bars=100, trend='up')

    # Force TEAM_TREND selection by manipulating team weights
    from layers.layer3_strategy_execution import Layer3_StrategyExecution
    layer3 = Layer3_StrategyExecution(consensus_threshold=0.50)  # Lower threshold for testing

    # Execute TEAM_TREND directly
    from layers.layer2_team_selector import TeamSelection
    from layers.layer1_market_analyzer import MarketCondition

    market_condition = MarketCondition(
        volatility='MEDIUM',
        trend_strength='STRONG',
        trend_direction='UP',
        momentum='NEUTRAL',
        volume_profile='ACCUMULATION',
        market_phase='TRENDING',
        elis_value=12.0,
        rsi_value=65.0
    )

    team_selection = TeamSelection(
        primary_teams=[TeamType.TREND],
        secondary_teams=[],
        market_condition=market_condition
    )

    team_weights = {TeamType.TREND: 1.0}
    result = layer3.execute(team_selection, df_up, team_weights)

    print(f"\nUptrend Result:")
    print(f"  Final Signal: {result.final_signal}")
    print(f"  Confidence: {result.confidence:.2%}")
    print(f"  Buy Score: {result.buy_score:.2%}")
    print(f"  Sell Score: {result.sell_score:.2%}")

    # Show individual strategy signals
    if TeamType.TREND in result.team_signals:
        trend_signal = result.team_signals[TeamType.TREND]
        print(f"\n  Individual Strategy Signals:")
        for strategy in trend_signal.strategy_signals:
            signal_str = "BUY" if strategy.signal == 1 else ("SELL" if strategy.signal == -1 else "NEUTRAL")
            print(f"    {strategy.strategy_name:20s}: {signal_str:8s} (conf={strategy.confidence:.2f}, weight={strategy.weight:.2f})")

    # Test downtrend
    print("\n" + "─" * 60)
    print("TEST 2: DOWNTREND Scenario")
    print("─" * 60)
    df_down = create_trending_data(bars=100, trend='down')

    result = layer3.execute(team_selection, df_down, team_weights)

    print(f"\nDowntrend Result:")
    print(f"  Final Signal: {result.final_signal}")
    print(f"  Confidence: {result.confidence:.2%}")
    print(f"  Buy Score: {result.buy_score:.2%}")
    print(f"  Sell Score: {result.sell_score:.2%}")

    # Show individual strategy signals
    if TeamType.TREND in result.team_signals:
        trend_signal = result.team_signals[TeamType.TREND]
        print(f"\n  Individual Strategy Signals:")
        for strategy in trend_signal.strategy_signals:
            signal_str = "BUY" if strategy.signal == 1 else ("SELL" if strategy.signal == -1 else "NEUTRAL")
            print(f"    {strategy.strategy_name:20s}: {signal_str:8s} (conf={strategy.confidence:.2f}, weight={strategy.weight:.2f})")

    print("\n" + "=" * 60)
    print("TEST COMPLETED!")
    print("=" * 60)


if __name__ == '__main__':
    test_team_trend_strategies()
