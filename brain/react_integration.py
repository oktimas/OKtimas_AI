"""React integration for OKtimas — JavaScript UI framework support.

Provides OKtimas-native access to React's UI framework.
"""
from __future__ import annotations

import os
import warnings

_REACT_AVAILABLE = False
try:
    import react
    _REACT_AVAILABLE = True
except Exception:
    _REACT_AVAILABLE = False
    warnings.warn(
        "react not installed. "
        "Install with: pip install react"
    )

from brain import memory_layer as ml


def is_react_available() -> bool:
    """Check if react is available."""
    return _REACT_AVAILABLE


def get_react_status() -> str:
    """Get status of react integration."""
    if _REACT_AVAILABLE:
        return "🟡 React available"
    return "⚪ React not installed"


def react_get_info() -> dict:
    """Return ReAct integration info for discovery/registry."""
    return {
        "name": "ReAct",
        "repo": "https://github.com/ysymyth/react",
        "license": "MIT",
        "available": _REACT_AVAILABLE,
        "status": get_react_status(),
        "capabilities": [
            "is_react_available",
            "react_memory_add",
            "react_memory_search",
            "react_record_output",
        ],
        "note": "Reasoning+Acting loop memory; native pattern brain/agent patterns "
                "ke sath kaam karta hai, SDK ke bina bhi.",
    }


def react_memory_add(text: str, namespace: str = "react") -> str:
    """Add memory using React format."""
    full_text = f"[react] {text}"
    return ml.mem_add(full_text, ns=namespace)


def react_memory_search(query: str, namespace: str = "react", k: int = 3) -> list:
    """Search memory using React query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def react_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[react] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)