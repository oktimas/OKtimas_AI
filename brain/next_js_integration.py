"""Next.js integration for OKtimas — React Framework.

Provides OKtimas-native access to Next.js's React framework.
"""
from __future__ import annotations

import os
import warnings

_NEXT_JS_AVAILABLE = False
try:
    import nextjs
    _NEXT_JS_AVAILABLE = True
except Exception:
    _NEXT_JS_AVAILABLE = False
    warnings.warn(
        "next.js not installed. "
        "Install with: pip install next"
    )

from brain import memory_layer as ml


def is_next_js_available() -> bool:
    """Check if next.js is available."""
    return _NEXT_JS_AVAILABLE


def get_next_js_status() -> str:
    """Get status of next.js integration."""
    if _NEXT_JS_AVAILABLE:
        return "🟡 Next.js available"
    return "⚪ Next.js not installed"


def next_js_memory_add(text: str, namespace: str = "next_js") -> str:
    """Add memory using Next.js format."""
    full_text = f"[next_js] {text}"
    return ml.mem_add(full_text, ns=namespace)


def next_js_memory_search(query: str, namespace: str = "next_js", k: int = 3) -> list:
    """Search memory using Next.js query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def next_js_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[next_js] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
