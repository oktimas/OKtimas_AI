"""Twenty CRM integration for OKtimas — CRM.

Provides OKtimas-native access to Twenty CRM.
"""
from __future__ import annotations

import os
import warnings

_TWENTY_CRM_AVAILABLE = False
try:
    import twenty_crm
    _TWENTY_CRM_AVAILABLE = True
except Exception:
    _TWENTY_CRM_AVAILABLE = False
    warnings.warn(
        "twenty crm not installed. "
        "Install with: pip install twenty-crm"
    )

from brain import memory_layer as ml


def is_twenty_crm_available() -> bool:
    """Check if twenty crm is available."""
    return _TWENTY_CRM_AVAILABLE


def get_twenty_crm_status() -> str:
    """Get status of twenty crm integration."""
    if _TWENTY_CRM_AVAILABLE:
        return "🟡 Twenty CRM available"
    return "⚪ Twenty CRM not installed"


def twenty_crm_memory_add(text: str, namespace: str = "twenty_crm") -> str:
    """Add memory using Twenty CRM format."""
    full_text = f"[twenty_crm] {text}"
    return ml.mem_add(full_text, ns=namespace)


def twenty_crm_memory_search(query: str, namespace: str = "twenty_crm", k: int = 3) -> list:
    """Search memory using Twenty CRM query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def twenty_crm_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[twenty_crm] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
