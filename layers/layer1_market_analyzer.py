"""
Layer 1: Market Analyzer
Piyasa durumunu analiz eder ve Layer 2'ye besleme yapar

Ölçülen Metrikler:
- Volatilite: LOW / MEDIUM / HIGH / EXTREME
- Trend Gücü: NONE / WEAK / MODERATE / STRONG
- Trend Yönü: UP / DOWN / SIDEWAYS
- Momentum: OVERSOLD / NEUTRAL / OVERBOUGHT
- Hacim Profili: ACCUMULATION / DISTRIBUTION / NEUTRAL
- Piyasa Fazı: TRENDING / CONSOLIDATION / BREAKOUT_READY / REVERSAL_ZONE
"""

import pandas as pd
import numpy as np
from typing import Dict, Literal
from dataclasses import dataclass
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from indicators.elis import ELiS
from indicators import supertrend, alphatrend, mavilimw, rsi, sma
from indicators.squeeze_momentum import squeeze_momentum
from indicators.williams_vix_fix import williams_vix_fix

# Type definitions
VolatilityLevel = Literal['LOW', 'MEDIUM', 'HIGH', 'EXTREME']
TrendStrength = Literal['NONE', 'WEAK', 'MODERATE', 'STRONG']
TrendDirection = Literal['UP', 'DOWN', 'SIDEWAYS']
MomentumLevel = Literal['OVERSOLD', 'NEUTRAL', 'OVERBOUGHT']
VolumeProfile = Literal['ACCUMULATION', 'DISTRIBUTION', 'NEUTRAL']
MarketPhase = Literal['TRENDING', 'CONSOLIDATION', 'BREAKOUT_READY', 'REVERSAL_ZONE']


@dataclass
class MarketCondition:
    """Piyasa durumu bilgilerini tutan dataclass"""
    volatility: VolatilityLevel
    trend_strength: TrendStrength
    trend_direction: TrendDirection
    momentum: MomentumLevel
    volume_profile: VolumeProfile
    market_phase: MarketPhase

    # Ham değerler (debug için)
    elis_value: float
    adx_value: float = None
    rsi_value: float = None

    def __repr__(self):
        return (f"MarketCondition(\n"
                f"  Volatility: {self.volatility} (ELiS={self.elis_value:.1f})\n"
                f"  Trend: {self.trend_strength} {self.trend_direction}\n"
                f"  Momentum: {self.momentum}\n"
                f"  Volume: {self.volume_profile}\n"
                f"  Phase: {self.market_phase}\n"
                f")")


