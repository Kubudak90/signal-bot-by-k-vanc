"""
Trading Bot Indicators Package
Kıvanç Özbilgiç Indicators
"""

# Base utilities
from .kivanc_base import (
    true_range, rma, ema, sma, wma, hma, vwma, atr, rsi, mfi,
    stochastic, crossover, crossunder
)

# Volatility
from .elis import ELiS, calculate_elis

# Trend indicators
from .supertrend import supertrend
from .alphatrend import alphatrend
from .mavilimw import mavilimw, mavilimw_signal
from .pmax import pmax
from .tillson_t3 import tillson_t3, t3_signal, t3_trend
from .tema import tema, dema, tema_signal, tema_trend, tema_crossover_signal
from .half_trend import half_trend, half_trend_with_channels
from .follow_line import follow_line, follow_line_signal, follow_line_advanced

# Range indicators
from .bollinger_b import bollinger_b, bollinger_b_signal, bollinger_b_advanced
from .kdj import kdj, kdj_signal, kdj_advanced
from .demarker import demarker, demarker_signal, demarker_advanced
from .wave_trend import wave_trend, wave_trend_signal, wave_trend_advanced
from .laguerre_rsi import laguerre_rsi, laguerre_rsi_signal, laguerre_rsi_advanced
from .center_of_gravity import center_of_gravity, center_of_gravity_signal, center_of_gravity_advanced

# Breakout indicators
from .squeeze_momentum import squeeze_momentum, squeeze_signal
from .bollinger_bandwidth import bollinger_bandwidth, bollinger_bandwidth_signal, bollinger_bandwidth_advanced
from .keltner_channels import keltner_channels, keltner_channels_signal, keltner_channels_advanced
from .darvas_box import darvas_box, darvas_box_signal, darvas_box_advanced
from .twin_range_filter import twin_range_filter, twin_range_filter_signal, twin_range_filter_advanced
from .waddah_attar import waddah_attar_explosion, waddah_attar_signal, waddah_attar_advanced
from .oto_trend import oto_trend, oto_trend_simple, oto_trend_signal

# Reversal indicators
from .williams_vix_fix import williams_vix_fix, williams_vix_fix_advanced
from .rsi_divergence import rsi_divergence, rsi_divergence_signal, rsi_divergence_strength
from .macd_divergence import macd_divergence, macd_divergence_signal, macd_divergence_advanced
from .coppock_curve import coppock_curve, coppock_signal, coppock_advanced
from .td_sequential import td_sequential, td_sequential_signal, td_sequential_early_signal, td_sequential_advanced
from .isolated_peaks import find_isolated_peaks, isolated_peaks_signal, isolated_peaks_strength, isolated_peaks_advanced
from .normalized_qqe import normalized_qqe, normalized_qqe_signal, normalized_qqe_fast_signal, normalized_qqe_advanced

# Momentum indicators
from .vwmacd import vwmacd, vwmacd_signal, vwmacd_advanced
from .awesome_oscillator import awesome_oscillator, awesome_oscillator_signal, awesome_oscillator_advanced
from .accelerator_oscillator import accelerator_oscillator, accelerator_oscillator_signal, accelerator_oscillator_advanced
from .true_strength_index import true_strength_index, tsi_signal, tsi_advanced
from .rocx import rocx, rocx_signal, rocx_advanced
from .know_sure_thing import know_sure_thing, kst_signal, kst_advanced
from .relative_vigor_index import relative_vigor_index, rvi_signal, rvi_advanced
from .trend_continuation_factor import trend_continuation_factor, tcf_signal, tcf_advanced

# Scalp indicators
from .scalping_line import scalping_line, scalping_line_signal, scalping_line_with_trend
from .super_smooth_macd import super_smooth_macd, super_smooth_macd_signal, super_smooth_macd_advanced
from .fisher_transform import fisher_transform, fisher_transform_signal, fisher_transform_advanced
from .inverse_fisher_rsi import inverse_fisher_rsi, inverse_fisher_rsi_signal, inverse_fisher_rsi_advanced
from .trend_magic import trend_magic, trend_magic_signal, trend_magic_advanced
from .vostro import vostro, vostro_signal, vostro_advanced
from .ppo import ppo, ppo_signal, ppo_advanced

# Hybrid indicators
from .ucs import ucs, ucs_signal, ucs_trend_signal, ucs_advanced
from .reversal_points import reversal_points, reversal_points_signal, reversal_points_advanced
from .qqe import qqe, qqe_signal_generate, qqe_zero_cross_signal, qqe_advanced
from .rvi import rvi, rvi_signal_generate, rvi_midline_cross, rvi_advanced

# StopLoss indicators
from .most import most, most_signal, most_stop_loss, most_advanced
from .chandelier_exit import chandelier_exit, chandelier_exit_signal, chandelier_exit_advanced
from .chande_kroll_stop import chande_kroll_stop, chande_kroll_stop_signal, chande_kroll_advanced
from .parabolic_sar import parabolic_sar, parabolic_sar_signal, parabolic_sar_advanced
from .atr_trailing_stop import atr_trailing_stop, atr_trailing_stop_signal, atr_trailing_stop_advanced
from .volatility_stop import volatility_stop, volatility_stop_signal, volatility_stop_advanced

