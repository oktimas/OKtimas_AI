"""Beautiful Soup integration for OKtimas — HTML parsing support.

Provides OKtimas-native access to Beautiful Soup's HTML parsing library.
"""
from __future__ import annotations

import os
import warnings

_BEAUTIFUL_SOUP_AVAILABLE = False
try:
    from bs4 import BeautifulSoup
    _BEAUTIFUL_SOUP_AVAILABLE = True
except Exception:
    _BEAUTIFUL_SOUP_AVAILABLE = False
    warnings.warn(
        "beautifulsoup4 not installed. "
        "Install with: pip install beautifulsoup4"
    )

from brain import memory_layer as ml


def is_beautifulsoup_available() -> bool:
    """Check if beautifulsoup is available."""
    return _BEAUTIFUL_SOUP_AVAILABLE


def get_beautifulsoup_status() -> str:
    """Get status of beautifulsoup integration."""
    if _BEAUTIFUL_SOUP_AVAILABLE:
        return "🟡 Beautiful Soup available"
    return "⚪ Beautiful Soup not installed"


def beautifulsoup_memory_add(text: str, namespace: str = "beautifulsoup") -> str:
    """Add memory using Beautiful Soup format."""
    full_text = f"[beautifulsoup] {text}"
    return ml.mem_add(full_text, ns=namespace)


def beautifulsoup_memory_search(query: str, namespace: str = "beautifulsoup", k: int = 3) -> list:
    """Search memory using Beautiful Soup query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def beautifulsoup_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[beautifulsoup] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)