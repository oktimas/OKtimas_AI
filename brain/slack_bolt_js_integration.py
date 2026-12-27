"""Slack Bolt (JS) integration for OKtimas — Slack app framework support.

Provides OKtimas-native access to Slack Bolt JavaScript framework.
"""
from __future__ import annotations

import os
import warnings

_SLACK_BOLT_JS_AVAILABLE = False
try:
    import slack_bolt_js
    _SLACK_BOLT_JS_AVAILABLE = True
except Exception:
    _SLACK_BOLT_JS_AVAILABLE = False
    warnings.warn(
        "slack-bolt-js not installed. "
        "Install with: npm install slack-bolt-js"
    )

from brain import memory_layer as ml


def is_slack_bolt_js_available() -> bool:
    """Check if slack-bolt-js is available."""
    return _SLACK_BOLT_JS_AVAILABLE


def get_slack_bolt_js_status() -> str:
    """Get status of slack-bolt-js integration."""
    if _SLACK_BOLT_JS_AVAILABLE:
        return "🟡 Slack Bolt JS available"
    return "⚪ Slack Bolt JS not installed"


def slack_bolt_js_get_info() -> dict:
    """Return Slack Bolt Js integration info for discovery/registry."""
    return {
        "name": "Slack Bolt Js",
        "available": _SLACK_BOLT_JS_AVAILABLE,
        "status": get_slack_bolt_js_status(),
        "capabilities": [
            "is_slack_bolt_js_available",
            "slack_bolt_js_memory_add",
            "slack_bolt_js_memory_search",
            "slack_bolt_js_record_output",
        ],
    }


def slack_bolt_js_memory_add(text: str, namespace: str = "slack_bolt_js") -> str:
    """Add memory using Slack Bolt JS format."""
    full_text = f"[slack_bolt_js] {text}"
    return ml.mem_add(full_text, ns=namespace)


def slack_bolt_js_memory_search(query: str, namespace: str = "slack_bolt_js", k: int = 3) -> list:
    """Search memory using Slack Bolt JS query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def slack_bolt_js_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[slack_bolt_js] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
