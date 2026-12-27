"""Kubernetes integration for OKtimas — Container orchestration support.

Provides OKtimas-native access to Kubernetes's container orchestration platform.
"""
from __future__ import annotations

import importlib.util as _ilu
import os
import warnings

# Availability is decided with find_spec, NOT by importing the SDK.
# `import kubernetes` costs ~14 s at import time (it pulls the whole client
# library), which alone blew the registry startup budget once the programme
# grew past a few thousand tools.  find_spec answers the same question in ~5 ms;
# the real import happens on first use inside the tool that needs it.
_KUBERNETES_AVAILABLE = _ilu.find_spec("kubernetes") is not None
if not _KUBERNETES_AVAILABLE:
    warnings.warn(
        "kubernetes not installed. "
        "Install with: pip install kubernetes"
    )

from brain import memory_layer as ml


def is_kubernetes_available() -> bool:
    """Check if kubernetes is available."""
    return _KUBERNETES_AVAILABLE


def get_kubernetes_status() -> str:
    """Get status of kubernetes integration."""
    if _KUBERNETES_AVAILABLE:
        return "🟡 Kubernetes available"
    return "⚪ Kubernetes not installed"


def kubernetes_memory_add(text: str, namespace: str = "kubernetes") -> str:
    """Add memory using Kubernetes format."""
    full_text = f"[kubernetes] {text}"
    return ml.mem_add(full_text, ns=namespace)


def kubernetes_memory_search(query: str, namespace: str = "kubernetes", k: int = 3) -> list:
    """Search memory using Kubernetes query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def kubernetes_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[kubernetes] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)