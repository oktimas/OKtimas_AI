"""OpenAI Cookbook integration for OKtimas.

Provides OKtimas-native access to OpenAI Cookbook.
"""
from __future__ import annotations

import os
import warnings

_OPENAI_COOKBOOK_AVAILABLE = False
try:
    import openai_cookbook
    _OPENAI_COOKBOOK_AVAILABLE = True
except Exception:
    _OPENAI_COOKBOOK_AVAILABLE = False
    warnings.warn(
        "openai cookbook not installed. "
        "Install with: pip install openai-cookbook"
    )

from brain import memory_layer as ml


def is_openai_cookbook_available() -> bool:
    """Check if openai cookbook is available."""
    return _OPENAI_COOKBOOK_AVAILABLE


def get_openai_cookbook_status() -> str:
    """Get status of openai cookbook integration."""
    if _OPENAI_COOKBOOK_AVAILABLE:
        return "🟡 OpenAI Cookbook available"
    return "⚪ OpenAI Cookbook not installed"


def openai_cookbook_memory_add(text: str, namespace: str = "openai_cookbook") -> str:
    """Add memory using OpenAI Cookbook format."""
    full_text = f"[openai_cookbook] {text}"
    return ml.mem_add(full_text, ns=namespace)


def openai_cookbook_memory_search(query: str, namespace: str = "openai_cookbook", k: int = 3) -> list:
    """Search memory using OpenAI Cookbook query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def openai_cookbook_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[openai_cookbook] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)


def openai_cookbook_get_info() -> dict:
    """Return OpenAI Cookbook integration info."""
    return {
        "name": "OpenAI Cookbook",
        "repo": "https://github.com/openai/openai-cookbook",
        "license": "MIT",
        "available": _OPENAI_COOKBOOK_AVAILABLE,
        "capabilities": [
            "is_openai_cookbook_available",
            "openai_cookbook_memory_add",
            "openai_cookbook_memory_search",
            "openai_cookbook_record_output",
        ],
    }
