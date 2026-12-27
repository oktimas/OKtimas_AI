"""Supabase integration for OKtimas — Backend as a Service.

Provides OKtimas-native access to Supabase's backend platform.
"""
from __future__ import annotations

import os
import warnings

_SUPABASE_AVAILABLE = False
try:
    import supabase
    _SUPABASE_AVAILABLE = True
except Exception:
    _SUPABASE_AVAILABLE = False
    warnings.warn(
        "supabase not installed. "
        "Install with: pip install supabase"
    )

from brain import memory_layer as ml


def is_supabase_available() -> bool:
    """Check if supabase is available."""
    return _SUPABASE_AVAILABLE


def get_supabase_status() -> str:
    """Get status of supabase integration."""
    if _SUPABASE_AVAILABLE:
        return "🟡 Supabase available"
    return "⚪ Supabase not installed"


def supabase_memory_add(text: str, namespace: str = "supabase") -> str:
    """Add memory using Supabase format."""
    full_text = f"[supabase] {text}"
    return ml.mem_add(full_text, ns=namespace)


def supabase_memory_search(query: str, namespace: str = "supabase", k: int = 3) -> list:
    """Search memory using Supabase query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def supabase_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[supabase] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
