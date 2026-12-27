"""Mem0 integration for OKtimas — Memory layer support.

Provides OKtimas-native access to Mem0's personal memory layer for AI agents.
"""
from __future__ import annotations

import os
import warnings

_MEM0_AVAILABLE = False
try:
    import mem0
    _MEM0_AVAILABLE = True
except Exception:
    _MEM0_AVAILABLE = False
    warnings.warn(
        "mem0 not installed. "
        "Install with: pip install mem0"
    )

from brain import memory_layer as ml


def is_mem0_available() -> bool:
    """Check if mem0 is available in the current environment."""
    return _MEM0_AVAILABLE


def get_mem0_status() -> str:
    """Get status of mem0 integration."""
    if _MEM0_AVAILABLE:
        return "🟡 Mem0 available"
    return "⚪ Mem0 not installed"


def mem0_memory_add(text: str, namespace: str = "mem0") -> str:
    """Add memory using Mem0 format, but stored in OKTIMAS memory layer."""
    full_text = f"[mem0] {text}"
    return ml.mem_add(full_text, ns=namespace)


def mem0_memory_search(query: str, namespace: str = "mem0", k: int = 3) -> list:
    """Search memory using Mem0 query format, using OKTIMAS memory layer."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def mem0_get_info() -> dict:
    """Discovery metadata for the Mem0 integration (registry contract)."""
    return {
        "name": "Mem0",
        "available": _MEM0_AVAILABLE if "_MEM0_AVAILABLE" in globals() else False,
        "namespace": "mem0",
        "source": "mem0ai/mem0",
        "repo": "https://github.com/mem0ai/mem0",
        "license": "Apache-2.0",
        "capabilities": ["is_mem0_available", "create_mem0_config",
                         "mem0_memory_add", "mem0_memory_search"],
    }


def create_mem0_config(user_id: str | None = None, **kwargs):
    """Build a Mem0-compatible config dict; None when mem0 is not installed."""
    if not _MEM0_AVAILABLE:
        return None
    cfg = {"namespace": kwargs.pop("namespace", "mem0"),
           "salience": bool(kwargs.pop("salience", True))}
    if user_id:
        cfg["user_id"] = user_id
    cfg.update(kwargs)
    return cfg


def mem0_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall (empire kernel compatible)."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[mem0] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)