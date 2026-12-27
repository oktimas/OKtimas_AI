"""Cal.com integration for OKtimas — Scheduling.

Provides OKtimas-native access to Cal.com's scheduling platform.
"""
from __future__ import annotations

import os
import warnings

_CAL_COM_AVAILABLE = False
try:
    import cal_com
    _CAL_COM_AVAILABLE = True
except Exception:
    _CAL_COM_AVAILABLE = False
    warnings.warn(
        "cal.com not installed. "
        "Install with: pip install cal-com"
    )

from brain import memory_layer as ml


def is_cal_com_available() -> bool:
    """Check if cal.com is available."""
    return _CAL_COM_AVAILABLE


def get_cal_com_status() -> str:
    """Get status of cal.com integration."""
    if _CAL_COM_AVAILABLE:
        return "🟡 Cal.com available"
    return "⚪ Cal.com not installed"


def cal_com_memory_add(text: str, namespace: str = "cal_com") -> str:
    """Add memory using Cal.com format."""
    full_text = f"[cal_com] {text}"
    return ml.mem_add(full_text, ns=namespace)


def cal_com_memory_search(query: str, namespace: str = "cal_com", k: int = 3) -> list:
    """Search memory using Cal.com query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def cal_com_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[cal_com] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
