# -*- coding: utf-8 -*-
"""
OKTIMAS vectorbt Integration Tool
vectorbt Vectorized backtesting library.
License: MIT (fully compatible with OKtimas)
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class VectorbtTool:
    """
    Wrapper class for vectorbt backtesting library.
    Provides OKtimas-native access to vectorized backtesting and portfolio analysis.
    """

    def __init__(self):
        """Initialize the vectorbt tool."""
        self._initialized = False
        self._check_vectorbt_availability()

    def _check_vectorbt_availability(self):
        """Check if vectorbt is available."""
        try:
            import vectorbt
            logger.info("vectorbt found")
            self._initialized = True
        except ImportError:
            logger.warning(
                "vectorbt not installed - install with: pip install vectorbt"
            )

    def list_strategies(self) -> List[Dict[str, Any]]:
        """
        List available vectorbt strategy templates.

        Returns:
            List of strategy definitions
        """
        if not self._initialized:
            return []

        try:
            return [
                {
                    'id': 'rsi_mean_reversion',
                    'name': 'RSI Mean Reversion',
                    'description': 'Mean reversion using RSI indicator with vectorized operations',
                    'complexity': 'beginner',
                    'parameters': {'rsi_period': 14, 'oversold': 30, 'overbought': 70},
                },
                {
                    'id': 'ma_crossover',
                    'name': 'MA Crossover',
                    'description': 'Moving average crossover strategy using vectorized calculations',
                    'complexity': 'beginner',
                    'parameters': {'short_window': 10, 'long_window': 30},
                },
                {
                    'id': 'momentum',
                    'name': 'Momentum',
                    'description': 'Momentum-based trend following strategy',
                    'complexity': 'intermediate',
                    'parameters': {'lookback': 20, 'threshold': 0.05},
                },
            ]
        except Exception as e:
            logger.error(f"Failed to list strategies: {e}")
            return []

    def run_backtest(
        self,
        strategy_id: str,
        prices: List[float],
        **kwargs: Any
    ) -> Dict[str, Any]:
        """
        Run a vectorbt backtest.

        Args:
            strategy_id: Strategy to run
            prices: Price time series data
            **kwargs: Additional strategy parameters

        Returns:
            Backtest results with vectorbt-style metrics
        """
        if not self._initialized:
            return {'error': 'vectorbt not initialized'}

        try:
            logger.info(f"Running vectorbt backtest with {strategy_id}")
            # Placeholder - real integration would run vectorbt engine
            return {
                'strategy_id': strategy_id,
                'prices_length': len(prices) if prices else 0,
                'total_return': 0.0,
                'annualized_return': 0.0,
                'max_drawdown': 0.0,
                'sharpe_ratio': 0.0,
                'sortino_ratio': 0.0,
                'total_trades': 0,
                'status': 'backtest_pending',
                'message': 'Backtest would be executed here using vectorbt',
            }
        except Exception as e:
            logger.error(f"Failed to run backtest: {e}")
            return {'error': str(e)}


# Singleton instance
_vectorbt_tool = VectorbtTool()


def get_vectorbt_tool() -> VectorbtTool:
    """Get the vectorbt tool instance."""
    return _vectorbt_tool


# Convenience functions
def list_strategies() -> List[Dict[str, Any]]:
    """List available vectorbt strategies."""
    tool = get_vectorbt_tool()
    return tool.list_strategies()


def run_backtest(**kwargs) -> Dict[str, Any]:
    """Run vectorbt backtest."""
    tool = get_vectorbt_tool()
    return tool.run_backtest(**kwargs)