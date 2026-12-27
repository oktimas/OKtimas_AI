"""Suricata integration for OKtimas — Network Threat Detection.

Provides OKtimas-native access to Suricata network threat detection.
"""
from __future__ import annotations

import os
import warnings

_SURICATA_AVAILABLE = False
try:
    import suricata
    _SURICATA_AVAILABLE = True
except Exception:
    _SURICATA_AVAILABLE = False
    warnings.warn(
        "suricata not installed. "
        "Install with: pip install suricata"
    )

from brain import memory_layer as ml


def is_suricata_available() -> bool:
    """Check if suricata is available."""
    return _SURICATA_AVAILABLE


def get_suricata_status() -> str:
    """Get status of suricata integration."""
    if _SURICATA_AVAILABLE:
        return "🟡 Suricata available"
    return "⚪ Suricata not installed"


def suricata_memory_add(text: str, namespace: str = "suricata") -> str:
    """Add memory using Suricata format."""
    full_text = f"[suricata] {text}"
    return ml.mem_add(full_text, ns=namespace)


def suricata_memory_search(query: str, namespace: str = "suricata", k: int = 3) -> list:
    """Search memory using Suricata query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def suricata_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[suricata] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)