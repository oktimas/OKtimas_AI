"""Frappe Helpdesk integration for OKtimas — Customer Support.

Provides OKtimas-native access to Frappe Helpdesk.
"""
from __future__ import annotations

import os
import warnings

_FRAPPE_HELPDESK_AVAILABLE = False
try:
    import frappe_helpdesk
    _FRAPPE_HELPDESK_AVAILABLE = True
except Exception:
    _FRAPPE_HELPDESK_AVAILABLE = False
    warnings.warn(
        "frappe helpdesk not installed. "
        "Install with: pip install frappe-helpdesk"
    )

from brain import memory_layer as ml


def is_frappe_helpdesk_available() -> bool:
    """Check if frappe helpdesk is available."""
    return _FRAPPE_HELPDESK_AVAILABLE


def get_frappe_helpdesk_status() -> str:
    """Get status of frappe helpdesk integration."""
    if _FRAPPE_HELPDESK_AVAILABLE:
        return "🟡 Frappe Helpdesk available"
    return "⚪ Frappe Helpdesk not installed"


def frappe_helpdesk_memory_add(text: str, namespace: str = "frappe_helpdesk") -> str:
    """Add memory using Frappe Helpdesk format."""
    full_text = f"[frappe_helpdesk] {text}"
    return ml.mem_add(full_text, ns=namespace)


def frappe_helpdesk_memory_search(query: str, namespace: str = "frappe_helpdesk", k: int = 3) -> list:
    """Search memory using Frappe Helpdesk query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def frappe_helpdesk_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[frappe_helpdesk] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