class Layer1_MarketAnalyzer:
    """
    Layer 1: Market Analyzer

    Piyasa durumunu çeşitli indikatörlerle analiz eder ve kategorize eder.
    """

    def __init__(
        self,
        elis_gear: int = 2,
        elis_period: int = 50,
        adx_period: int = 14,
        rsi_period: int = 14
    ):
        """
        Parameters:
        -----------
        elis_gear : int
            ELiS kaldıraç seviyesi (1-5)
        elis_period : int
            ELiS periyodu
        adx_period : int
            ADX periyodu (trend gücü)
        rsi_period : int
            RSI periyodu (momentum)
        """
        self.elis = ELiS(gear=elis_gear, period=elis_period)
        self.adx_period = adx_period
        self.rsi_period = rsi_period

    def analyze(self, df: pd.DataFrame) -> MarketCondition:
        """
        Piyasa durumunu analiz et

        Parameters:
        -----------
        df : pd.DataFrame
            OHLC data (columns: open, high, low, close, volume)

        Returns:
        --------
        MarketCondition
            Piyasa durum bilgileri
        """
        # ELiS ile volatilite analizi
        elis_series = self.elis.calculate(df)
        current_elis = elis_series.iloc[-1]

        # Volatilite seviyesi
        volatility = self._get_volatility_level(current_elis)

        # ADX ile trend gücü (TODO: ADX indikatörü eklenecek)
        # Şimdilik basit bir trend gücü hesaplaması
        trend_strength = self._calculate_trend_strength(df)

        # Trend yönü (TODO: MavilimW, AlphaTrend eklenecek)
        trend_direction = self._calculate_trend_direction(df)

        # RSI ile momentum (TODO: RSI indikatörü eklenecek)
        momentum = self._calculate_momentum(df)

        # Hacim profili (TODO: OBV, VPCI eklenecek)
        volume_profile = self._calculate_volume_profile(df)

        # Piyasa fazı
        market_phase = self._determine_market_phase(
            volatility, trend_strength, trend_direction, volume_profile, df
        )

        return MarketCondition(
            volatility=volatility,
            trend_strength=trend_strength,
            trend_direction=trend_direction,
            momentum=momentum,
            volume_profile=volume_profile,
            market_phase=market_phase,
            elis_value=current_elis
        )

    def _get_volatility_level(self, elis_value: float) -> VolatilityLevel:
        """ELiS değerine göre volatilite seviyesi"""
        return self.elis.get_volatility_level(elis_value)

    def _calculate_trend_strength(self, df: pd.DataFrame) -> TrendStrength:
        """
        Trend gücünü hesapla (geçici basit implementasyon)
        TODO: ADX eklendiğinde güncellenecek
        """
        # Basit SMA crossover kullanarak trend gücü tahmini
        close = df['close']
        sma20 = close.rolling(20).mean()
        sma50 = close.rolling(50).mean()

        if len(close) < 50:
            return 'NONE'

        current_price = close.iloc[-1]
        sma20_val = sma20.iloc[-1]
        sma50_val = sma50.iloc[-1]

        # Trend gücü göstergesi olarak fiyat-SMA mesafesi
        distance_pct = abs(current_price - sma50_val) / sma50_val * 100

        if distance_pct < 2:
            return 'NONE'
        elif distance_pct < 5:
            return 'WEAK'
        elif distance_pct < 10:
            return 'MODERATE'
        else:
            return 'STRONG'

    def _calculate_trend_direction(self, df: pd.DataFrame) -> TrendDirection:
        """
        Trend yönünü hesapla (AlphaTrend, MavilimW, SuperTrend konsensüsü)
        """
        close = df['close']
        high = df['high']
        low = df['low']

        if len(close) < 50:
            return 'SIDEWAYS'

        # AlphaTrend
        try:
            _, alpha_dir, _ = alphatrend(high, low, close)
            alpha_trend = alpha_dir.iloc[-1]
        except:
            alpha_trend = 0

        # MavilimW
        try:
            mav = mavilimw(close)
            mav_trend = 1 if close.iloc[-1] > mav.iloc[-1] else -1
        except:
            mav_trend = 0

        # SuperTrend
        try:
            _, st_dir, _ = supertrend(high, low, close)
            st_trend = st_dir.iloc[-1]
        except:
            st_trend = 0

        # Konsensüs
        trend_sum = alpha_trend + mav_trend + st_trend

        if trend_sum >= 2:
            return 'UP'
        elif trend_sum <= -2:
            return 'DOWN'
        else:
            return 'SIDEWAYS'

    def _calculate_momentum(self, df: pd.DataFrame) -> MomentumLevel:
        """
        Momentum seviyesini hesapla (geçici basit RSI implementasyonu)
        TODO: Tam RSI indikatörü eklendiğinde güncellenecek
        """
        close = df['close']
        delta = close.diff()

        gain = delta.where(delta > 0, 0)
        loss = -delta.where(delta < 0, 0)

        avg_gain = gain.rolling(self.rsi_period).mean()
        avg_loss = loss.rolling(self.rsi_period).mean()

        rs = avg_gain / (avg_loss + 1e-10)
        rsi = 100 - (100 / (1 + rs))

        if len(rsi) < self.rsi_period:
            return 'NEUTRAL'

        current_rsi = rsi.iloc[-1]

        if current_rsi < 30:
            return 'OVERSOLD'
        elif current_rsi > 70:
            return 'OVERBOUGHT'
        else:
            return 'NEUTRAL'

    def _calculate_volume_profile(self, df: pd.DataFrame) -> VolumeProfile:
        """
        Hacim profilini hesapla (geçici basit implementasyon)
        TODO: OBV, VPCI eklendiğinde güncellenecek
        """
        if 'volume' not in df.columns:
            return 'NEUTRAL'

        close = df['close']
        volume = df['volume']

        # Son 20 barın hacim ortalaması
        avg_volume = volume.rolling(20).mean()

        if len(volume) < 20:
            return 'NEUTRAL'

        # Fiyat değişimi ve hacim ilişkisi
        price_change = close.diff()
        volume_ratio = volume / avg_volume

        recent_price_change = price_change.iloc[-5:].sum()
        recent_volume_ratio = volume_ratio.iloc[-5:].mean()

        if recent_price_change > 0 and recent_volume_ratio > 1.2:
            return 'ACCUMULATION'
        elif recent_price_change < 0 and recent_volume_ratio > 1.2:
            return 'DISTRIBUTION'
        else:
            return 'NEUTRAL'

    def _determine_market_phase(
        self,
        volatility: VolatilityLevel,
        trend_strength: TrendStrength,
        trend_direction: TrendDirection,
        volume_profile: VolumeProfile,
        df: pd.DataFrame = None
    ) -> MarketPhase:
        """
        Piyasa fazını belirle

        Kurallar:
        - TRENDING: Güçlü trend + yüksek hacim
        - CONSOLIDATION: Düşük volatilite + zayıf trend
        - BREAKOUT_READY: Squeeze on + artan hacim
        - REVERSAL_ZONE: Aşırı volatilite + Williams Vix Fix
        """
        # Squeeze Momentum kontrolü
        squeeze_on = False
        if df is not None:
            try:
                _, squeeze_status = squeeze_momentum(
                    df['high'], df['low'], df['close']
                )
                squeeze_on = squeeze_status.iloc[-1] == 1
            except:
                pass

        # Williams Vix Fix kontrolü
        vix_signal = False
        if df is not None:
            try:
                _, vix_sig = williams_vix_fix(df['close'])
                vix_signal = vix_sig.iloc[-1] == 1
            except:
                pass

        # TRENDING
        if trend_strength in ['STRONG', 'MODERATE'] and trend_direction != 'SIDEWAYS':
            if volume_profile == 'ACCUMULATION':
                return 'TRENDING'

        # BREAKOUT_READY (Squeeze on + volume artışı)
        if squeeze_on and volume_profile in ['ACCUMULATION', 'DISTRIBUTION']:
            return 'BREAKOUT_READY'

        # CONSOLIDATION
        if volatility == 'LOW' and trend_strength in ['NONE', 'WEAK']:
            return 'CONSOLIDATION'

        # REVERSAL_ZONE (Williams Vix Fix + yüksek volatilite)
        if vix_signal or (volatility in ['HIGH', 'EXTREME'] and volume_profile == 'DISTRIBUTION'):
            return 'REVERSAL_ZONE'

        # Default
        return 'CONSOLIDATION'
