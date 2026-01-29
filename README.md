# 🤖 3 Katmanlı Trading Bot

Kıvanç Özbilgiç indikatörlerine dayalı, 3 katmanlı mimari ile çalışan profesyonel trading bot sistemi.

## 📋 Mimari Genel Bakış

```
┌─────────────────────────────────────────────────────────────────┐
│                    LAYER 1: MARKET ANALYZER                      │
│         (Piyasa Durumu & Grafik Analizi)                        │
├─────────────────────────────────────────────────────────────────┤
│  Volatilite │ Trend Yönü │ Momentum │ Hacim │ Piyasa Fazı       │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                  LAYER 2: TEAM SELECTOR                          │
│              (Strateji Takımı Seçici)                           │
├─────────────────────────────────────────────────────────────────┤
│ TREND │ RANGE │ BREAKOUT │ SCALP │ REVERSAL │ MOMENTUM │ HYBRID │ STOPLOSS │
└──────────────────────────┬──────────────────────────────────────┘
                           │
                           ▼
┌─────────────────────────────────────────────────────────────────┐
│                 LAYER 3: STRATEGY EXECUTION                      │
│              (Strateji Çalıştırma & Sinyal)                     │
├─────────────────────────────────────────────────────────────────┤
│  Her takımdaki stratejiler paralel çalışır                      │
│  Konsensüs veya ağırlıklı oylama ile sinyal üretilir           │
└─────────────────────────────────────────────────────────────────┘
```

## 🚀 Kurulum

### Gereksinimler

```bash
Python 3.8+
numpy
pandas
```

### Kurulum Adımları

1. Repository'yi klonlayın veya indirin

2. Bağımlılıkları yükleyin:
```bash
pip install -r requirements.txt
```

## 💡 Kullanım

### Temel Kullanım

```python
from trading_bot import TradingBot
import pandas as pd

# OHLC verisi hazırlayın
df = pd.DataFrame({
    'open': [...],
    'high': [...],
    'low': [...],
    'close': [...],
    'volume': [...]
})

# Bot'u oluşturun
bot = TradingBot(
    elis_gear=2,           # Volatilite ölçüm seviyesi (1-5)
    elis_period=50,        # ELiS periyodu
    consensus_threshold=0.60  # Sinyal için %60 konsensüs
)

# Analiz yapın
analysis = bot.analyze(df)

# Sonuçları görüntüleyin
print(analysis)

# Sadece sinyal almak için
signal = bot.get_signal(df)  # 'BUY', 'SELL', veya 'HOLD'
```

### Test Çalıştırma

```bash
python test_bot.py
```

Test suite şunları içerir:
- ✅ Ana bot testi (test_bot.py)
- ✅ 8 takım testi (test_team_trend.py, test_team_range.py, vb.)
- ✅ Farklı piyasa koşulları (uptrend, downtrend, sideways, volatile)
- ✅ ELiS volatilite ölçümleri
- ✅ Tüm 57 stratejinin doğrulaması

Veya tek tek takımları test edin:
```bash
python test_team_trend.py      # TEAM_TREND testi
python test_team_stoploss.py   # TEAM_STOPLOSS testi
# ... diğer takımlar
```

## 📊 Layer 1: Market Analyzer

Piyasa durumunu analiz eder ve şu metrikleri ölçer:

| Metrik | Değerler | Açıklama |
|--------|----------|----------|
| **Volatilite** | LOW / MEDIUM / HIGH / EXTREME | ELiS ile ölçülür |
| **Trend Gücü** | NONE / WEAK / MODERATE / STRONG | ADX ile ölçülür |
| **Trend Yönü** | UP / DOWN / SIDEWAYS | MavilimW, AlphaTrend ile |
| **Momentum** | OVERSOLD / NEUTRAL / OVERBOUGHT | RSI ile |
| **Hacim** | ACCUMULATION / DISTRIBUTION / NEUTRAL | OBV, VPCI ile |
| **Piyasa Fazı** | TRENDING / CONSOLIDATION / BREAKOUT_READY / REVERSAL_ZONE | Kombinasyon |

