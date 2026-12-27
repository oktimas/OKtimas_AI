"""Apache NiFi integration for OKtimas — Data Integration.

Provides OKtimas-native access to Apache NiFi's data integration.
"""
from __future__ import annotations

import os
import warnings

_APACHE_NIFI_AVAILABLE = False
try:
    import apache_nifi_utils
    _APACHE_NIFI_AVAILABLE = True
except Exception:  # optional dep: ImportError + runtime loader errors:
    _APACHE_NIFI_AVAILABLE = False
    warnings.warn(
        "apache nifi not installed. "
        "Install with: pip install apache-nifi-utils"
    )

from brain import memory_layer as ml


def is_apache_nifi_available() -> bool:
    """Check if apache nifi is available."""
    return _APACHE_NIFI_AVAILABLE


def get_apache_nifi_status() -> str:
    """Get status of apache nifi integration."""
    if _APACHE_NIFI_AVAILABLE:
        return "🟡 Apache NiFi available"
    return "⚪ Apache NiFi not installed"


def apache_nifi_memory_add(text: str, namespace: str = "apache_nifi") -> str:
    """Add memory using Apache NiFi format."""
    full_text = f"[apache_nifi] {text}"
    return ml.mem_add(full_text, ns=namespace)


def apache_nifi_memory_search(query: str, namespace: str = "apache_nifi", k: int = 3) -> list:
    """Search memory using Apache NiFi query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def apache_nifi_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[apache_nifi] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
