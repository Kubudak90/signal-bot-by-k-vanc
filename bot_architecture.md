# 🤖 3 Katmanlı Trading Bot Mimarisi

## Genel Yapı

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

---

## 📊 LAYER 1: Market Analyzer (Piyasa Analiz Katmanı)

### Ölçülen Metrikler:

| Metrik | Hesaplama | Çıktı |
|--------|-----------|-------|
| **Volatilite** | ATR/Price, Bollinger BandWidth, ELiS | LOW / MEDIUM / HIGH / EXTREME |
| **Trend Gücü** | ADX, Trend Intensity Index, Vortex | NONE / WEAK / MODERATE / STRONG |
| **Trend Yönü** | MavilimW, SuperTrend, AlphaTrend | UP / DOWN / SIDEWAYS |
| **Momentum** | RSI, MACD, Awesome Oscillator | OVERSOLD / NEUTRAL / OVERBOUGHT |
| **Hacim Profili** | OBV, VPCI, Klinger | ACCUMULATION / DISTRIBUTION / NEUTRAL |
| **Piyasa Fazı** | Squeeze Momentum, Williams Vix Fix | TRENDING / CONSOLIDATION / BREAKOUT_READY / REVERSAL_ZONE |

### Layer 1 Kullanacağı İndikatörler:
```
- ELiS (Volatilite ölçümü)
- Bollinger BandWidth (Sıkışma tespiti)
- ADX / Trend Intensity Index (Trend gücü)
- MavilimW / AlphaTrend (Trend yönü)
- Squeeze Momentum Indicator (Piyasa fazı)
- Williams Vix Fix (Dip tespiti)
- VPCI / OBV (Hacim analizi)
```

---

## 🎯 LAYER 2: Team Selector (Takım Seçici)

### Karar Matrisi:

| Piyasa Durumu | Seçilecek Takım(lar) |
|---------------|---------------------|
| Strong Trend + High Volume | TEAM_TREND + TEAM_MOMENTUM |
| Weak Trend + Low Volatility | TEAM_RANGE + TEAM_SCALP |
| Squeeze + Increasing Volume | TEAM_BREAKOUT |
| Oversold + Vix Fix Signal | TEAM_REVERSAL |
| Mixed Signals | TEAM_HYBRID |
| High Volatility + No Clear Trend | TEAM_SCALP |
| Strong Trend + Pullback | TEAM_TREND + TEAM_REVERSAL |

---

## ⚡ LAYER 3: Strateji Takımları

---

### 🟢 TEAM_TREND (Trend Takip Takımı)
**Aktif Olma Koşulu:** Güçlü trend tespit edildiğinde

| # | Strateji | Görevi | Sinyal Ağırlığı |
|---|----------|--------|-----------------|
| 1 | **AlphaTrend** | Ana trend yönü | 20% |
| 2 | **SuperTrend** | Trend onay + Stop | 15% |
| 3 | **MavilimW** | Uzun vadeli trend | 15% |
| 4 | **PMax** | Trend + Trailing Stop | 15% |
| 5 | **Tillson T3** | Smooth trend | 10% |
| 6 | **TEMA** | Hızlı trend | 10% |
| 7 | **HalfTrend** | Trend değişimi | 10% |
| 8 | **Follow Line** | Trend takip | 5% |

**Çıkış Stratejileri:** MOST, Chandelier Exit, Chande Kroll Stop

---

### 🟡 TEAM_RANGE (Yatay Piyasa Takımı)
**Aktif Olma Koşulu:** Düşük volatilite + Sideways market

| # | Strateji | Görevi | Sinyal Ağırlığı |
|---|----------|--------|-----------------|
| 1 | **Bollinger %B** | Bant içi pozisyon | 20% |
| 2 | **RSI** | Aşırı alım/satım | 20% |
| 3 | **Stochastic (KDJ)** | Döngü tespiti | 15% |
| 4 | **DeMarker** | Aşırı bölge | 15% |
| 5 | **Wave Trend Oscillator** | Dönüş sinyali | 15% |
| 6 | **Laguerre RSI** | Smooth RSI | 10% |
| 7 | **Center of Gravity** | Ortalamaya dönüş | 5% |

**Hedef:** Bant kenarlarından ortalamaya oyna

---

### 🔵 TEAM_BREAKOUT (Kırılım Takımı)
**Aktif Olma Koşulu:** Squeeze tespit + Hacim artışı

| # | Strateji | Görevi | Sinyal Ağırlığı |
|---|----------|--------|-----------------|
| 1 | **Squeeze Momentum** | Sıkışma tespiti | 25% |
| 2 | **Bollinger BandWidth** | Daralma ölçümü | 20% |
| 3 | **Keltner Channels** | Kanal kırılımı | 15% |
| 4 | **Darvas Box** | Box kırılımı | 15% |
| 5 | **Twin Range Filter** | Range kırılımı | 10% |
| 6 | **Waddah Attar Explosion** | Patlama sinyali | 10% |
| 7 | **OTO TREND** | Trend çizgi kırılımı | 5% |

