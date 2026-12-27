# -*- coding: utf-8 -*-
"""
OKTIMAS Backtrader Integration Tool
Backtrader Python backtesting engine integration.
License: BSD-3-Clause (fully compatible with OKtimas)
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class BacktraderTool:
    """
    Wrapper class for Backtrader backtesting engine.
    Provides OKtimas-native access to backtesting strategies and analysis.
    """

    def __init__(self, data_path: Optional[str] = None):
        """
        Initialize the Backtrader tool.

        Args:
            data_path: Path to trading data directory
        """
        self.data_path = data_path or self._get_default_path()
        self._initialized = False
        self._check_backtrader_availability()

    def _get_default_path(self) -> str:
        """Get default Backtrader data path."""
        import os
        home = os.path.expanduser("~")
        possible_paths = [
            os.path.join(home, "backtrader_data"),
            os.path.join(home, ".backtrader"),
        ]
        for path in possible_paths:
            if os.path.isdir(path):
                return path
        return ""

    def _check_backtrader_availability(self):
        """Check if Backtrader is available."""
        try:
            import backtrader
            logger.info("Backtrader found")
            self._initialized = True
        except ImportError:
            logger.warning(
                "Backtrader not installed - install with: pip install backtrader"
            )

    def list_strategies(self) -> List[Dict[str, Any]]:
        """
        List available Backtrader strategy templates.

        Returns:
            List of strategy definitions
        """
        if not self._initialized:
            return []

        try:
            return [
                {
                    'id': 'sma_crossover',
                    'name': 'SMA Crossover',
                    'description': 'Simple Moving Average crossover strategy',
                    'complexity': 'beginner',
                    'parameters': {'fast_period': 10, 'slow_period': 30},
                },
                {
                    'id': 'rsi_mean_reversion',
                    'name': 'RSI Mean Reversion',
                    'description': 'Mean reversion using RSI indicator',
                    'complexity': 'beginner',
                    'parameters': {'rsi_period': 14, 'oversold': 30},
                },
                {
                    'id': 'macd_trend',
                    'name': 'MACD Trend',
                    'description': 'MACD-based trend following strategy',
                    'complexity': 'intermediate',
                    'parameters': {'fast': 12, 'slow': 26, 'signal': 9},
                },
            ]
        except Exception as e:
            logger.error(f"Failed to list strategies: {e}")
            return []

    def run_backtest(
        self,
        strategy_id: str,
        start_date: str,
        end_date: str,
        initial_cash: float = 10000.0
    ) -> Dict[str, Any]:
        """
        Run a Backtrader backtest.

        Args:
            strategy_id: Strategy to run
            start_date: Backtest start (YYYY-MM-DD)
            end_date: Backtest end (YYYY-MM-DD)
            initial_cash: Initial portfolio value

        Returns:
            Backtest results with performance metrics
        """
        if not self._initialized:
            return {'error': 'Backtrader not initialized'}

        try:
            logger.info(f"Running backtest with {strategy_id}")
            # Placeholder - real integration would run Backtrader engine
            return {
                'strategy_id': strategy_id,
                'start_date': start_date,
                'end_date': end_date,
                'initial_cash': initial_cash,
                'final_value': 0.0,
                'total_return': 0.0,
                'max_drawdown': 0.0,
                'sharpe_ratio': 0.0,
                'status': 'backtest_pending',
                'message': 'Backtest would be executed here',
            }
        except Exception as e:
            logger.error(f"Failed to run backtest: {e}")
            return {'error': str(e)}


# Singleton instance
_backtrader_tool = BacktraderTool()


def get_backtrader_tool() -> BacktraderTool:
    """Get the Backtrader tool instance."""
    return _backtrader_tool


# Convenience functions
def list_strategies() -> List[Dict[str, Any]]:
    """List available Backtrader strategies."""
    tool = get_backtrader_tool()
    return tool.list_strategies()


def run_backtest(**kwargs) -> Dict[str, Any]:
    """Run Backtrader backtest."""
    tool = get_backtrader_tool()
    return tool.run_backtest(**kwargs)