"""
Layer 3: Strategy Execution
Seçilen takımdaki stratejileri çalıştırır ve ağırlıklı sinyal üretir

Sinyal üretme mantığı:
- Her takımdaki stratejiler kendi ağırlıklarına göre sinyal üretir
- BUY/SELL skorları toplanır
- Konsensüs eşiği (%60) geçilirse sinyal üretilir
- Aksi halde HOLD sinyali
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Literal, Optional
from dataclasses import dataclass
from enum import Enum
import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from .layer2_team_selector import TeamType, TeamSelection
from indicators import (
    # TEAM_TREND
    alphatrend, supertrend, mavilimw, mavilimw_signal, pmax,
    tillson_t3, t3_signal, tema, tema_signal, half_trend, follow_line_signal,
    # TEAM_RANGE
    bollinger_b, bollinger_b_signal, kdj, kdj_signal,
    demarker, demarker_signal, wave_trend, wave_trend_signal,
    laguerre_rsi, laguerre_rsi_signal, center_of_gravity, center_of_gravity_signal,
    rsi,
    # TEAM_BREAKOUT
    squeeze_momentum, squeeze_signal,
    bollinger_bandwidth, bollinger_bandwidth_advanced,
    keltner_channels, keltner_channels_signal,
    darvas_box, darvas_box_signal,
    twin_range_filter, twin_range_filter_signal,
    waddah_attar_explosion, waddah_attar_signal,
    oto_trend_simple, oto_trend_signal,
    # TEAM_REVERSAL
    williams_vix_fix,
    rsi_divergence, rsi_divergence_signal,
    macd_divergence, macd_divergence_signal,
    coppock_curve, coppock_signal,
    td_sequential, td_sequential_signal,
    find_isolated_peaks, isolated_peaks_signal,
    normalized_qqe, normalized_qqe_signal,
    # TEAM_MOMENTUM
    vwmacd, vwmacd_signal,
    awesome_oscillator, awesome_oscillator_signal,
    accelerator_oscillator, accelerator_oscillator_signal,
    true_strength_index, tsi_signal,
    rocx, rocx_signal,
    know_sure_thing, kst_signal,
    relative_vigor_index, rvi_signal,
    trend_continuation_factor, tcf_signal,
    # TEAM_SCALP
    scalping_line, scalping_line_signal,
    super_smooth_macd, super_smooth_macd_signal,
    fisher_transform, fisher_transform_signal,
    inverse_fisher_rsi, inverse_fisher_rsi_signal,
    trend_magic, trend_magic_signal,
    vostro, vostro_signal,
    ppo, ppo_signal,
    # TEAM_HYBRID
    ucs, ucs_signal, ucs_trend_signal,
    reversal_points, reversal_points_signal,
    qqe, qqe_signal_generate, qqe_zero_cross_signal,
    rvi, rvi_signal_generate, rvi_midline_cross,
    williams_vix_fix, coppock_curve, coppock_signal,
    # TEAM_STOPLOSS
    most, most_signal,
    chandelier_exit, chandelier_exit_signal,
    chande_kroll_stop, chande_kroll_stop_signal,
    parabolic_sar, parabolic_sar_signal,
    atr_trailing_stop, atr_trailing_stop_signal,
    volatility_stop, volatility_stop_signal,
    supertrend
)


SignalType = Literal['BUY', 'SELL', 'HOLD']


@dataclass
class StrategySignal:
    """Tek bir strateji sinyali"""
    strategy_name: str
    signal: Literal[1, -1, 0]  # 1: BUY, -1: SELL, 0: NEUTRAL
    confidence: float  # 0.0 - 1.0
    weight: float  # Strateji ağırlığı


@dataclass
class TeamSignal:
    """Bir takımın toplam sinyali"""
    team_type: TeamType
    buy_score: float
    sell_score: float
    signal: SignalType
    confidence: float
    strategy_signals: List[StrategySignal]

    def __repr__(self):
        return (f"TeamSignal({self.team_type.value})\n"
                f"  Signal: {self.signal} (confidence={self.confidence:.2%})\n"
                f"  Buy: {self.buy_score:.2%}, Sell: {self.sell_score:.2%}")


@dataclass
class ExecutionResult:
    """Layer 3 çıktısı - nihai sinyal"""
    final_signal: SignalType
    confidence: float
    buy_score: float
    sell_score: float
    team_signals: Dict[TeamType, TeamSignal]
    active_teams: List[TeamType]

    def __repr__(self):
        teams_str = ", ".join([t.value for t in self.active_teams])
        return (f"ExecutionResult\n"
                f"  SIGNAL: {self.final_signal} (confidence={self.confidence:.2%})\n"
                f"  Buy: {self.buy_score:.2%}, Sell: {self.sell_score:.2%}\n"
                f"  Active Teams: {teams_str}")


class Layer3_StrategyExecution:
    """
    Layer 3: Strategy Execution

    Seçilen takımların stratejilerini çalıştırır ve ağırlıklı oylama ile
    nihai trading sinyali üretir.
    """

    # Takım stratejileri ve ağırlıkları (bot_architecture.md'den)
    TEAM_STRATEGIES = {
        TeamType.TREND: {
            'AlphaTrend': 0.20,
            'SuperTrend': 0.15,
            'MavilimW': 0.15,
            'PMax': 0.15,
            'Tillson_T3': 0.10,
            'TEMA': 0.10,
            'HalfTrend': 0.10,
            'FollowLine': 0.05
        },
        TeamType.RANGE: {
            'Bollinger_B': 0.20,
            'RSI': 0.20,
            'Stochastic_KDJ': 0.15,
            'DeMarker': 0.15,
            'WaveTrend': 0.15,
            'Laguerre_RSI': 0.10,
            'CenterOfGravity': 0.05
        },
        TeamType.BREAKOUT: {
            'Squeeze_Momentum': 0.25,
            'Bollinger_BandWidth': 0.20,
            'Keltner_Channels': 0.15,
            'Darvas_Box': 0.15,
            'Twin_Range_Filter': 0.10,
            'Waddah_Attar': 0.10,
            'OTO_TREND': 0.05
        },
        TeamType.SCALP: {
            'Scalping_Line': 0.20,
            'MACD_Smoothed': 0.15,
            'Fisher_Transform': 0.15,
            'Inverse_Fisher_RSI': 0.15,
            'Trend_Magic': 0.15,
            'VOSTRO': 0.10,
            'PPO': 0.10
        },
        TeamType.REVERSAL: {
            'Williams_Vix_Fix': 0.20,
            'Izole_Dip_Tepe': 0.20,
            'TD_Sequential': 0.15,
            'RSI_Divergence': 0.15,
            'MACD_Divergence': 0.10,
            'Coppock_Curve': 0.10,
            'Normalized_QQE': 0.10
        },
        TeamType.MOMENTUM: {
            'VWMACD': 0.20,
            'Awesome_Oscillator': 0.15,
            'Accelerator_Oscillator': 0.15,
            'True_Strength_Index': 0.15,
            'ROCx': 0.10,
            'Know_Sure_Thing': 0.10,
            'Relative_Vigor_Index': 0.10,
            'Trend_Continuation_Factor': 0.05
        },
        TeamType.HYBRID: {
            'UCS': 0.20,
            'Reversal_Points': 0.20,
            'QQE': 0.20,
            'RVI': 0.15,
            'Coppock_Curve': 0.15,
            'Williams_Vix_Fix': 0.10
        },
        TeamType.STOPLOSS: {
            'MOST': 0.20,
            'Chandelier_Exit': 0.18,
            'Chande_Kroll_Stop': 0.16,
            'Parabolic_SAR': 0.16,
            'ATR_Trailing_Stop': 0.12,
            'Volatility_Stop': 0.10,
            'SuperTrend': 0.08
        }
    }

    def __init__(self, consensus_threshold: float = 0.60):
        """
        Parameters:
        -----------
        consensus_threshold : float
            Sinyal için gereken minimum konsensüs oranı (0.0-1.0)
            Varsayılan: 0.60 (%60)
        """
        self.consensus_threshold = consensus_threshold

    def execute(
        self,
        team_selection: TeamSelection,
        df: pd.DataFrame,
        team_weights: Dict[TeamType, float]
    ) -> ExecutionResult:
        """
        Stratejileri çalıştır ve nihai sinyal üret

        Parameters:
        -----------
        team_selection : TeamSelection
            Layer 2'den gelen takım seçimi
        df : pd.DataFrame
            OHLC verisi
        team_weights : Dict[TeamType, float]
            Takım ağırlıkları

        Returns:
        --------
        ExecutionResult
            Nihai trading sinyali ve detaylar
        """
        all_teams = team_selection.primary_teams + team_selection.secondary_teams
        team_signals = {}

        # Her takım için sinyal üret
        for team in all_teams:
            team_signal = self._execute_team(team, df)
            team_signals[team] = team_signal

        # Takım ağırlıklarına göre toplam skor hesapla
        total_buy_score = 0.0
        total_sell_score = 0.0

        for team, weight in team_weights.items():
            if team in team_signals:
                signal = team_signals[team]
                total_buy_score += signal.buy_score * weight
                total_sell_score += signal.sell_score * weight

        # Nihai sinyal belirleme
        if total_buy_score >= self.consensus_threshold:
            final_signal = 'BUY'
            confidence = total_buy_score
        elif total_sell_score >= self.consensus_threshold:
            final_signal = 'SELL'
            confidence = total_sell_score
        else:
            final_signal = 'HOLD'
            confidence = max(total_buy_score, total_sell_score)

        return ExecutionResult(
            final_signal=final_signal,
            confidence=confidence,
            buy_score=total_buy_score,
            sell_score=total_sell_score,
            team_signals=team_signals,
            active_teams=all_teams
        )

    def _execute_team(self, team_type: TeamType, df: pd.DataFrame) -> TeamSignal:
        """
        Bir takımın stratejilerini çalıştır

        Parameters:
        -----------
        team_type : TeamType
            Çalıştırılacak takım
        df : pd.DataFrame
            OHLC verisi

        Returns:
        --------
        TeamSignal
            Takım sinyali
        """
        strategies = self.TEAM_STRATEGIES.get(team_type, {})
        strategy_signals = []

        buy_score = 0.0
        sell_score = 0.0

        # Her strateji için sinyal üret
        for strategy_name, weight in strategies.items():
            # Gerçek implementasyonlar
            if team_type == TeamType.TREND:
                signal_value, confidence = self._execute_trend_strategy(
                    strategy_name, df
                )
            elif team_type == TeamType.RANGE:
                signal_value, confidence = self._execute_range_strategy(
                    strategy_name, df
                )
            elif team_type == TeamType.BREAKOUT:
                signal_value, confidence = self._execute_breakout_strategy(
                    strategy_name, df
                )
            elif team_type == TeamType.REVERSAL:
                signal_value, confidence = self._execute_reversal_strategy(
                    strategy_name, df
                )
            elif team_type == TeamType.MOMENTUM:
                signal_value, confidence = self._execute_momentum_strategy(
                    strategy_name, df
                )
            elif team_type == TeamType.SCALP:
                signal_value, confidence = self._execute_scalp_strategy(
                    strategy_name, df
                )
            elif team_type == TeamType.HYBRID:
                signal_value, confidence = self._execute_hybrid_strategy(
                    strategy_name, df
                )
            elif team_type == TeamType.STOPLOSS:
                signal_value, confidence = self._execute_stoploss_strategy(
                    strategy_name, df
                )
            else:
                # Diğer takımlar için mock (TODO: implementasyon)
                signal_value, confidence = self._mock_strategy_signal(
                    strategy_name, df
                )

            strategy_signal = StrategySignal(
                strategy_name=strategy_name,
                signal=signal_value,
                confidence=confidence,
                weight=weight
            )
            strategy_signals.append(strategy_signal)

            # Skor hesaplama
            if signal_value == 1:  # BUY
                buy_score += weight * confidence
            elif signal_value == -1:  # SELL
                sell_score += weight * confidence

        # Takım sinyali belirleme
        if buy_score >= self.consensus_threshold:
            team_signal = 'BUY'
            team_confidence = buy_score
        elif sell_score >= self.consensus_threshold:
            team_signal = 'SELL'
            team_confidence = sell_score
        else:
            team_signal = 'HOLD'
            team_confidence = max(buy_score, sell_score)

        return TeamSignal(
            team_type=team_type,
            buy_score=buy_score,
            sell_score=sell_score,
            signal=team_signal,
            confidence=team_confidence,
            strategy_signals=strategy_signals
        )

    def _execute_trend_strategy(
        self,
        strategy_name: str,
        df: pd.DataFrame
    ) -> tuple[int, float]:
        """
        TEAM_TREND stratejilerini çalıştır

        Returns:
        --------
        tuple[int, float]
            (signal, confidence) - signal: 1=BUY, -1=SELL, 0=NEUTRAL
        """
        high = df['high']
        low = df['low']
        close = df['close']
        volume = df['volume'] if 'volume' in df.columns else pd.Series(0, index=df.index)

        try:
            if strategy_name == 'AlphaTrend':
                _, direction, signal = alphatrend(high, low, close, volume)
                return int(signal.iloc[-1]), 0.8

            elif strategy_name == 'SuperTrend':
                _, direction, signal = supertrend(high, low, close)
                return int(signal.iloc[-1]), 0.75

            elif strategy_name == 'MavilimW':
                mav = mavilimw(close)
                signal = mavilimw_signal(close, mav)
                return int(signal.iloc[-1]), 0.75

            elif strategy_name == 'PMax':
                _, direction, signal = pmax(high, low, close)
                return int(signal.iloc[-1]), 0.75

            elif strategy_name == 'Tillson_T3':
                t3 = tillson_t3(close)
                signal = t3_signal(close, t3)
                return int(signal.iloc[-1]), 0.7

            elif strategy_name == 'TEMA':
                tema_val = tema(close)
                signal = tema_signal(close, tema_val)
                return int(signal.iloc[-1]), 0.7

            elif strategy_name == 'HalfTrend':
                _, direction, signal = half_trend(high, low, close)
                return int(signal.iloc[-1]), 0.7

            elif strategy_name == 'FollowLine':
                from indicators import follow_line
                fl, direction = follow_line(high, low, close)
                signal = follow_line_signal(close, fl, direction)
                return int(signal.iloc[-1]), 0.65

            else:
                # Fallback to mock for unknown strategies
                return self._mock_strategy_signal(strategy_name, df)

        except Exception as e:
            # On error, return neutral signal
            print(f"Warning: Error in {strategy_name}: {e}")
            return 0, 0.5

    def _execute_range_strategy(
        self,
        strategy_name: str,
        df: pd.DataFrame
    ) -> tuple[int, float]:
        """
        TEAM_RANGE stratejilerini çalıştır

        Returns:
        --------
        tuple[int, float]
            (signal, confidence) - signal: 1=BUY, -1=SELL, 0=NEUTRAL
        """
        high = df['high']
        low = df['low']
        close = df['close']

        try:
            if strategy_name == 'Bollinger_B':
                percent_b, _, _, _ = bollinger_b(close)
                signal = bollinger_b_signal(percent_b)
                return int(signal.iloc[-1]), 0.80

            elif strategy_name == 'RSI':
                from indicators import rsi as calc_rsi
                rsi_val = calc_rsi(close)
                # RSI signal generation
                signal = 0
                if len(rsi_val) > 1:
                    if rsi_val.iloc[-1] > 30 and rsi_val.iloc[-2] <= 30:
                        signal = 1  # Oversold bounce
                    elif rsi_val.iloc[-1] < 70 and rsi_val.iloc[-2] >= 70:
                        signal = -1  # Overbought reversal
                return signal, 0.75

            elif strategy_name == 'Stochastic_KDJ':
                k, d, j = kdj(high, low, close)
                signal = kdj_signal(k, d, j)
                return int(signal.iloc[-1]), 0.75

            elif strategy_name == 'DeMarker':
                dm = demarker(high, low)
                signal = demarker_signal(dm)
                return int(signal.iloc[-1]), 0.70

            elif strategy_name == 'WaveTrend':
                wt1, wt2 = wave_trend(high, low, close)
                signal = wave_trend_signal(wt1, wt2)
                return int(signal.iloc[-1]), 0.75

            elif strategy_name == 'Laguerre_RSI':
                lrsi = laguerre_rsi(close)
                signal = laguerre_rsi_signal(lrsi)
                return int(signal.iloc[-1]), 0.70

            elif strategy_name == 'CenterOfGravity':
                cog = center_of_gravity(close)
                signal = center_of_gravity_signal(cog)
                return int(signal.iloc[-1]), 0.65

            else:
                # Fallback to mock for unknown strategies
                return self._mock_strategy_signal(strategy_name, df)

        except Exception as e:
            # On error, return neutral signal
            print(f"Warning: Error in {strategy_name}: {e}")
            return 0, 0.5

    def _execute_breakout_strategy(
        self,
        strategy_name: str,
        df: pd.DataFrame
    ) -> tuple[int, float]:
        """
        TEAM_BREAKOUT stratejilerini çalıştır

        Returns:
        --------
        tuple[int, float]
            (signal, confidence) - signal: 1=BUY, -1=SELL, 0=NEUTRAL
        """
        high = df['high']
        low = df['low']
        close = df['close']

        try:
            if strategy_name == 'Squeeze_Momentum':
                momentum, squeeze_status = squeeze_momentum(high, low, close)
                signal = squeeze_signal(momentum, squeeze_status)
                return int(signal.iloc[-1]), 0.85

            elif strategy_name == 'Bollinger_BandWidth':
                bandwidth, squeeze_zone, signal = bollinger_bandwidth_advanced(close)
                return int(signal.iloc[-1]), 0.75

            elif strategy_name == 'Keltner_Channels':
                kc_upper, kc_mid, kc_lower = keltner_channels(high, low, close)
                signal = keltner_channels_signal(close, kc_upper, kc_mid, kc_lower)
                return int(signal.iloc[-1]), 0.75

            elif strategy_name == 'Darvas_Box':
                box_top, box_bottom, _ = darvas_box(high, low, close)
                signal = darvas_box_signal(close, box_top, box_bottom)
                return int(signal.iloc[-1]), 0.70

            elif strategy_name == 'Twin_Range_Filter':
                _, _, trend = twin_range_filter(close, high, low)
                signal = twin_range_filter_signal(trend)
                return int(signal.iloc[-1]), 0.70

            elif strategy_name == 'Waddah_Attar':
                trend_up, trend_down, dead_zone = waddah_attar_explosion(close)
                signal = waddah_attar_signal(trend_up, trend_down, dead_zone)
                return int(signal.iloc[-1]), 0.75

            elif strategy_name == 'OTO_TREND':
                trend_line, direction = oto_trend_simple(close)
                signal = oto_trend_signal(close, trend_line, direction)
                return int(signal.iloc[-1]), 0.65

            else:
                # Fallback to mock for unknown strategies
                return self._mock_strategy_signal(strategy_name, df)

        except Exception as e:
            # On error, return neutral signal
            print(f"Warning: Error in {strategy_name}: {e}")
            return 0, 0.5

    def _execute_reversal_strategy(
        self,
        strategy_name: str,
        df: pd.DataFrame
    ) -> tuple[int, float]:
        """
        TEAM_REVERSAL stratejilerini çalıştır

        Returns:
        --------
        tuple[int, float]
            (signal, confidence) - signal: 1=BUY, -1=SELL, 0=NEUTRAL
        """
        high = df['high']
        low = df['low']
        close = df['close']

        try:
            if strategy_name == 'Williams_Vix_Fix':
                vix_fix, wvf_signal = williams_vix_fix(close)
                # BUY when Vix Fix signal is active (market bottom signal)
                return int(wvf_signal.iloc[-1]), 0.80

            elif strategy_name == 'RSI_Divergence':
                rsi_val, bullish_div, bearish_div = rsi_divergence(high, low, close)
                signal = rsi_divergence_signal(bullish_div, bearish_div)
                return int(signal.iloc[-1]), 0.80

            elif strategy_name == 'MACD_Divergence':
                macd_line, signal_line, histogram, bullish_div, bearish_div = macd_divergence(high, low, close)
                signal = macd_divergence_signal(bullish_div, bearish_div, histogram)
                return int(signal.iloc[-1]), 0.75

            elif strategy_name == 'Coppock_Curve':
                coppock = coppock_curve(close)
                signal = coppock_signal(coppock)
                return int(signal.iloc[-1]), 0.70

            elif strategy_name == 'TD_Sequential':
                buy_setup, sell_setup, buy_countdown, sell_countdown = td_sequential(high, low, close)
                signal = td_sequential_signal(buy_setup, sell_setup, buy_countdown, sell_countdown)
                return int(signal.iloc[-1]), 0.75

            elif strategy_name == 'Izole_Dip_Tepe':
                peaks, troughs = find_isolated_peaks(high, low)
                signal = isolated_peaks_signal(peaks, troughs)
                return int(signal.iloc[-1]), 0.70

            elif strategy_name == 'Normalized_QQE':
                qqe, qqe_line, trend, signal_line = normalized_qqe(close)
                signal = normalized_qqe_signal(qqe, trend)
                return int(signal.iloc[-1]), 0.75

            else:
                # Fallback to mock for unknown strategies
                return self._mock_strategy_signal(strategy_name, df)

        except Exception as e:
            # On error, return neutral signal
            print(f"Warning: Error in {strategy_name}: {e}")
            return 0, 0.5

    def _execute_momentum_strategy(
        self,
        strategy_name: str,
        df: pd.DataFrame
    ) -> tuple[int, float]:
        """
        TEAM_MOMENTUM stratejilerini çalıştır

        Returns:
        --------
        tuple[int, float]
            (signal, confidence) - signal: 1=BUY, -1=SELL, 0=NEUTRAL
        """
        open_price = df['open']
        high = df['high']
        low = df['low']
        close = df['close']
        volume = df['volume']

        try:
            if strategy_name == 'VWMACD':
                vwmacd_line, signal_line, histogram = vwmacd(close, volume)
                signal = vwmacd_signal(vwmacd_line, signal_line, histogram)
                return int(signal.iloc[-1]), 0.80

            elif strategy_name == 'Awesome_Oscillator':
                ao = awesome_oscillator(high, low)
                signal = awesome_oscillator_signal(ao)
                return int(signal.iloc[-1]), 0.75

            elif strategy_name == 'Accelerator_Oscillator':
                ac, ao = accelerator_oscillator(high, low)
                signal = accelerator_oscillator_signal(ac)
                return int(signal.iloc[-1]), 0.75

            elif strategy_name == 'True_Strength_Index':
                tsi, signal_line = true_strength_index(close)
                signal = tsi_signal(tsi, signal_line)
                return int(signal.iloc[-1]), 0.75

            elif strategy_name == 'ROCx':
                roc_short, roc_medium, roc_long, roc_composite = rocx(close)
                signal = rocx_signal(roc_composite)
                return int(signal.iloc[-1]), 0.70

            elif strategy_name == 'Know_Sure_Thing':
                kst, signal_line = know_sure_thing(close)
                signal = kst_signal(kst, signal_line)
                return int(signal.iloc[-1]), 0.75

            elif strategy_name == 'Relative_Vigor_Index':
                rvi, signal_line = relative_vigor_index(open_price, high, low, close)
                signal = rvi_signal(rvi, signal_line)
                return int(signal.iloc[-1]), 0.70

            elif strategy_name == 'Trend_Continuation_Factor':
                tcf, tcf_smooth = trend_continuation_factor(close)
                signal = tcf_signal(tcf)
                return int(signal.iloc[-1]), 0.70

            else:
                # Fallback to mock for unknown strategies
                return self._mock_strategy_signal(strategy_name, df)

        except Exception as e:
            # On error, return neutral signal
            print(f"Warning: Error in {strategy_name}: {e}")
            return 0, 0.5

    def _execute_scalp_strategy(
        self,
        strategy_name: str,
        df: pd.DataFrame
    ) -> tuple[int, float]:
        """
        TEAM_SCALP stratejilerini çalıştır

        Returns:
        --------
        tuple[int, float]
            (signal, confidence) - signal: 1=BUY, -1=SELL, 0=NEUTRAL
        """
        high = df['high']
        low = df['low']
        close = df['close']
        volume = df['volume']

        try:
            if strategy_name == 'Scalping_Line':
                line = scalping_line(close)
                signal = scalping_line_signal(close, line)
                return int(signal.iloc[-1]), 0.75

            elif strategy_name == 'Super_Smooth_MACD':
                macd_line, signal_line, histogram = super_smooth_macd(close)
                signal = super_smooth_macd_signal(macd_line, signal_line, histogram)
                return int(signal.iloc[-1]), 0.80

            elif strategy_name == 'Fisher_Transform':
                fisher, trigger = fisher_transform(high, low)
                signal = fisher_transform_signal(fisher, trigger)
                return int(signal.iloc[-1]), 0.80

            elif strategy_name == 'Inverse_Fisher_RSI':
                if_rsi, _ = inverse_fisher_rsi(close)
                signal = inverse_fisher_rsi_signal(if_rsi)
                return int(signal.iloc[-1]), 0.75

            elif strategy_name == 'Trend_Magic':
                trend_line, trend = trend_magic(high, low, close)
                signal = trend_magic_signal(trend)
                return int(signal.iloc[-1]), 0.75

            elif strategy_name == 'VOSTRO':
                vostro_line, signal_line, histogram = vostro(close, volume)
                signal = vostro_signal(vostro_line, signal_line)
                return int(signal.iloc[-1]), 0.70

            elif strategy_name == 'PPO':
                ppo_line, signal_line, histogram = ppo(close)
                signal = ppo_signal(ppo_line, signal_line)
                return int(signal.iloc[-1]), 0.70

            else:
                # Fallback to mock for unknown strategies
                return self._mock_strategy_signal(strategy_name, df)

        except Exception as e:
            # On error, return neutral signal
            print(f"Warning: Error in {strategy_name}: {e}")
            return 0, 0.5

    def _execute_hybrid_strategy(
        self,
        strategy_name: str,
        df: pd.DataFrame
    ) -> tuple[int, float]:
        """
        TEAM_HYBRID stratejilerini çalıştır

        Hybrid takım çok amaçlı stratejiler içerir:
        - Trend + Range kombinasyonları
        - Reversal + Breakout sinyalleri
        - Adaptif indikatörler

        Returns:
        --------
        tuple[int, float]
            (signal, confidence) - signal: 1=BUY, -1=SELL, 0=NEUTRAL
        """
        high = df['high']
        low = df['low']
        close = df['close']
        volume = df['volume']

        try:
            if strategy_name == 'UCS':
                # Universal Channel System
                upper, middle, lower = ucs(high, low, close, length=20, multiplier=2.0)
                # Combine range and trend signals
                range_signal = ucs_signal(close, upper, middle, lower)
                trend_signal = ucs_trend_signal(close, middle)
                # Weighted combination: 60% range, 40% trend
                if range_signal.iloc[-1] == 1 or trend_signal.iloc[-1] == 1:
                    return 1, 0.80
                elif range_signal.iloc[-1] == -1 or trend_signal.iloc[-1] == -1:
                    return -1, 0.80
                else:
                    return 0, 0.50

            elif strategy_name == 'Reversal_Points':
                # Multi-method reversal detection
                bullish_rev, bearish_rev = reversal_points(high, low, close)
                signal = reversal_points_signal(bullish_rev, bearish_rev, confirmation_bars=2)
                return int(signal.iloc[-1]), 0.80

            elif strategy_name == 'QQE':
                # Quantitative Qualitative Estimation
                qqe_line, qqe_signal_line, fast_qqe = qqe(close, rsi_period=14, smoothing=5)
                signal = qqe_signal_generate(qqe_line, qqe_signal_line, fast_qqe, threshold=10.0)
                return int(signal.iloc[-1]), 0.80

            elif strategy_name == 'RVI':
                # Relative Volatility Index
                rvi_value, rvi_signal_line = rvi(close, period=10)
                signal = rvi_signal_generate(rvi_value, rvi_signal_line,
                                            overbought=70.0, oversold=30.0)
                return int(signal.iloc[-1]), 0.75

            elif strategy_name == 'Coppock_Curve':
                # Long-term reversal indicator (already exists from TEAM_REVERSAL)
                coppock = coppock_curve(close)
                signal = coppock_signal(coppock)
                return int(signal.iloc[-1]), 0.75

            elif strategy_name == 'Williams_Vix_Fix':
                # Market bottom detection (already exists from TEAM_REVERSAL)
                vix_fix = williams_vix_fix(high, low, close)
                # Generate signal: high VIX Fix = bullish reversal opportunity
                threshold = vix_fix.rolling(60).quantile(0.85)
                signal_series = pd.Series(0, index=close.index)
                signal_series[vix_fix > threshold] = 1
                return int(signal_series.iloc[-1]), 0.70

            else:
                # Fallback to mock for unknown strategies
                return self._mock_strategy_signal(strategy_name, df)

        except Exception as e:
            # On error, return neutral signal
            print(f"Warning: Error in {strategy_name}: {e}")
            return 0, 0.5

    def _execute_stoploss_strategy(
        self,
        strategy_name: str,
        df: pd.DataFrame
    ) -> tuple[int, float]:
        """
        TEAM_STOPLOSS stratejilerini çalıştır

        StopLoss takımı risk yönetimi indikatörleri içerir:
        - Trailing stop loss sistemleri
        - Volatility-based stop placement
        - Trend-following stops

        Returns:
        --------
        tuple[int, float]
            (signal, confidence) - signal: 1=BUY, -1=SELL, 0=NEUTRAL
        """
        high = df['high']
        low = df['low']
        close = df['close']

        try:
            if strategy_name == 'MOST':
                # Moving Stop Loss (Anıl Özekşi / Kıvanç)
                most_line, trend = most(high, low, close, period=10, multiplier=2.5)
                signal = most_signal(close, most_line, trend)
                return int(signal.iloc[-1]), 0.80

            elif strategy_name == 'Chandelier_Exit':
                # Charles Le Beau's Chandelier Exit
                long_stop, short_stop, trend = chandelier_exit(
                    high, low, close, period=22, multiplier=3.0
                )
                signal = chandelier_exit_signal(close, long_stop, short_stop, trend)
                return int(signal.iloc[-1]), 0.80

            elif strategy_name == 'Chande_Kroll_Stop':
                # Tushar Chande & Stanley Kroll Stop
                long_stop, short_stop, trend = chande_kroll_stop(
                    high, low, close, period=10, atr_period=10, multiplier=1.0
                )
                signal = chande_kroll_stop_signal(close, long_stop, short_stop, trend)
                return int(signal.iloc[-1]), 0.75

            elif strategy_name == 'Parabolic_SAR':
                # J. Welles Wilder's Parabolic SAR
                sar, trend = parabolic_sar(high, low, close,
                                          af_start=0.02, af_increment=0.02, af_max=0.20)
                signal = parabolic_sar_signal(close, sar, trend)
                return int(signal.iloc[-1]), 0.75

            elif strategy_name == 'ATR_Trailing_Stop':
                # Simple ATR trailing stop
                stop, trend = atr_trailing_stop(high, low, close, period=14, multiplier=3.0)
                signal = atr_trailing_stop_signal(close, stop, trend)
                return int(signal.iloc[-1]), 0.70

            elif strategy_name == 'Volatility_Stop':
                # Volatility-based trailing stop
                vstop, trend = volatility_stop(high, low, close, period=20, multiplier=2.0)
                signal = volatility_stop_signal(close, vstop, trend)
                return int(signal.iloc[-1]), 0.70

            elif strategy_name == 'SuperTrend':
                # SuperTrend (already exists from TEAM_TREND)
                st_line, direction = supertrend(high, low, close, period=10, multiplier=3.0)
                # Convert direction to signal: 1 (up) or -1 (down)
                signal_series = pd.Series(0, index=close.index)
                # BUY when trend changes to up
                signal_series[(direction == 1) & (direction.shift(1) == -1)] = 1
                # SELL when trend changes to down
                signal_series[(direction == -1) & (direction.shift(1) == 1)] = -1
                return int(signal_series.iloc[-1]), 0.75

            else:
                # Fallback to mock for unknown strategies
                return self._mock_strategy_signal(strategy_name, df)

        except Exception as e:
            # On error, return neutral signal
            print(f"Warning: Error in {strategy_name}: {e}")
            return 0, 0.5

    def _mock_strategy_signal(
        self,
        strategy_name: str,
        df: pd.DataFrame
    ) -> tuple[int, float]:
        """
        Mock strateji sinyali (geçici)

        TODO: Gerçek strateji implementasyonları eklendiğinde kaldırılacak

        Returns:
        --------
        tuple[int, float]
            (signal, confidence) - signal: 1=BUY, -1=SELL, 0=NEUTRAL
        """
        # Basit trend-following mock
        close = df['close'].values
        if len(close) < 20:
            return 0, 0.5

        sma_short = np.mean(close[-10:])
        sma_long = np.mean(close[-20:])

        if sma_short > sma_long * 1.02:
            return 1, 0.7  # BUY
        elif sma_short < sma_long * 0.98:
            return -1, 0.7  # SELL
        else:
            return 0, 0.5  # NEUTRAL
