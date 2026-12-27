"""Open Deep Research integration for OKtimas.

Provides OKtimas-native access to Open Deep Research.
"""
from __future__ import annotations

import os
import warnings

_OPEND_DEEP_RESEARCH_AVAILABLE = False
try:
    import open_deep_research
    _OPEND_DEEP_RESEARCH_AVAILABLE = True
except Exception:  # optional dep: ImportError + runtime loader errors:
    _OPEND_DEEP_RESEARCH_AVAILABLE = False
    warnings.warn(
        "opendeepresearch not installed." " Install with: pip install opendeepresearch"
    )

from brain import memory_layer as ml


def is_opendeepresearch_available() -> bool:
    """Check if opendeepresearch is available."""
    return _OPEND_DEEP_RESEARCH_AVAILABLE


def get_opendeepresearch_status() -> str:
    """Get status of opendeepresearch integration."""
    if _OPEND_DEEP_RESEARCH_AVAILABLE:
        return "🟡 Open Deep Research available"
    return "⚪ Open Deep Research not installed"


def opendeepresearch_memory_add(text: str, namespace: str = "opendeepresearch") -> str:
    """Add memory using Open Deep Research format."""
    full_text = f"[opendeepresearch] {text}"
    return ml.mem_add(full_text, ns=namespace)


def opendeepresearch_memory_search(query: str, namespace: str = "opendeepresearch", k: int = 3) -> list:
    """Search memory using Open Deep Research query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def opendeepresearch_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[opendeepresearch] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
