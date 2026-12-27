"""OpenTelemetry Python integration for OKtimas — Observability support.

Provides OKtimas-native access to OpenTelemetry Python.
"""
from __future__ import annotations

import os
import warnings

_OPENTELEMETRY_PYTHON_AVAILABLE = False
try:
    import opentelemetry
    _OPENTELEMETRY_PYTHON_AVAILABLE = True
except Exception:
    _OPENTELEMETRY_PYTHON_AVAILABLE = False
    warnings.warn(
        "opentelemetry-python not installed. "
        "Install with: pip install opentelemetry-python"
    )

from brain import memory_layer as ml


def is_opentelemetry_python_available() -> bool:
    """Check if opentelemetry-python is available."""
    return _OPENTELEMETRY_PYTHON_AVAILABLE


def get_opentelemetry_python_status() -> str:
    """Get status of opentelemetry-python integration."""
    if _OPENTELEMETRY_PYTHON_AVAILABLE:
        return "🟡 OpenTelemetry Python available"
    return "⚪ OpenTelemetry Python not installed"


def opentelemetry_python_get_info() -> dict:
    """Return Opentelemetry Python integration info for discovery/registry."""
    return {
        "name": "Opentelemetry Python",
        "available": _OPENTELEMETRY_PYTHON_AVAILABLE,
        "status": get_opentelemetry_python_status(),
        "capabilities": [
            "is_opentelemetry_python_available",
            "opentelemetry_python_memory_add",
            "opentelemetry_python_memory_search",
            "opentelemetry_python_record_output",
        ],
    }


def opentelemetry_python_memory_add(text: str, namespace: str = "opentelemetry_python") -> str:
    """Add memory using OpenTelemetry Python format."""
    full_text = f"[opentelemetry_python] {text}"
    return ml.mem_add(full_text, ns=namespace)


def opentelemetry_python_memory_search(query: str, namespace: str = "opentelemetry_python", k: int = 3) -> list:
    """Search memory using OpenTelemetry Python query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def opentelemetry_python_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[opentelemetry_python] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
