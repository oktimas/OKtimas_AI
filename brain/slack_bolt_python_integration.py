"""Slack Bolt (Python) integration for OKtimas — Slack app framework support.

Provides OKtimas-native access to Slack Bolt Python framework.
"""
from __future__ import annotations

import os
import warnings

_SLACK_BOLT_PYTHON_AVAILABLE = False
try:
    import slack_bolt
    _SLACK_BOLT_PYTHON_AVAILABLE = True
except Exception:
    _SLACK_BOLT_PYTHON_AVAILABLE = False
    warnings.warn(
        "slack-bolt-python not installed. "
        "Install with: pip install slack-bolt-python"
    )

from brain import memory_layer as ml


def is_slack_bolt_python_available() -> bool:
    """Check if slack-bolt-python is available."""
    return _SLACK_BOLT_PYTHON_AVAILABLE


def get_slack_bolt_python_status() -> str:
    """Get status of slack-bolt-python integration."""
    if _SLACK_BOLT_PYTHON_AVAILABLE:
        return "🟡 Slack Bolt Python available"
    return "⚪ Slack Bolt Python not installed"


def slack_bolt_python_get_info() -> dict:
    """Return Slack Bolt Python integration info for discovery/registry."""
    return {
        "name": "Slack Bolt Python",
        "available": _SLACK_BOLT_PYTHON_AVAILABLE,
        "status": get_slack_bolt_python_status(),
        "capabilities": [
            "is_slack_bolt_python_available",
            "slack_bolt_python_memory_add",
            "slack_bolt_python_memory_search",
            "slack_bolt_python_record_output",
        ],
    }


def slack_bolt_python_memory_add(text: str, namespace: str = "slack_bolt_python") -> str:
    """Add memory using Slack Bolt Python format."""
    full_text = f"[slack_bolt_python] {text}"
    return ml.mem_add(full_text, ns=namespace)


def slack_bolt_python_memory_search(query: str, namespace: str = "slack_bolt_python", k: int = 3) -> list:
    """Search memory using Slack Bolt Python query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def slack_bolt_python_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[slack_bolt_python] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
