"""pytest integration for OKtimas — Testing support.

Provides OKtimas-native access to pytest's testing framework.
"""
from __future__ import annotations

import os
import warnings

_PYTEST_AVAILABLE = False
try:
    import pytest
    _PYTEST_AVAILABLE = True
except Exception:
    _PYTEST_AVAILABLE = False
    warnings.warn(
        "pytest not installed. "
        "Install with: pip install pytest"
    )

from brain import memory_layer as ml


def is_pytest_available() -> bool:
    """Check if pytest is available."""
    return _PYTEST_AVAILABLE


def get_pytest_status() -> str:
    """Get status of pytest integration."""
    if _PYTEST_AVAILABLE:
        return "🟡 pytest available"
    return "⚪ pytest not installed"


def pytest_memory_add(text: str, namespace: str = "pytest") -> str:
    """Add memory using pytest format."""
    full_text = f"[pytest] {text}"
    return ml.mem_add(full_text, ns=namespace)


def pytest_memory_search(query: str, namespace: str = "pytest", k: int = 3) -> list:
    """Search memory using pytest query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def pytest_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[pytest] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)