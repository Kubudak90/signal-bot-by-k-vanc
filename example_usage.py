"""
Örnek Kullanım Script
Trading Bot'un gerçek kullanımda nasıl çalıştırılacağını gösterir
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from trading_bot import TradingBot


def load_market_data(symbol: str) -> pd.DataFrame:
    """
    Gerçek piyasa verisini yükle

    NOT: Bu fonksiyon örnek amaçlıdır.
    Gerçek kullanımda Binance, CCXT veya başka bir veri kaynağından
    OHLC verisini çekmeniz gerekir.

    Parameters:
    -----------
    symbol : str
        İşlem çifti (örn: 'BTCUSDT')

    Returns:
    --------
    pd.DataFrame
        OHLC verisi
    """
    # ÖRN: Binance'den veri çekmek için:
    # from binance.client import Client
    # client = Client(api_key, api_secret)
    # klines = client.get_klines(symbol=symbol, interval='1h', limit=100)
    # df = pd.DataFrame(klines, columns=['timestamp', 'open', 'high', 'low', 'close', 'volume', ...])

    # Şimdilik örnek veri üretelim
    print(f"⚠️  UYARI: Bu örnek veridir. Gerçek kullanımda veri kaynağı entegre edilmelidir.")

    days = 100
    np.random.seed(42)
    base_price = 100.0
    prices = [base_price]

    for i in range(days - 1):
        change = 0.001 + 0.015 * np.random.randn()
        new_price = prices[-1] * (1 + change)
        prices.append(new_price)

    prices = np.array(prices)
    data = []
    start_date = datetime.now() - timedelta(days=days)

    for i, close in enumerate(prices):
        daily_vol = 0.0075
        open_price = close * (1 + daily_vol * np.random.randn())
        high = max(open_price, close) * (1 + abs(daily_vol * np.random.randn()))
        low = min(open_price, close) * (1 - abs(daily_vol * np.random.randn()))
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


def main():
    """Ana uygulama"""

    print("="*60)
    print("🤖 3 KATMANLI TRADING BOT")
    print("="*60)
    print()

    # 1. Trading Bot'u oluştur
    print("📊 Bot başlatılıyor...")
    bot = TradingBot(
        elis_gear=2,              # Standart volatilite ölçümü
        elis_period=50,           # 50 periyotluk ELiS
        consensus_threshold=0.60  # %60 konsensüs eşiği
    )
    print("✅ Bot hazır!")
    print()

    # 2. Piyasa verisini yükle
    symbol = "BTCUSDT"
    print(f"📈 {symbol} verisi yükleniyor...")
    df = load_market_data(symbol)
    print(f"✅ {len(df)} bar veri yüklendi")
    print(f"   Tarih aralığı: {df.index[0]} - {df.index[-1]}")
    print(f"   Son fiyat: ${df['close'].iloc[-1]:.2f}")
    print()

    # 3. Piyasa analizi yap
    print("🔍 Piyasa analizi yapılıyor...")
    analysis = bot.analyze(df)
    print()

    # 4. Sonuçları göster
    print("="*60)
    print("📊 ANALİZ SONUÇLARI")
    print("="*60)
    print()

    # Piyasa durumu
    mc = analysis.market_condition
    print("📈 Piyasa Durumu:")
    print(f"   • Volatilite: {mc.volatility} (ELiS={mc.elis_value:.1f})")
    print(f"   • Trend: {mc.trend_strength} {mc.trend_direction}")
    print(f"   • Momentum: {mc.momentum}")
    print(f"   • Hacim: {mc.volume_profile}")
    print(f"   • Faz: {mc.market_phase}")
    print()

    # Aktif takımlar
    ts = analysis.team_selection
    print("🎯 Aktif Strateji Takımları:")
    if ts.primary_teams:
        print(f"   Primary: {', '.join([t.value for t in ts.primary_teams])}")
    if ts.secondary_teams:
        print(f"   Secondary: {', '.join([t.value for t in ts.secondary_teams])}")
    print()

    # Sinyal
    er = analysis.execution_result
    signal_icon = "🟢" if er.final_signal == "BUY" else "🔴" if er.final_signal == "SELL" else "⚪"
    print(f"{signal_icon} SİNYAL: {er.final_signal}")
    print(f"   • Güven: {er.confidence:.1%}")
    print(f"   • Buy Score: {er.buy_score:.1%}")
    print(f"   • Sell Score: {er.sell_score:.1%}")
    print()

    # Karar
    print("="*60)
    print("💡 ÖNERİ")
    print("="*60)

    if er.final_signal == "BUY":
        print(f"✅ LONG pozisyon açılabilir (Güven: {er.confidence:.1%})")
        print(f"   • Piyasa Fazı: {mc.market_phase}")
        print(f"   • Volatilite: {mc.volatility}")

    elif er.final_signal == "SELL":
        print(f"✅ SHORT pozisyon açılabilir (Güven: {er.confidence:.1%})")
        print(f"   • Piyasa Fazı: {mc.market_phase}")
        print(f"   • Volatilite: {mc.volatility}")

    else:
        print("⏸️  BEKLE - Konsensüs sağlanamadı")
        print(f"   • Buy Score: {er.buy_score:.1%} (Gerekli: ≥60%)")
        print(f"   • Sell Score: {er.sell_score:.1%} (Gerekli: ≥60%)")
        print("   • Daha net sinyal bekleyin")

    print()
    print("="*60)

    # Risk uyarısı
    print()
    print("⚠️  UYARI: Bu sadece bir analiz aracıdır.")
    print("   Gerçek para ile işlem yapmadan önce:")
    print("   • Kapsamlı backtesting yapın")
    print("   • Risk yönetimi kuralları belirleyin")
    print("   • Stop loss seviyelerini ayarlayın")
    print("   • Pozisyon boyutlarını hesaplayın")
    print()


if __name__ == '__main__':
    main()
