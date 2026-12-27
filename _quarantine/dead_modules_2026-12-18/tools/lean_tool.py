# -*- coding: utf-8 -*-
"""
OKTIMAS Lean Integration Tool
QuantConnect Lean algorithmic trading engine integration.
"""

from __future__ import annotations

import logging
from typing import Any, Dict, List, Optional

logger = logging.getLogger(__name__)


class LeanTool:
    """Wrapper for QuantConnect Lean engine."""

    def __init__(self, project_path: Optional[str] = None):
        self.project_path = project_path or ""
        self._initialized = False
        self._check_lean_availability()

    def _check_lean_availability(self):
        try:
            import lean
            logger.info("QuantConnect Lean SDK found")
            self._initialized = True
        except ImportError:
            logger.warning("Lean SDK not installed")

    def list_algorithms(self) -> List[Dict[str, Any]]:
        """List available Lean algorithms."""
        if not self._initialized:
            return []
        return [
            {"id": "qtradestation", "name": "QuantStation", "language": "C#"},
            {"id": "pythonalgorithm", "name": "Python Algorithm", "language": "Python"},
        ]

    def list_asset_classes(self) -> List[Dict[str, Any]]:
        """List asset classes supported by Lean."""
        if not self._initialized:
            return []
        return [
            {"id": "stocks", "name": "Stocks", "currency": "USD"},
            {"id": "forex", "name": "Forex", "currency": "USD"},
            {"id": "crypto", "name": "Cryptocurrency", "currency": "USD"},
            {"id": "futures", "name": "Futures", "currency": "USD"},
        ]


# Singleton instance
_lean_tool = LeanTool()


def get_lean_tool() -> LeanTool:
    """Get the Lean tool instance."""
    return _lean_tool


# Convenience functions
def list_algorithms() -> List[Dict[str, Any]]:
    """List available Lean algorithms."""
    tool = get_lean_tool()
    return tool.list_algorithms()


def list_asset_classes() -> List[Dict[str, Any]]:
    """List Lean asset classes."""
    tool = get_lean_tool()
    return tool.list_asset_classes()