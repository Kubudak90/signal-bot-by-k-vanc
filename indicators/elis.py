"""
ELiS (Elevated Leverage Index System) Indicator
Kıvanç Özbilgiç tarafından geliştirilmiştir.

Volatilite ve kaldıraç seviyesi ölçümü için kullanılır.
Değer aralığı: 1-100
- Düşük değerler (1-5): Düşük volatilite, yüksek kaldıraç
- Orta değerler (6-15): Orta volatilite
- Yüksek değerler (16+): Yüksek volatilite, düşük kaldıraç
"""

import numpy as np
import pandas as pd
from typing import Literal

class ELiS:
    """
    Elevated Leverage Index System (ELiS) Indicator

    Parameters:
    -----------
    gear : int, default=2
        Kaldıraç seviyesi ayarı
        1: Conservative (Muhafazakar)
        2: Standard (Standart)
        3: Average (Ortalama)
        4: Risky (Riskli)
        5: Aggressive (Agresif)

    period : int, default=50
        Hesaplama periyodu
    """

    def __init__(self, gear: int = 2, period: int = 50):
        if gear not in [1, 2, 3, 4, 5]:
            raise ValueError("gear must be between 1 and 5")
        if period < 1:
            raise ValueError("period must be >= 1")

        self.gear = gear
        self.period = period

    def calculate(self, df: pd.DataFrame) -> pd.Series:
        """
        ELiS değerlerini hesapla

        Parameters:
        -----------
        df : pd.DataFrame
            OHLC verisi içeren DataFrame (columns: open, high, low, close, volume)

        Returns:
        --------
        pd.Series
            ELiS değerleri (1-100 arası integer)
        """
        close = df['close'].values
        high = df['high'].values
        low = df['low'].values

        # ATR hesaplama (True Range)
        tr1 = high - low
        tr2 = np.abs(high - np.roll(close, 1))
        tr3 = np.abs(low - np.roll(close, 1))
        tr = np.maximum(tr1, np.maximum(tr2, tr3))

        # ATRe (ATR / Close) - Normalized ATR
        atr = self._rolling_mean(tr, self.period)
        natr = atr / close

        # Standard Deviation / Close
        stdev = self._rolling_std(close, self.period)
        nsd = stdev / close

        # Bollinger Bands
        basis = self._rolling_mean(close, self.period)
        dev = 2 * self._rolling_std(close, self.period)
        upper = basis + dev
        lower = basis - dev

        # Highest/Lowest değerler
        hatr = self._rolling_max(natr, self.period)
        latr = self._rolling_min(natr, self.period)
        hsd = self._rolling_max(nsd, self.period)
        lsd = self._rolling_min(nsd, self.period)

        # WMA (Weighted Moving Average) of nATR
        ma = self._weighted_moving_average(natr, self.period)

        # Yüzdesel hesaplamalar
        perm = 100 * np.abs(natr - ma) / (ma + 1e-10)
        pers = 100 * (nsd - lsd) / (hsd - lsd + 1e-10)
        pera = 100 * (natr - latr) / (hatr - latr + 1e-10)
        perb = 100 * (close - lower) / (upper - lower + 1e-10)

        # Gear'a göre per hesaplama
        if self.gear in [4, 5]:
            per = (perm + pers + pera + perb) / 4
        elif self.gear == 1:
            per = np.minimum(100, (pers + pera + perb) / 2.5)
        else:  # gear 2 veya 3
            per = (pers + pera + perb) / 3

        # EL (Elevation Level)
        el = (100 - per) / (6 - self.gear)

        # ELiS (float array first, then convert valid values to int)
        elis = np.full_like(el, np.nan, dtype=float)

        # İlk period sonrası değerleri hesapla
        valid_mask = np.arange(len(el)) >= self.period
        elis[valid_mask] = np.maximum(1, np.round(el[valid_mask]))

        return pd.Series(elis, index=df.index, name=f'ELiS_{self.gear}_{self.period}')

    def _rolling_mean(self, data: np.ndarray, window: int) -> np.ndarray:
        """Rolling mean hesaplama"""
        result = np.full_like(data, np.nan, dtype=float)
        for i in range(window - 1, len(data)):
            result[i] = np.mean(data[i - window + 1:i + 1])
        return result

    def _rolling_std(self, data: np.ndarray, window: int) -> np.ndarray:
        """Rolling standard deviation hesaplama"""
        result = np.full_like(data, np.nan, dtype=float)
        for i in range(window - 1, len(data)):
            result[i] = np.std(data[i - window + 1:i + 1], ddof=1)
        return result

    def _rolling_max(self, data: np.ndarray, window: int) -> np.ndarray:
        """Rolling maximum hesaplama"""
        result = np.full_like(data, np.nan, dtype=float)
        for i in range(window - 1, len(data)):
            result[i] = np.max(data[i - window + 1:i + 1])
        return result

    def _rolling_min(self, data: np.ndarray, window: int) -> np.ndarray:
        """Rolling minimum hesaplama"""
        result = np.full_like(data, np.nan, dtype=float)
        for i in range(window - 1, len(data)):
            result[i] = np.min(data[i - window + 1:i + 1])
        return result

    def _weighted_moving_average(self, data: np.ndarray, window: int) -> np.ndarray:
        """Weighted Moving Average (WMA) hesaplama"""
        weights = np.arange(1, window + 1)
        result = np.full_like(data, np.nan, dtype=float)

        for i in range(window - 1, len(data)):
            values = data[i - window + 1:i + 1]
            result[i] = np.sum(weights * values) / np.sum(weights)

        return result

    def get_volatility_level(self, elis_value: int) -> str:
        """
        ELiS değerine göre volatilite seviyesini döndür

        Returns:
        --------
        str: 'LOW', 'MEDIUM', 'HIGH', 'EXTREME'
        """
        if pd.isna(elis_value):
            return 'UNKNOWN'
        elif elis_value <= 5:
            return 'LOW'
        elif elis_value <= 15:
            return 'MEDIUM'
        elif elis_value <= 25:
            return 'HIGH'
        else:
            return 'EXTREME'


def calculate_elis(df: pd.DataFrame, gear: int = 2, period: int = 50) -> pd.Series:
    """
    Convenience function to calculate ELiS

    Parameters:
    -----------
    df : pd.DataFrame
        OHLC data
    gear : int, default=2
        Leverage level (1-5)
    period : int, default=50
        Calculation period

    Returns:
    --------
    pd.Series
        ELiS values
    """
    indicator = ELiS(gear=gear, period=period)
    return indicator.calculate(df)