**Onay:** Hacim artışı (VPCI, OBV, Klinger)

---

### 🟣 TEAM_SCALP (Kısa Vadeli Takım)
**Aktif Olma Koşulu:** Yüksek volatilite + Kısa zaman dilimi

| # | Strateji | Görevi | Sinyal Ağırlığı |
|---|----------|--------|-----------------|
| 1 | **Scalping Line** | Hızlı giriş/çıkış | 20% |
| 2 | **MACD (Super Smoothed)** | Momentum | 15% |
| 3 | **Fisher Transform** | Hızlı dönüş | 15% |
| 4 | **Inverse Fisher RSI** | Smooth sinyal | 15% |
| 5 | **Trend Magic** | Kısa trend | 15% |
| 6 | **VOSTRO** | Scalp sinyali | 10% |
| 7 | **PPO** | Momentum onay | 10% |

**Stop:** Sıkı trailing stop (MOST, Trail Stop)

---

### 🔴 TEAM_REVERSAL (Dönüş Takımı)
**Aktif Olma Koşulu:** Aşırı alım/satım + Divergence

| # | Strateji | Görevi | Sinyal Ağırlığı |
|---|----------|--------|-----------------|
| 1 | **Williams Vix Fix** | Dip tespiti | 20% |
| 2 | **İzole Dip/Tepe** | Pivot noktaları | 20% |
| 3 | **TD Sequential** | Sayım tamamlanma | 15% |
| 4 | **RSI Divergence** | Uyumsuzluk | 15% |
| 5 | **MACD Divergence** | Uyumsuzluk | 10% |
| 6 | **Coppock Curve** | Uzun vadeli dip | 10% |
| 7 | **Normalized QQE** | Dönüş sinyali | 10% |

**Onay:** Hacim onayı + Mum formasyonu

---

### 🟠 TEAM_MOMENTUM (Momentum Takımı)
**Aktif Olma Koşulu:** Trend devam + Güçlü momentum

| # | Strateji | Görevi | Sinyal Ağırlığı |
|---|----------|--------|-----------------|
| 1 | **MACD (VWMACD)** | Hacim ağırlıklı momentum | 20% |
| 2 | **Awesome Oscillator** | Momentum gücü | 15% |
| 3 | **Accelerator Oscillator** | Momentum ivme | 15% |
| 4 | **True Strength Index** | Trend gücü | 15% |
| 5 | **ROCx** | Değişim hızı | 10% |
| 6 | **Know Sure Thing** | Momentum döngü | 10% |
| 7 | **Relative Vigor Index** | Enerji | 10% |
| 8 | **Trend Continuation Factor** | Devam gücü | 5% |

---

### ⚪ TEAM_HYBRID (Hibrit Takım)
**Aktif Olma Koşulu:** Karışık sinyaller veya geçiş dönemleri

| # | Strateji | Görevi | Sinyal Ağırlığı |
|---|----------|--------|-----------------|
| 1 | **AlphaTrend** | Adaptif trend | 20% |
| 2 | **PMax** | Trend + Stop | 15% |
| 3 | **SuperTrended MA** | MA + Trend | 15% |
| 4 | **HOTT LOTT** | High/Low optimized | 15% |
| 5 | **OTTO** | Optimized tracker | 10% |
| 6 | **VIDYA** | Variable MA | 10% |
| 7 | **FRAMA** | Fractal MA | 10% |
| 8 | **McGinley Dynamic** | Adaptif MA | 5% |

---

### 🛡️ TEAM_STOPLOSS (Risk Yönetimi - Her Zaman Aktif)
**Tüm takımlarla birlikte çalışır**

| # | Strateji | Görevi |
|---|----------|--------|
| 1 | **MOST** | Moving Stop Loss |
| 2 | **Chandelier Exit** | ATR bazlı çıkış |
| 3 | **Chande Kroll Stop** | Volatilite stop |
| 4 | **Trail Stop (ISST)** | İz süren stop |
| 5 | **PMax Stop** | Profit maximizer stop |
| 6 | **TrendStop** | Trend bazlı stop |
| 7 | **Parabolic SAR** | Klasik trailing |

---

## 📈 Strateji Dağılım Tablosu

