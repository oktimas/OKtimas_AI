# -*- coding: utf-8 -*-
"""
OKTIMAS pysystemtrade Integration Tool
Systematic trading strategies by Rob Carver.
License: MIT (fully compatible with OKtimas)
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class PySystemTradeTool:
    """
    Wrapper class for pysystemtrade systematic trading library.
    Provides OKtimas-native access to systematic trend-following strategies.
    """

    def __init__(self):
        """Initialize the pysystemtrade tool."""
        self._initialized = False
        self._check_pysystemtrade_availability()

    def _check_pysystemtrade_availability(self):
        """Check if pysystemtrade is available."""
        try:
            import pysystemtrade
            logger.info("pysystemtrade found")
            self._initialized = True
        except ImportError:
            logger.warning(
                "pysystemtrade not installed - install with: pip install pysystemtrade"
            )

    def list_strategies(self) -> List[Dict[str, Any]]:
        """
        List available pysystemtrade strategy templates.

        Returns:
            List of systematic strategy definitions
        """
        if not self._initialized:
            return []

        try:
            return [
                {
                    'id': 'trend_following',
                    'name': 'Trend Following',
                    'description': 'Classic trend-following strategy using moving averages',
                    'complexity': 'intermediate',
                    'parameters': {'short_ma': 10, 'long_ma': 30, 'instrument': 'EUR/USD'},
                },
                {
                    'id': 'momentum',
                    'name': 'Momentum',
                    'description': 'Momentum-based strategy with risk management',
                    'complexity': 'intermediate',
                    'parameters': {'lookback': 20, 'threshold': 0.05},
                },
                {
                    'id': 'mean_reversion',
                    'name': 'Mean Reversion',
                    'description': 'Mean reversion with proper position sizing',
                    'complexity': 'advanced',
                    'parameters': {'z_score_threshold': 2.0, 'lookback': 30},
                },
            ]
        except Exception as e:
            logger.error(f"Failed to list strategies: {e}")
            return []

    def calculate_position_size(
        self,
        strategy_id: str,
        account_balance: float,
        volatility: float,
        **kwargs: Any
    ) -> Dict[str, Any]:
        """
        Calculate position size using pysystemtrade position sizing.

        Args:
            strategy_id: Strategy identifier
            account_balance: Available account capital
            volatility: Current market volatility
            **kwargs: Additional sizing parameters

        Returns:
            Position size recommendation
        """
        if not self._initialized:
            return {'error': 'pysystemtrade not initialized'}

        try:
            logger.info(f"Calculating position size for {strategy_id}")
            # Placeholder - real integration would use pysystemtrade sizing
            return {
                'strategy_id': strategy_id,
                'account_balance': account_balance,
                'volatility': volatility,
                'position_size': 0.0,
                'position_percentage': 0.0,
                'units': 0.0,
                'status': 'sizing_pending',
                'message': 'Position size would be calculated here using pysystemtrade',
            }
        except Exception as e:
            logger.error(f"Failed to calculate position size: {e}")
            return {'error': str(e)}


# Singleton instance
_pysystemtrade_tool = PySystemTradeTool()


def get_pysystemtrade_tool() -> PySystemTradeTool:
    """Get the pysystemtrade tool instance."""
    return _pysystemtrade_tool


# Convenience functions
def list_strategies() -> List[Dict[str, Any]]:
    """List available pysystemtrade strategies."""
    tool = get_pysystemtrade_tool()
    return tool.list_strategies()


def calculate_position_size(**kwargs) -> Dict[str, Any]:
    """Calculate position size via pysystemtrade."""
    tool = get_pysystemtrade_tool()
    return tool.calculate_position_size(**kwargs)