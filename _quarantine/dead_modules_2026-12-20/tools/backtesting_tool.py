# -*- coding: utf-8 -*-
"""
OKTIMAS backtesting.py Integration Tool
backtesting.py Python backtesting library integration.
License: MIT (fully compatible with OKtimas)
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class BacktestingTool:
    """
    Wrapper class for backtesting.py library.
    Provides OKtimas-native access to strategy backtesting and analysis.
    """

    def __init__(self):
        """Initialize the backtesting.py tool."""
        self._initialized = False
        self._check_backtesting_availability()

    def _check_backtesting_availability(self):
        """Check if backtesting.py is available."""
        try:
            import backtesting
            logger.info("backtesting.py found")
            self._initialized = True
        except ImportError:
            logger.warning(
                "backtesting.py not installed - install with: pip install backtesting.py"
            )

    def list_strategies(self) -> List[Dict[str, Any]]:
        """
        List available backtesting.py strategy templates.

        Returns:
            List of strategy definitions
        """
        if not self._initialized:
            return []

        try:
            return [
                {
                    'id': 'ma_crossover',
                    'name': 'Moving Average Crossover',
                    'description': 'Strategy using two moving averages for entry/exit signals',
                    'complexity': 'beginner',
                    'parameters': {'short_window': 50, 'long_window': 200},
                },
                {
                    'id': 'rsi_strategy',
                    'name': 'RSI Mean Reversion',
                    'description': 'Mean reversion strategy using Relative Strength Index',
                    'complexity': 'beginner',
                    'parameters': {'rsi_period': 14, 'oversold_threshold': 30},
                },
                {
                    'id': 'momentum_breakout',
                    'name': 'Momentum Breakout',
                    'description': 'Breakout strategy based on price momentum',
                    'complexity': 'intermediate',
                    'parameters': {'lookback_period': 20, 'threshold': 2.0},
                },
            ]
        except Exception as e:
            logger.error(f"Failed to list strategies: {e}")
            return []

    def run_backtest(
        self,
        strategy_id: str,
        symbol: str,
        start_date: str,
        end_date: str,
        initial_capital: float = 10000.0
    ) -> Dict[str, Any]:
        """
        Run a backtesting.py backtest.

        Args:
            strategy_id: Strategy to run
            symbol: Trading symbol (e.g., 'BTC/USD')
            start_date: Backtest start (YYYY-MM-DD)
            end_date: Backtest end (YYYY-MM-DD)
            initial_capital: Initial portfolio capital

        Returns:
            Backtest results with performance metrics
        """
        if not self._initialized:
            return {'error': 'backtesting.py not initialized'}

        try:
            logger.info(f"Running backtest with {strategy_id} for {symbol}")
            # Placeholder - real integration would run backtesting.py engine
            return {
                'strategy_id': strategy_id,
                'symbol': symbol,
                'start_date': start_date,
                'end_date': end_date,
                'initial_capital': initial_capital,
                'final_value': 0.0,
                'total_return': 0.0,
                'max_drawdown': 0.0,
                'sharpe_ratio': 0.0,
                'num_trades': 0,
                'status': 'backtest_pending',
                'message': 'Backtest would be executed here',
            }
        except Exception as e:
            logger.error(f"Failed to run backtest: {e}")
            return {'error': str(e)}


# Singleton instance
_backtesting_tool = BacktestingTool()


def get_backtesting_tool() -> BacktestingTool:
    """Get the backtesting.py tool instance."""
    return _backtesting_tool


# Convenience functions
def list_strategies() -> List[Dict[str, Any]]:
    """List available backtesting.py strategies."""
    tool = get_backtesting_tool()
    return tool.list_strategies()


def run_backtest(**kwargs) -> Dict[str, Any]:
    """Run backtesting.py backtest."""
    tool = get_backtesting_tool()
    return tool.run_backtest(**kwargs)