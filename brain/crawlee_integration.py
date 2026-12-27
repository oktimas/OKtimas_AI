"""Crawlee integration for OKtimas — Web Crawling.

Provides OKtimas-native access to Apify Crawlee's web crawling library.
"""
from __future__ import annotations

import os
import warnings

_CRAWLEE_AVAILABLE = False
try:
    from crawlee import BrowserCrawler
    _CRAWLEE_AVAILABLE = True
except Exception:  # optional dep: ImportError + runtime loader errors:
    _CRAWLEE_AVAILABLE = False
    warnings.warn(
        "crawlee not installed. Install with: pip install crawlee"
    )

from brain import memory_layer as ml


def is_crawlee_available() -> bool:
    """Check if crawlee is available."""
    return _CRAWLEE_AVAILABLE


def get_crawlee_status() -> str:
    """Get status of crawlee integration."""
    if _CRAWLEE_AVAILABLE:
        return "🟡 Crawlee available"
    return "⚪ Crawlee not installed"


def crawlee_memory_add(text: str, namespace: str = "crawlee") -> str:
    """Add memory using Crawlee format."""
    full_text = f"[crawlee] {text}"
    return ml.mem_add(full_text, ns=namespace)


def crawlee_memory_search(query: str, namespace: str = "crawlee", k: int = 3) -> list:
    """Search memory using Crawlee query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def crawlee_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[crawlee] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
