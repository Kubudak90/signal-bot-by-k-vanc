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
│ TREND │ RANGE │ BREAKOUT │ SCALP │ REVERSAL │ MOMENTUM │ HYBRID │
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
- ✅ Temel bot testi
- ✅ Farklı piyasa koşulları (uptrend, downtrend, sideways, volatile)
- ✅ ELiS volatilite ölçümleri
- ✅ Gerçek zamanlı simülasyon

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

### Kullanılan İndikatörler (Planlanan)

- ✅ **ELiS** - Elevated Leverage Index System (Volatilite)
- ⏳ **ADX** - Trend gücü
- ⏳ **MavilimW** - Trend yönü
- ⏳ **AlphaTrend** - Trend yönü
- ⏳ **RSI** - Momentum
- ⏳ **OBV/VPCI** - Hacim analizi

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

### Strateji Takımları

1. **TEAM_TREND** (8 strateji) - Trend takip
2. **TEAM_RANGE** (7 strateji) - Yatay piyasa
3. **TEAM_BREAKOUT** (7 strateji) - Kırılım
4. **TEAM_SCALP** (7 strateji) - Kısa vadeli
5. **TEAM_REVERSAL** (7 strateji) - Dönüş
6. **TEAM_MOMENTUM** (8 strateji) - Momentum
7. **TEAM_HYBRID** (8 strateji) - Adaptif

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
├── requirements.txt              # Python bağımlılıkları
├── trading_bot.py               # Ana bot sınıfı
├── test_bot.py                  # Test suite
├── indicators/                   # İndikatör modülleri
│   ├── __init__.py
│   └── elis.py                  # ✅ ELiS indikatörü
├── layers/                       # Bot katmanları
│   ├── __init__.py
│   ├── layer1_market_analyzer.py    # ✅ Piyasa analizi
│   ├── layer2_team_selector.py      # ✅ Takım seçimi
│   └── layer3_strategy_execution.py # ✅ Sinyal üretimi
└── utils/                        # Yardımcı fonksiyonlar
```

## 🔧 Yapılacaklar (TODO)

### İndikatörler (Yüksek Öncelik)

- [ ] **AlphaTrend** - Trend yönü
- [ ] **SuperTrend** - Trend onay
- [ ] **MavilimW** - Uzun vadeli trend
- [ ] **PMax** - Trend + Trailing Stop
- [ ] **Bollinger Bands** - Volatilite bantları
- [ ] **RSI** - Momentum
- [ ] **MACD** - Trend ve momentum
- [ ] **ADX** - Trend gücü

### Stop Loss Stratejileri

- [ ] **MOST** - Moving Stop Loss
- [ ] **Chandelier Exit** - ATR bazlı
- [ ] **Chande Kroll Stop** - Volatilite stop

### Geliştirmeler

- [ ] Gerçek exchange entegrasyonu (Binance, etc.)
- [ ] Backtest modülü
- [ ] Live trading desteği
- [ ] Web dashboard
- [ ] Risk yönetimi modülü
- [ ] Position sizing algoritmaları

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

## ⚠️ Önemli Notlar

1. **Bu bir test sürümüdür** - Gerçek para ile kullanmadan önce kapsamlı backtesting yapın
2. **İndikatörler eksik** - Şu anda sadece ELiS implementasyonu tamamlanmıştır
3. **Risk yönetimi** - Kendi risk yönetimi kurallarınızı ekleyin
4. **Piyasa koşulları** - Bot farklı piyasa koşullarında farklı performans gösterebilir

## 📝 Lisans

Bu proje Kıvanç Özbilgiç'in açık kaynak indikatörlerini kullanmaktadır.

## 🙏 Teşekkürler

- **Kıvanç Özbilgiç** - İndikatör geliştirmeleri için
- TradingView topluluğu

## 📞 İletişim

Sorularınız için issue açabilirsiniz.

---

**⚡ Developed with Claude Code**