__all__ = [
    # Base
    'true_range', 'rma', 'ema', 'sma', 'wma', 'hma', 'vwma', 'atr',
    'rsi', 'mfi', 'stochastic', 'crossover', 'crossunder',

    # Volatility
    'ELiS', 'calculate_elis',

    # Trend
    'supertrend', 'alphatrend', 'mavilimw', 'mavilimw_signal', 'pmax',
    'tillson_t3', 't3_signal', 't3_trend',
    'tema', 'dema', 'tema_signal', 'tema_trend', 'tema_crossover_signal',
    'half_trend', 'half_trend_with_channels',
    'follow_line', 'follow_line_signal', 'follow_line_advanced',

    # Range
    'bollinger_b', 'bollinger_b_signal', 'bollinger_b_advanced',
    'kdj', 'kdj_signal', 'kdj_advanced',
    'demarker', 'demarker_signal', 'demarker_advanced',
    'wave_trend', 'wave_trend_signal', 'wave_trend_advanced',
    'laguerre_rsi', 'laguerre_rsi_signal', 'laguerre_rsi_advanced',
    'center_of_gravity', 'center_of_gravity_signal', 'center_of_gravity_advanced',

    # Breakout
    'squeeze_momentum', 'squeeze_signal',
    'bollinger_bandwidth', 'bollinger_bandwidth_signal', 'bollinger_bandwidth_advanced',
    'keltner_channels', 'keltner_channels_signal', 'keltner_channels_advanced',
    'darvas_box', 'darvas_box_signal', 'darvas_box_advanced',
    'twin_range_filter', 'twin_range_filter_signal', 'twin_range_filter_advanced',
    'waddah_attar_explosion', 'waddah_attar_signal', 'waddah_attar_advanced',
    'oto_trend', 'oto_trend_simple', 'oto_trend_signal',

    # Reversal
    'williams_vix_fix', 'williams_vix_fix_advanced',
    'rsi_divergence', 'rsi_divergence_signal', 'rsi_divergence_strength',
    'macd_divergence', 'macd_divergence_signal', 'macd_divergence_advanced',
    'coppock_curve', 'coppock_signal', 'coppock_advanced',
    'td_sequential', 'td_sequential_signal', 'td_sequential_early_signal', 'td_sequential_advanced',
    'find_isolated_peaks', 'isolated_peaks_signal', 'isolated_peaks_strength', 'isolated_peaks_advanced',
    'normalized_qqe', 'normalized_qqe_signal', 'normalized_qqe_fast_signal', 'normalized_qqe_advanced',

    # Momentum
    'vwmacd', 'vwmacd_signal', 'vwmacd_advanced',
    'awesome_oscillator', 'awesome_oscillator_signal', 'awesome_oscillator_advanced',
    'accelerator_oscillator', 'accelerator_oscillator_signal', 'accelerator_oscillator_advanced',
    'true_strength_index', 'tsi_signal', 'tsi_advanced',
    'rocx', 'rocx_signal', 'rocx_advanced',
    'know_sure_thing', 'kst_signal', 'kst_advanced',
    'relative_vigor_index', 'rvi_signal', 'rvi_advanced',
    'trend_continuation_factor', 'tcf_signal', 'tcf_advanced',

    # Scalp
    'scalping_line', 'scalping_line_signal', 'scalping_line_with_trend',
    'super_smooth_macd', 'super_smooth_macd_signal', 'super_smooth_macd_advanced',
    'fisher_transform', 'fisher_transform_signal', 'fisher_transform_advanced',
    'inverse_fisher_rsi', 'inverse_fisher_rsi_signal', 'inverse_fisher_rsi_advanced',
    'trend_magic', 'trend_magic_signal', 'trend_magic_advanced',
    'vostro', 'vostro_signal', 'vostro_advanced',
    'ppo', 'ppo_signal', 'ppo_advanced',

    # Hybrid
    'ucs', 'ucs_signal', 'ucs_trend_signal', 'ucs_advanced',
    'reversal_points', 'reversal_points_signal', 'reversal_points_advanced',
    'qqe', 'qqe_signal_generate', 'qqe_zero_cross_signal', 'qqe_advanced',
    'rvi', 'rvi_signal_generate', 'rvi_midline_cross', 'rvi_advanced',

    # StopLoss
    'most', 'most_signal', 'most_stop_loss', 'most_advanced',
    'chandelier_exit', 'chandelier_exit_signal', 'chandelier_exit_advanced',
    'chande_kroll_stop', 'chande_kroll_stop_signal', 'chande_kroll_advanced',
    'parabolic_sar', 'parabolic_sar_signal', 'parabolic_sar_advanced',
    'atr_trailing_stop', 'atr_trailing_stop_signal', 'atr_trailing_stop_advanced',
    'volatility_stop', 'volatility_stop_signal', 'volatility_stop_advanced'
]
