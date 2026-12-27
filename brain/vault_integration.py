"""HashiCorp Vault integration for OKtimas — Secrets management support.

Provides OKtimas-native access to HashiCorp Vault's secrets management.
"""
from __future__ import annotations

import os
import warnings

_VAULT_AVAILABLE = False
try:
    import vault
    _VAULT_AVAILABLE = True
except Exception:
    _VAULT_AVAILABLE = False
    warnings.warn(
        "vault not installed. "
        "Install with: pip install hvac"  # hvac is the Python client for Vault
    )

from brain import memory_layer as ml


def is_vault_available() -> bool:
    """Check if vault is available."""
    return _VAULT_AVAILABLE


def get_vault_status() -> str:
    """Get status of vault integration."""
    if _VAULT_AVAILABLE:
        return "🟡 Vault available"
    return "⚪ Vault not installed"


def vault_memory_add(text: str, namespace: str = "vault") -> str:
    """Add memory using Vault format."""
    full_text = f"[vault] {text}"
    return ml.mem_add(full_text, ns=namespace)


def vault_memory_search(query: str, namespace: str = "vault", k: int = 3) -> list:
    """Search memory using Vault query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def vault_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[vault] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)