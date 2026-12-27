"""Scrapy integration for OKtimas — Web Scraping.

Provides OKtimas-native access to Scrapy's web scraping framework.
"""
from __future__ import annotations

import os
import warnings

_SCRAPY_AVAILABLE = False
try:
    import scrapy
    _SCRAPY_AVAILABLE = True
except Exception:  # optional dep: ImportError + runtime loader errors:
    _SCRAPY_AVAILABLE = False
    warnings.warn(
        "scrapy not installed. Install with: pip install scrapy"
    )

from brain import memory_layer as ml


def is_scrapy_available() -> bool:
    """Check if scrapy is available."""
    return _SCRAPY_AVAILABLE


def get_scrapy_status() -> str:
    """Get status of scrapy integration."""
    if _SCRAPY_AVAILABLE:
        return "🟡 Scrapy available"
    return "⚪ Scrapy not installed"


def scrapy_memory_add(text: str, namespace: str = "scrapy") -> str:
    """Add memory using Scrapy format."""
    full_text = f"[scrapy] {text}"
    return ml.mem_add(full_text, ns=namespace)


def scrapy_memory_search(query: str, namespace: str = "scrapy", k: int = 3) -> list:
    """Search memory using Scrapy query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def scrapy_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[scrapy] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
