"""
3 Katmanlı Trading Bot
Ana bot sınıfı - tüm katmanları birleştirir

Kullanım:
    bot = TradingBot()
    signal = bot.analyze(df)
    print(signal)
"""

import pandas as pd
from typing import Optional
from dataclasses import dataclass

from layers.layer1_market_analyzer import Layer1_MarketAnalyzer, MarketCondition
from layers.layer2_team_selector import Layer2_TeamSelector, TeamSelection
from layers.layer3_strategy_execution import Layer3_StrategyExecution, ExecutionResult


@dataclass
class BotAnalysis:
    """Bot'un tam analiz çıktısı"""
    market_condition: MarketCondition
    team_selection: TeamSelection
    execution_result: ExecutionResult

    def __repr__(self):
        return (f"\n{'='*60}\n"
                f"BOT ANALYSIS\n"
                f"{'='*60}\n\n"
                f"{self.market_condition}\n"
                f"{'-'*60}\n"
                f"{self.team_selection}\n"
                f"{'-'*60}\n"
                f"{self.execution_result}\n"
                f"{'='*60}\n")


class TradingBot:
    """
    3 Katmanlı Trading Bot

    Katmanlar:
    1. Market Analyzer - Piyasa durumu analizi
    2. Team Selector - Strateji takımı seçimi
    3. Strategy Execution - Sinyal üretimi

    Example:
    --------
    >>> bot = TradingBot()
    >>> analysis = bot.analyze(df)
    >>> if analysis.execution_result.final_signal == 'BUY':
    ...     print(f"BUY sinyali! Confidence: {analysis.execution_result.confidence:.2%}")
    """

    def __init__(
        self,
        elis_gear: int = 2,
        elis_period: int = 50,
        consensus_threshold: float = 0.60
    ):
        """
        Parameters:
        -----------
        elis_gear : int, default=2
            ELiS volatilite ölçüm seviyesi (1-5)
        elis_period : int, default=50
            ELiS hesaplama periyodu
        consensus_threshold : float, default=0.60
            Sinyal için gereken minimum konsensüs (%60)
        """
        # Layer 1: Market Analyzer
        self.layer1 = Layer1_MarketAnalyzer(
            elis_gear=elis_gear,
            elis_period=elis_period
        )

        # Layer 2: Team Selector
        self.layer2 = Layer2_TeamSelector()

        # Layer 3: Strategy Execution
        self.layer3 = Layer3_StrategyExecution(
            consensus_threshold=consensus_threshold
        )

    def analyze(self, df: pd.DataFrame) -> BotAnalysis:
        """
        Piyasa verisini analiz et ve sinyal üret

        Parameters:
        -----------
        df : pd.DataFrame
            OHLC verisi (columns: open, high, low, close, volume)

        Returns:
        --------
        BotAnalysis
            Tam analiz sonucu (piyasa durumu + takım seçimi + sinyal)
        """
        # Layer 1: Piyasa analizi
        market_condition = self.layer1.analyze(df)

        # Layer 2: Takım seçimi
        team_selection = self.layer2.select_teams(market_condition)
        team_weights = self.layer2.get_team_weights(team_selection)

        # Layer 3: Sinyal üretimi
        execution_result = self.layer3.execute(
            team_selection=team_selection,
            df=df,
            team_weights=team_weights
        )

        return BotAnalysis(
            market_condition=market_condition,
            team_selection=team_selection,
            execution_result=execution_result
        )

    def get_signal(self, df: pd.DataFrame) -> str:
        """
        Sadece sinyal döndür (basit kullanım)

        Returns:
        --------
        str: 'BUY', 'SELL', veya 'HOLD'
        """
        analysis = self.analyze(df)
        return analysis.execution_result.final_signal

    def get_detailed_report(self, df: pd.DataFrame) -> str:
        """
        Detaylı rapor oluştur

        Returns:
        --------
        str: Formatlanmış detaylı rapor
        """
        analysis = self.analyze(df)
        return str(analysis)