| Strateji | TREND | RANGE | BREAK | SCALP | REVERS | MOMENT | HYBRID |
|----------|:-----:|:-----:|:-----:|:-----:|:------:|:------:|:------:|
| AlphaTrend | ✅ | | | | | | ✅ |
| SuperTrend | ✅ | | | | | | |
| MavilimW | ✅ | | | | | | |
| PMax | ✅ | | | | | | ✅ |
| Tillson T3 | ✅ | | | | | | |
| TEMA | ✅ | | | | | | |
| HalfTrend | ✅ | | | | | | |
| Follow Line | ✅ | | | | | | |
| Bollinger %B | | ✅ | ✅ | | | | |
| RSI | | ✅ | | | ✅ | | |
| KDJ/Stochastic | | ✅ | | | | | |
| DeMarker | | ✅ | | | | | |
| Wave Trend | | ✅ | | | | | |
| Laguerre RSI | | ✅ | | | | | |
| Squeeze Momentum | | | ✅ | | | | |
| Keltner Channels | | | ✅ | | | | |
| Darvas Box | | | ✅ | | | | |
| Twin Range Filter | | | ✅ | | | | |
| Waddah Attar | | | ✅ | | | | |
| Scalping Line | | | | ✅ | | | |
| MACD Smooth | | | | ✅ | | ✅ | |
| Fisher Transform | | | | ✅ | | | |
| Inverse Fisher | | | | ✅ | | | |
| Trend Magic | | | | ✅ | | | |
| VOSTRO | | | | ✅ | | | |
| Williams Vix Fix | | | | | ✅ | | |
| İzole Dip/Tepe | | | | | ✅ | | |
| TD Sequential | | | | | ✅ | | |
| Coppock Curve | | | | | ✅ | | |
| Normalized QQE | | | | | ✅ | | |
| VWMACD | | | | | | ✅ | |
| Awesome Osc | | | | | | ✅ | |
| Accelerator Osc | | | | | | ✅ | |
| TSI | | | | | | ✅ | |
| ROCx | | | | | | ✅ | |
| Know Sure Thing | | | | | | ✅ | |
| HOTT LOTT | | | | | | | ✅ |
| OTTO | | | | | | | ✅ |
| VIDYA | | | | | | | ✅ |
| FRAMA | | | | | | | ✅ |

---

## 🔄 Sinyal Üretme Algoritması

```python
def generate_signal(team_strategies, weights):
    """
    Her takımdaki stratejilerden ağırlıklı sinyal üret
    """
    buy_score = 0
    sell_score = 0
    
    for strategy, weight in zip(team_strategies, weights):
        signal = strategy.get_signal()  # 1: BUY, -1: SELL, 0: NEUTRAL
        
        if signal == 1:
            buy_score += weight
        elif signal == -1:
            sell_score += weight
    
    # Konsensüs eşiği: %60
    if buy_score >= 0.60:
        return "BUY", buy_score
    elif sell_score >= 0.60:
        return "SELL", sell_score
    else:
        return "HOLD", max(buy_score, sell_score)
```

---

## 📊 Örnek Senaryo Akışı

```
1. LAYER 1 Analizi:
   - Volatilite: LOW (ELiS = 8)
   - Trend: WEAK (ADX = 18)
   - Bollinger BandWidth: NARROW (Squeeze)
   - Hacim: INCREASING
   - Sonuç: CONSOLIDATION → BREAKOUT_READY

2. LAYER 2 Takım Seçimi:
   - Birincil: TEAM_BREAKOUT
   - İkincil: TEAM_MOMENTUM (breakout sonrası)

3. LAYER 3 Strateji Çalıştırma:
   TEAM_BREAKOUT aktif:
   - Squeeze Momentum: READY ✅
   - BandWidth: NARROW ✅
   - Keltner: INSIDE ⏳
   - Darvas: BOX FORMING ⏳
   - Waddah Attar: BUILDING ⏳
   
   Sonuç: %40 BUY hazırlık - BEKLE
   
   [Kırılım gerçekleştiğinde]
   - Squeeze: FIRED ✅
   - Keltner: BREAKOUT UP ✅
   - Darvas: BOX BREAK ✅
   - Waddah Attar: EXPLOSION ✅
   - Hacim: CONFIRMED ✅
   
   Sonuç: %85 BUY → LONG POZİSYON AÇ
   Stop: TEAM_STOPLOSS aktif (Chandelier Exit)
```

---

## 🎛️ Konfigürasyon Parametreleri

```json
{
  "layer1": {
    "volatility_threshold": {
      "low": 0.02,
      "medium": 0.04,
      "high": 0.08
    },
    "trend_strength_threshold": {
      "weak": 20,
      "moderate": 35,
      "strong": 50
    }
  },
  "layer2": {
    "team_activation_rules": "config/team_rules.json"
  },
  "layer3": {
    "consensus_threshold": 0.60,
    "min_strategies_agree": 3,
    "signal_timeout_bars": 5
  },
  "risk": {
    "max_position_size": 0.02,
    "max_drawdown": 0.05,
    "risk_reward_min": 2.0
  }
}
```
