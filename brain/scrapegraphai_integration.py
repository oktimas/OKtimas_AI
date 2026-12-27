"""ScrapeGraphAI integration for OKtimas — Web Scraping.

Provides OKtimas-native access to ScrapeGraphAI's web scraping.
"""
from __future__ import annotations

import os
import warnings

_SCRAPEGRAPHAI_AVAILABLE = False
try:
    from scrapegraphai import scrapegraph
    _SCRAPEGRAPHAI_AVAILABLE = True
except Exception:  # optional dep: ImportError + runtime loader errors:
    _SCRAPEGRAPHAI_AVAILABLE = False
    warnings.warn(
        "scrapegraphai not installed." " Install with: pip install scrapegraphai"
    )

from brain import memory_layer as ml


def is_scrapegraphai_available() -> bool:
    """Check if scrapegraphai is available."""
    return _SCRAPEGRAPHAI_AVAILABLE


def get_scrapegraphai_status() -> str:
    """Get status of scrapegraphai integration."""
    if _SCRAPEGRAPHAI_AVAILABLE:
        return "🟡 ScrapeGraphAI available"
    return "⚪ ScrapeGraphAI not installed"


def scrapegraphai_memory_add(text: str, namespace: str = "scrapegraphai") -> str:
    """Add memory using ScrapeGraphAI format."""
    full_text = f"[scrapegraphai] {text}"
    return ml.mem_add(full_text, ns=namespace)


def scrapegraphai_memory_search(query: str, namespace: str = "scrapegraphai", k: int = 3) -> list:
    """Search memory using ScrapeGraphAI query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def scrapegraphai_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[scrapegraphai] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
