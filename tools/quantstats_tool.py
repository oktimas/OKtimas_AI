# -*- coding: utf-8 -*-
"""
OKTIMAS quantstats Integration Tool
Performance analytics and metrics for trading strategies.
License: MIT (fully compatible with OKtimas)
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class QuantstatsTool:
    """
    Wrapper class for quantstats performance analysis library.
    Provides OKtimas-native access to trading strategy performance metrics.
    """

    def __init__(self):
        """Initialize the quantstats tool.

        2026-12-18 (startup fix): pehle yahan import quantstats hota tha jo
        seaborn+scipy kheench kar registry import ko ~32s slow kar deta tha.
        Ab availability check LAZY hai — sirf tab jab koi metric maange.
        """
        self._initialized = None      # None = abhi check nahi hua
        self._module = None

    def _check_quantstats_availability(self) -> bool:
        """Check if quantstats is available (memoized, lazy)."""
        if self._initialized is not None:
            return self._initialized
        try:
            import quantstats
            self._module = quantstats
            logger.info("quantstats found")
            self._initialized = True
        except ImportError:
            logger.warning(
                "quantstats not installed - install with: pip install quantstats"
            )
            self._initialized = False
        return self._initialized

    def list_metrics(self) -> List[Dict[str, Any]]:
        """
        List available quantstats performance metrics.

        Returns:
            List of metric definitions
        """
        if not self._check_quantstats_availability():
            return []

        try:
            return [
                {
                    'id': 'sharpe_ratio',
                    'name': 'Sharpe Ratio',
                    'description': 'Risk-adjusted return metric',
                    'complexity': 'beginner',
                    'category': 'risk',
                },
                {
                    'id': 'sortino_ratio',
                    'name': 'Sortino Ratio',
                    'description': 'Downside risk-adjusted return metric',
                    'complexity': 'beginner',
                    'category': 'risk',
                },
                {
                    'id': 'max_drawdown',
                    'name': 'Max Drawdown',
                    'description': 'Maximum peak-to-trough decline',
                    'complexity': 'beginner',
                    'category': 'risk',
                },
                {
                    'id': 'total_return',
                    'name': 'Total Return',
                    'description': 'Cumulative strategy return',
                    'complexity': 'beginner',
                    'category': 'performance',
                },
            ]
        except Exception as e:
            logger.error(f"Failed to list metrics: {e}")
            return []

    def analyze_performance(
        self,
        returns: List[float],
        benchmark: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Analyze strategy performance using quantstats.

        Args:
            returns: Strategy returns time series
            benchmark: Optional benchmark symbol/identifier

        Returns:
            Performance analysis with all key metrics
        """
        if not self._check_quantstats_availability():
            return {'error': 'quantstats not initialized'}

        try:
            logger.info("Analyzing strategy performance")
            # Placeholder - real integration would use quantstats analytics
            return {
                'total_return': 0.0,
                'annualized_return': 0.0,
                'sharpe_ratio': 0.0,
                'sortino_ratio': 0.0,
                'max_drawdown': 0.0,
                'calmar_ratio': 0.0,
                'volatility': 0.0,
                'win_rate': 0.0,
                'profit_factor': 0.0,
                'status': 'analysis_pending',
                'message': 'Performance analysis would be generated here using quantstats',
            }
        except Exception as e:
            logger.error(f"Failed to analyze performance: {e}")
            return {'error': str(e)}


# Singleton instance — LAZY (import par kuch nahi hota)
_quantstats_tool = None


def get_quantstats_tool() -> QuantstatsTool:
    """Get the quantstats tool instance (pehli call par banta hai)."""
    global _quantstats_tool
    if _quantstats_tool is None:
        _quantstats_tool = QuantstatsTool()
    return _quantstats_tool


# Convenience functions
def list_metrics() -> List[Dict[str, Any]]:
    """List available quantstats metrics."""
    tool = get_quantstats_tool()
    return tool.list_metrics()


def analyze_performance(**kwargs) -> Dict[str, Any]:
    """Analyze performance via quantstats."""
    tool = get_quantstats_tool()
    return tool.analyze_performance(**kwargs)