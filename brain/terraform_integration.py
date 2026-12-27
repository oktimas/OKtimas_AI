"""Terraform integration for OKtimas — Infrastructure as code support.

Provides OKtimas-native access to Terraform's infrastructure as code platform.
"""
from __future__ import annotations

import os
import warnings

_TERRAFORM_AVAILABLE = False
try:
    import terraform
    _TERRAFORM_AVAILABLE = True
except Exception:
    _TERRAFORM_AVAILABLE = False
    warnings.warn(
        "terraform not installed. "
        "Install with: pip install terraform"
    )

from brain import memory_layer as ml


def is_terraform_available() -> bool:
    """Check if terraform is available."""
    return _TERRAFORM_AVAILABLE


def get_terraform_status() -> str:
    """Get status of terraform integration."""
    if _TERRAFORM_AVAILABLE:
        return "🟡 Terraform available"
    return "⚪ Terraform not installed"


def terraform_memory_add(text: str, namespace: str = "terraform") -> str:
    """Add memory using Terraform format."""
    full_text = f"[terraform] {text}"
    return ml.mem_add(full_text, ns=namespace)


def terraform_memory_search(query: str, namespace: str = "terraform", k: int = 3) -> list:
    """Search memory using Terraform query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def terraform_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[terraform] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)