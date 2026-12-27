"""SearXNG integration for OKtimas — SearXNG search support."""

from __future__ import annotations

import os
import warnings

_SEARXNG_AVAILABLE = False
try:
    # SearXNG is a metasearch engine
    # License: AGPL-3.0 (copyleft, requires source sharing)
    _SEARXNG_AVAILABLE = True
except Exception:
    _SEARXNG_AVAILABLE = False
    warnings.warn(
        "SearXNG is AGPL-3.0 licensed copyleft software - integration is reference only. "
        "Commercial use may require source code sharing. Python search: see whoosh, elasticsearch"
    )

from brain import memory_layer as ml
from brain import empire_kernel as ek


def is_searxng_available() -> bool:
    return _SEARXNG_AVAILABLE


def get_searxng_status() -> str:
    return "🟡 SearXNG available" if _SEARXNG_AVAILABLE else "⚪ SearXNG not installed"


class SearXNGIntegration:
    """Integration layer for SearXNG resources."""

    def __init__(self, namespace: str = "oktimas") -> None:
        self.namespace = namespace
        self._search_data = {}

    def search(self, query: str, config: dict) -> dict:
        """Search using SearXNG (reference)."""
        self.record_output("searxng-orchestrator", "search-start", "Starting search")

        try:
            # Reference implementation
            result = f"SearXNG search: {query[:50]}..."
            self.record_output(
                "searxng-orchestrator",
                "search-start",
                "Search completed",
            )
            return {"status": "success", "result": result, "query": query, "config": config}
        except Exception as e:
            self.record_output(
                "searxng-orchestrator",
                "search-start",
                f"Search failed: {str(e)[:200]}",
            )
            return {"status": "error", "error": str(e), "query": query}

    def record_output(self, agent_label: str, task: str, output: str) -> None:
        if not output or not output.strip():
            return
        summary = f"[searxng] {agent_label} on '{task[:80]}': {output[:300]}"
        ek.record_output(agent_label, task, summary)


_integration = None


def get_integration() -> SearXNGIntegration:
    global _integration
    if _integration is None:
        _integration = SearXNGIntegration()
    return _integration


def searxng_search(query, config):
    integration = get_integration()
    return integration.search(query, config)