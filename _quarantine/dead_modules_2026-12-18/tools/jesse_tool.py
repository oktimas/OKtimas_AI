# -*- coding: utf-8 -*-
"""
OKTIMAS jesse Integration Tool
jesse Python trading framework integration.
License: MIT (fully compatible with OKtimas)
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class JesseTool:
    """
    Wrapper class for jesse trading framework.
    Provides OKtimas-native access to jesse strategies and trading operations.
    """

    def __init__(self):
        """Initialize the jesse tool."""
        self._initialized = False
        self._check_jesse_availability()

    def _check_jesse_availability(self):
        """Check if jesse is available."""
        try:
            import jesse
            logger.info("jesse found")
            self._initialized = True
        except ImportError:
            logger.warning(
                "jesse not installed - install with: pip install jesse"
            )

    def list_strategies(self) -> List[Dict[str, Any]]:
        """
        List available jesse strategy templates.

        Returns:
            List of strategy definitions
        """
        if not self._initialized:
            return []

        try:
            return [
                {
                    'id': 'trend_following',
                    'name': 'Trend Following',
                    'description': 'Follows market trends using moving averages',
                    'complexity': 'beginner',
                    'parameters': {'ma_short': 9, 'ma_long': 21},
                },
                {
                    'id': 'mean_reversion',
                    'name': 'Mean Reversion',
                    'description': 'Mean reversion using Bollinger Bands and RSI',
                    'complexity': 'intermediate',
                    'parameters': {'rsi_period': 14, 'bb_period': 20},
                },
                {
                    'id': 'breakout',
                    'name': 'Breakout',
                    'description': 'Price breakout strategy from key levels',
                    'complexity': 'intermediate',
                    'parameters': {'lookback': 20, 'volume_threshold': 1.5},
                },
            ]
        except Exception as e:
            logger.error(f"Failed to list strategies: {e}")
            return []

    def execute_trade(
        self,
        strategy_id: str,
        symbol: str,
        side: str,
        amount: float,
        price: Optional[float] = None
    ) -> Dict[str, Any]:
        """
        Execute a trade using jesse.

        Args:
            strategy_id: Strategy identifier
            symbol: Trading pair (e.g., 'BTC-USD')
            side: 'buy' or 'sell'
            amount: Order amount
            price: Optional limit price

        Returns:
            Trade execution result
        """
        if not self._initialized:
            return {'error': 'jesse not initialized'}

        try:
            logger.info(f"Executing {side} order for {amount} {symbol}")
            # Placeholder - real integration would execute via jesse
            return {
                'strategy_id': strategy_id,
                'symbol': symbol,
                'side': side,
                'amount': amount,
                'price': price or 0.0,
                'status': 'trade_pending',
                'message': 'Trade would be executed here',
            }
        except Exception as e:
            logger.error(f"Failed to execute trade: {e}")
            return {'error': str(e)}


# Singleton instance
_jesse_tool = JesseTool()


def get_jesse_tool() -> JesseTool:
    """Get the jesse tool instance."""
    return _jesse_tool


# Convenience functions
def list_strategies() -> List[Dict[str, Any]]:
    """List available jesse strategies."""
    tool = get_jesse_tool()
    return tool.list_strategies()


def execute_trade(**kwargs) -> Dict[str, Any]:
    """Execute trade via jesse."""
    tool = get_jesse_tool()
    return tool.execute_trade(**kwargs)