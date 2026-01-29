"""
Layer 2: Team Selector
Piyasa durumuna göre hangi strateji takımlarının aktif olacağını seçer

Takımlar:
- TEAM_TREND: Trend takip stratejileri
- TEAM_RANGE: Yatay piyasa stratejileri
- TEAM_BREAKOUT: Kırılım stratejileri
- TEAM_SCALP: Kısa vadeli stratejiler
- TEAM_REVERSAL: Dönüş stratejileri
- TEAM_MOMENTUM: Momentum stratejileri
- TEAM_HYBRID: Hibrit stratejiler
"""

from typing import List, Dict
from dataclasses import dataclass
from enum import Enum
from .layer1_market_analyzer import MarketCondition


class TeamType(Enum):
    """Strateji takım tipleri"""
    TREND = "TEAM_TREND"
    RANGE = "TEAM_RANGE"
    BREAKOUT = "TEAM_BREAKOUT"
    SCALP = "TEAM_SCALP"
    REVERSAL = "TEAM_REVERSAL"
    MOMENTUM = "TEAM_MOMENTUM"
    HYBRID = "TEAM_HYBRID"
    STOPLOSS = "TEAM_STOPLOSS"


@dataclass
class TeamSelection:
    """Seçilen takımlar ve öncelikleri"""
    primary_teams: List[TeamType]
    secondary_teams: List[TeamType]
    market_condition: MarketCondition

    def __repr__(self):
        primary_str = ", ".join([t.value for t in self.primary_teams])
        secondary_str = ", ".join([t.value for t in self.secondary_teams])
        return (f"TeamSelection(\n"
                f"  Primary: {primary_str}\n"
                f"  Secondary: {secondary_str}\n"
                f"  Market: {self.market_condition.market_phase}\n"
                f")")


class Layer2_TeamSelector:
    """
    Layer 2: Team Selector

    Piyasa durumuna göre uygun strateji takımlarını seçer.

    Karar Matrisi (bot_architecture.md'den):
    - Strong Trend + High Volume → TEAM_TREND + TEAM_MOMENTUM
    - Weak Trend + Low Volatility → TEAM_RANGE + TEAM_SCALP
    - Squeeze + Increasing Volume → TEAM_BREAKOUT
    - Oversold + Vix Fix Signal → TEAM_REVERSAL
    - Mixed Signals → TEAM_HYBRID
    - High Volatility + No Clear Trend → TEAM_SCALP
    - Strong Trend + Pullback → TEAM_TREND + TEAM_REVERSAL
    """

    def select_teams(self, market_condition: MarketCondition) -> TeamSelection:
        """
        Piyasa durumuna göre takımları seç

        Parameters:
        -----------
        market_condition : MarketCondition
            Layer 1'den gelen piyasa durumu

        Returns:
        --------
        TeamSelection
            Seçilen takımlar (primary ve secondary)
        """
        primary_teams = []
        secondary_teams = []

        # TRENDING fazı
        if market_condition.market_phase == 'TRENDING':
            if market_condition.trend_strength in ['STRONG', 'MODERATE']:
                primary_teams.append(TeamType.TREND)

                if market_condition.volume_profile == 'ACCUMULATION':
                    secondary_teams.append(TeamType.MOMENTUM)

                # Pullback durumu kontrolü
                if market_condition.momentum == 'OVERSOLD' and market_condition.trend_direction == 'UP':
                    secondary_teams.append(TeamType.REVERSAL)
                elif market_condition.momentum == 'OVERBOUGHT' and market_condition.trend_direction == 'DOWN':
                    secondary_teams.append(TeamType.REVERSAL)

        # CONSOLIDATION fazı
        elif market_condition.market_phase == 'CONSOLIDATION':
            if market_condition.volatility == 'LOW':
                primary_teams.append(TeamType.RANGE)
                secondary_teams.append(TeamType.SCALP)

        # BREAKOUT_READY fazı
        elif market_condition.market_phase == 'BREAKOUT_READY':
            primary_teams.append(TeamType.BREAKOUT)

            if market_condition.volume_profile == 'ACCUMULATION':
                secondary_teams.append(TeamType.MOMENTUM)

        # REVERSAL_ZONE fazı
        elif market_condition.market_phase == 'REVERSAL_ZONE':
            if market_condition.momentum in ['OVERSOLD', 'OVERBOUGHT']:
                primary_teams.append(TeamType.REVERSAL)

            if market_condition.volatility in ['HIGH', 'EXTREME']:
                secondary_teams.append(TeamType.SCALP)

        # Özel durumlar
        # High Volatility + No Clear Trend
        if (market_condition.volatility in ['HIGH', 'EXTREME'] and
            market_condition.trend_strength in ['NONE', 'WEAK']):
            if TeamType.SCALP not in primary_teams:
                primary_teams.append(TeamType.SCALP)

        # Mixed signals - Eğer hiçbir takım seçilmediyse
        if not primary_teams:
            primary_teams.append(TeamType.HYBRID)

        return TeamSelection(
            primary_teams=primary_teams,
            secondary_teams=secondary_teams,
            market_condition=market_condition
        )

    def get_team_description(self, team_type: TeamType) -> str:
        """Takım açıklamasını döndür"""
        descriptions = {
            TeamType.TREND: "Trend Takip Takımı - Güçlü trendlerde aktif",
            TeamType.RANGE: "Yatay Piyasa Takımı - Düşük volatilite, sideways",
            TeamType.BREAKOUT: "Kırılım Takımı - Squeeze ve kırılım sinyalleri",
            TeamType.SCALP: "Kısa Vadeli Takım - Yüksek volatilite, hızlı işlemler",
            TeamType.REVERSAL: "Dönüş Takımı - Aşırı alım/satım, divergence",
            TeamType.MOMENTUM: "Momentum Takımı - Trend devam + güçlü momentum",
            TeamType.HYBRID: "Hibrit Takım - Karışık sinyaller, adaptif"
        }
        return descriptions.get(team_type, "Bilinmeyen takım")

    def get_team_weights(self, team_selection: TeamSelection) -> Dict[TeamType, float]:
        """
        Takımların ağırlıklarını hesapla

        Primary takımlar daha yüksek ağırlık alır.

        Returns:
        --------
        Dict[TeamType, float]
            Takım ağırlıkları (toplamı 1.0)
        """
        weights = {}

        primary_count = len(team_selection.primary_teams)
        secondary_count = len(team_selection.secondary_teams)

        # Primary: %70, Secondary: %30
        if primary_count > 0:
            primary_weight = 0.7 / primary_count
            for team in team_selection.primary_teams:
                weights[team] = primary_weight

        if secondary_count > 0:
            secondary_weight = 0.3 / secondary_count
            for team in team_selection.secondary_teams:
                weights[team] = secondary_weight

        return weights