### Kullanılan İndikatörler

- ✅ **ELiS** - Elevated Leverage Index System (Volatilite)
- ✅ **RSI** - Momentum ve aşırı alım/satım
- ✅ **ADX** - Trend gücü ölçümü
- ✅ **MavilimW** - Trend yönü
- ✅ **AlphaTrend** - Trend yönü
- ✅ **OBV/Volume** - Hacim analizi

## 🎯 Layer 2: Team Selector

Piyasa durumuna göre en uygun strateji takımlarını seçer:

| Piyasa Durumu | Seçilen Takım(lar) |
|---------------|-------------------|
| Strong Trend + High Volume | TEAM_TREND + TEAM_MOMENTUM |
| Weak Trend + Low Volatility | TEAM_RANGE + TEAM_SCALP |
| Squeeze + Increasing Volume | TEAM_BREAKOUT |
| Oversold + Vix Fix Signal | TEAM_REVERSAL |
| Mixed Signals | TEAM_HYBRID |
| High Volatility + No Clear Trend | TEAM_SCALP |

### Strateji Takımları (✅ Tamamlandı!)

1. **TEAM_TREND** (8 strateji) ✅ - Trend takip
2. **TEAM_RANGE** (7 strateji) ✅ - Yatay piyasa
3. **TEAM_BREAKOUT** (7 strateji) ✅ - Kırılım
4. **TEAM_SCALP** (7 strateji) ✅ - Kısa vadeli
5. **TEAM_REVERSAL** (7 strateji) ✅ - Dönüş
6. **TEAM_MOMENTUM** (8 strateji) ✅ - Momentum
7. **TEAM_HYBRID** (6 strateji) ✅ - Adaptif
8. **TEAM_STOPLOSS** (7 strateji) ✅ - Risk yönetimi

**Toplam: 57 strateji, 46 gösterge - %100 Tamamlandı! 🎉**

## ⚡ Layer 3: Strategy Execution

Seçilen takımların stratejilerini çalıştırır ve sinyal üretir:

### Sinyal Üretme Algoritması

```python
# Her strateji kendi ağırlığına göre oy kullanır
buy_score = sum(strategy_weight for strategy in strategies if strategy.signal == BUY)
sell_score = sum(strategy_weight for strategy in strategies if strategy.signal == SELL)

# Konsensüs kontrolü (%60 eşik)
if buy_score >= 0.60:
    return "BUY"
elif sell_score >= 0.60:
    return "SELL"
else:
    return "HOLD"
```

## 📁 Proje Yapısı

```
kıvanc-strateji/
├── bot_architecture.md          # Mimari dokümantasyon
├── README.md                     # Bu dosya
├── STATUS.md                     # Proje durumu (%100 tamamlandı!)
├── requirements.txt              # Python bağımlılıkları
├── trading_bot.py               # Ana bot sınıfı
├── example_usage.py             # Örnek kullanım
├── test_bot.py                  # Ana test suite
├── test_team_*.py               # Takım bazlı testler (8 adet)
├── run_test.sh                  # Test çalıştırıcı
├── TEAM_*_COMPLETE.md           # Takım dokümantasyonları (8 adet)
├── indicators/                   # İndikatör modülleri (46 gösterge!)
│   ├── __init__.py
│   ├── kivanc_base.py           # Temel hesaplamalar (SMA, EMA, RSI, ATR)
│   ├── elis.py                  # ELiS volatilite göstergesi
│   ├── alphatrend.py            # AlphaTrend
│   ├── supertrend.py            # SuperTrend
│   ├── mavilimw.py              # MavilimW
│   ├── most.py                  # MOST (Moving Stop Loss)
│   ├── parabolic_sar.py         # Parabolic SAR
│   └── ... (41 gösterge daha)
└── layers/                       # Bot katmanları
    ├── __init__.py
    ├── layer1_market_analyzer.py    # ✅ Piyasa analizi
    ├── layer2_team_selector.py      # ✅ Takım seçimi (8 takım)
    └── layer3_strategy_execution.py # ✅ Sinyal üretimi (57 strateji)
```

