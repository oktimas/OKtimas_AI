"""Anthropic Cookbook integration for OKtimas.

Provides OKtimas-native access to Anthropic Cookbook.
"""
from __future__ import annotations

import os
import warnings

_ANTHROPIC_COOKBOOK_AVAILABLE = False
try:
    import anthropic_cookbook
    _ANTHROPIC_COOKBOOK_AVAILABLE = True
except Exception:
    _ANTHROPIC_COOKBOOK_AVAILABLE = False
    warnings.warn(
        "anthropic cookbook not installed. "
        "Install with: pip install anthropic-cookbook"
    )

from brain import memory_layer as ml


def is_anthropic_cookbook_available() -> bool:
    """Check if anthropic cookbook is available."""
    return _ANTHROPIC_COOKBOOK_AVAILABLE


def get_anthropic_cookbook_status() -> str:
    """Get status of anthropic cookbook integration."""
    if _ANTHROPIC_COOKBOOK_AVAILABLE:
        return "🟡 Anthropic Cookbook available"
    return "⚪ Anthropic Cookbook not installed"


def anthropic_cookbook_memory_add(text: str, namespace: str = "anthropic_cookbook") -> str:
    """Add memory using Anthropic Cookbook format."""
    full_text = f"[anthropic_cookbook] {text}"
    return ml.mem_add(full_text, ns=namespace)


def anthropic_cookbook_memory_search(query: str, namespace: str = "anthropic_cookbook", k: int = 3) -> list:
    """Search memory using Anthropic Cookbook query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def anthropic_cookbook_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[anthropic_cookbook] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)


def anthropic_cookbook_get_info() -> dict:
    """Return Anthropic Cookbook integration info."""
    return {
        "name": "Anthropic Cookbook",
        "repo": "https://github.com/anthropics/claude-cookbooks",
        "license": "MIT",
        "available": _ANTHROPIC_COOKBOOK_AVAILABLE,
        "capabilities": [
            "is_anthropic_cookbook_available",
            "anthropic_cookbook_memory_add",
            "anthropic_cookbook_memory_search",
            "anthropic_cookbook_record_output",
        ],
    }
