"""
Trading Bot Test Script

Bu script bot'u test etmek için örnek veri oluşturur ve analiz yapar.
"""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from trading_bot import TradingBot


def generate_sample_data(
    days: int = 100,
    trend_type: str = 'uptrend'
) -> pd.DataFrame:
    """
    Test için örnek OHLC verisi üret

    Parameters:
    -----------
    days : int
        Kaç günlük veri
    trend_type : str
        'uptrend', 'downtrend', 'sideways', 'volatile'

    Returns:
    --------
    pd.DataFrame
        OHLC verisi
    """
    np.random.seed(42)

    # Başlangıç fiyatı
    base_price = 100.0
    prices = [base_price]

    # Trend parametreleri
    if trend_type == 'uptrend':
        drift = 0.001  # Günlük %0.1 artış
        volatility = 0.015
    elif trend_type == 'downtrend':
        drift = -0.001
        volatility = 0.015
    elif trend_type == 'sideways':
        drift = 0.0
        volatility = 0.008
    elif trend_type == 'volatile':
        drift = 0.0
        volatility = 0.04
    else:
        drift = 0.0
        volatility = 0.02

    # Fiyat serisi oluştur
    for i in range(days - 1):
        change = drift + volatility * np.random.randn()
        new_price = prices[-1] * (1 + change)
        prices.append(new_price)

    prices = np.array(prices)

    # OHLC verisi oluştur
    data = []
    start_date = datetime.now() - timedelta(days=days)

    for i, close in enumerate(prices):
        # Gün içi volatilite
        daily_vol = volatility * 0.5
        open_price = close * (1 + daily_vol * np.random.randn())
        high = max(open_price, close) * (1 + abs(daily_vol * np.random.randn()))
        low = min(open_price, close) * (1 - abs(daily_vol * np.random.randn()))

        # Hacim (rastgele ama realistik)
        volume = np.random.uniform(1_000_000, 5_000_000)

        data.append({
            'timestamp': start_date + timedelta(days=i),
            'open': open_price,
            'high': high,
            'low': low,
            'close': close,
            'volume': volume
        })

    df = pd.DataFrame(data)
    df = df.set_index('timestamp')

    return df


def test_bot_basic():
    """Temel bot testi"""
    print("\n" + "="*60)
    print("TEST 1: Temel Bot Testi")
    print("="*60)

    # Uptrend verisi oluştur
    df = generate_sample_data(days=100, trend_type='uptrend')

    # Bot'u oluştur
    bot = TradingBot(
        elis_gear=2,
        elis_period=50,
        consensus_threshold=0.60
    )

    # Analiz yap
    analysis = bot.analyze(df)

    # Sonuçları göster
    print(analysis)

    # Basit sinyal kontrolü
    signal = bot.get_signal(df)
    print(f"\nBasit Sinyal: {signal}")


def test_different_market_conditions():
    """Farklı piyasa koşullarında test"""
    print("\n" + "="*60)
    print("TEST 2: Farklı Piyasa Koşulları")
    print("="*60)

    market_types = ['uptrend', 'downtrend', 'sideways', 'volatile']
    bot = TradingBot()

    for market_type in market_types:
        print(f"\n{'─'*60}")
        print(f"Market Type: {market_type.upper()}")
        print(f"{'─'*60}")

        df = generate_sample_data(days=100, trend_type=market_type)
        analysis = bot.analyze(df)

        print(f"Volatility: {analysis.market_condition.volatility}")
        print(f"Trend: {analysis.market_condition.trend_strength} {analysis.market_condition.trend_direction}")
        print(f"Market Phase: {analysis.market_condition.market_phase}")
        print(f"Active Teams: {[t.value for t in analysis.team_selection.primary_teams]}")
        print(f"Signal: {analysis.execution_result.final_signal} "
              f"(confidence={analysis.execution_result.confidence:.2%})")


def test_elis_values():
    """ELiS değerlerini test et"""
    print("\n" + "="*60)
    print("TEST 3: ELiS Değerleri")
    print("="*60)

    from indicators.elis import ELiS

    market_types = ['uptrend', 'downtrend', 'sideways', 'volatile']

    for market_type in market_types:
        df = generate_sample_data(days=100, trend_type=market_type)

        elis = ELiS(gear=2, period=50)
        elis_series = elis.calculate(df)

        # Son 5 değer
        last_values = elis_series.tail(5)

        print(f"\n{market_type.upper()}:")
        print(f"  Son ELiS değeri: {last_values.iloc[-1]:.1f}")
        print(f"  Volatilite: {elis.get_volatility_level(last_values.iloc[-1])}")
        print(f"  Son 5 değer: {list(last_values.values)}")


def test_real_time_simulation():
    """Gerçek zamanlı simülasyon (son 10 barı tek tek analiz et)"""
    print("\n" + "="*60)
    print("TEST 4: Gerçek Zamanlı Simülasyon")
    print("="*60)

    df_full = generate_sample_data(days=100, trend_type='uptrend')
    bot = TradingBot()

    print("\nSon 10 bar için analiz:\n")

    for i in range(-10, 0):
        df_slice = df_full.iloc[:i] if i < -1 else df_full

        try:
            signal = bot.get_signal(df_slice)
            date = df_slice.index[-1].strftime('%Y-%m-%d')
            price = df_slice['close'].iloc[-1]

            print(f"{date} | Fiyat: {price:7.2f} | Sinyal: {signal}")

        except Exception as e:
            print(f"Bar {i}: Error - {e}")


if __name__ == '__main__':
    print("\n" + "="*60)
    print("3 KATMANLI TRADING BOT - TEST SÜİTİ")
    print("="*60)

    try:
        # Test 1: Temel test
        test_bot_basic()

        # Test 2: Farklı piyasa koşulları
        test_different_market_conditions()

        # Test 3: ELiS değerleri
        test_elis_values()

        # Test 4: Gerçek zamanlı simülasyon
        test_real_time_simulation()

        print("\n" + "="*60)
        print("TÜM TESTLER TAMAMLANDI!")
        print("="*60 + "\n")

    except Exception as e:
        print(f"\n❌ TEST HATASI: {e}")
        import traceback
        traceback.print_exc()