## 📋 Tamamlanan Özellikler

### ✅ Tüm 8 Takım Tamamlandı

**TEAM_TREND** (8 strateji):
- AlphaTrend, SuperTrend, MavilimW, PMax, Follow Line, Half Trend, Trend Magic, OTO Trend

**TEAM_RANGE** (7 strateji):
- Bollinger %B, Bollinger Bandwidth, Twin Range Filter, Keltner Channels, Darvas Box, Vostro, Normalized QQE

**TEAM_BREAKOUT** (7 strateji):
- Isolated Peaks, TD Sequential, Squeeze Momentum, TEMA, Tillson T3, Trend Continuation Factor, ROCX

**TEAM_SCALP** (7 strateji):
- Scalping Line, Inverse Fisher RSI, Laguerre RSI, PPO, Demarker, Center of Gravity, Super Smooth MACD

**TEAM_REVERSAL** (7 strateji):
- Williams VIX Fix, Coppock Curve, Fisher Transform, RSI Divergence, MACD Divergence, Wave Trend, KDJ

**TEAM_MOMENTUM** (8 strateji):
- Awesome Oscillator, Accelerator Oscillator, Waddah Attar, VWMACD, Know Sure Thing, True Strength Index, Relative Vigor Index (RVI Old), WaveTrend

**TEAM_HYBRID** (6 strateji):
- UCS, Reversal Points, QQE, RVI, Coppock Curve, Williams VIX Fix

**TEAM_STOPLOSS** (7 strateji):
- MOST, Chandelier Exit, Chande Kroll Stop, Parabolic SAR, ATR Trailing Stop, Volatility Stop, SuperTrend

### 🔧 Gelecek Geliştirmeler

- [ ] Gerçek exchange entegrasyonu (Binance API, CCXT)
- [ ] Backtest modülü (geçmiş verilerle test)
- [ ] Live trading desteği (gerçek zamanlı işlem)
- [ ] Web dashboard (görselleştirme)
- [ ] Position sizing algoritmaları
- [ ] Paper trading modu (simülasyon)

## 📈 Örnek Çıktı

```
============================================================
BOT ANALYSIS
============================================================

MarketCondition(
  Volatility: MEDIUM (ELiS=12.0)
  Trend: MODERATE UP
  Momentum: NEUTRAL
  Volume: ACCUMULATION
  Phase: TRENDING
)
------------------------------------------------------------
TeamSelection(
  Primary: TEAM_TREND, TEAM_MOMENTUM
  Secondary:
  Market: TRENDING
)
------------------------------------------------------------
ExecutionResult
  SIGNAL: BUY (confidence=68%)
  Buy: 68%, Sell: 12%
  Active Teams: TEAM_TREND, TEAM_MOMENTUM
============================================================
```

## 🎉 Proje Durumu

**✅ %100 TAMAMLANDI!**
- 8 takım tamamlandı
- 57 strateji implementasyonu
- 46 gösterge modülü
- 8 test dosyası
- Kapsamlı dokümantasyon

## ⚠️ Önemli Notlar

1. **Bu bir geliştirme projesidir** - Gerçek para ile kullanmadan önce kapsamlı backtesting yapın
2. **Tüm stratejiler tamamlandı** - 57 strateji, 46 gösterge hazır
3. **Risk yönetimi** - TEAM_STOPLOSS ile 7 farklı stop loss stratejisi mevcut
4. **Piyasa koşulları** - Her takım farklı piyasa koşulları için optimize edilmiştir
5. **Test edildi** - Her takım için ayrı test dosyaları ile doğrulandı

## 📝 Lisans

Bu proje Kıvanç Özbilgiç'in açık kaynak indikatörlerini kullanmaktadır.

## 🙏 Teşekkürler

- **Kıvanç Özbilgiç** - İndikatör geliştirmeleri için
- TradingView topluluğu

## 📞 İletişim

Sorularınız için issue açabilirsiniz.

---

**⚡ Developed with Claude Code**
