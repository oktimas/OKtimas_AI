"""PostHog integration for OKtimas — Product Analytics.

Provides OKtimas-native access to PostHog's product analytics.
"""
from __future__ import annotations

import importlib.util as _ilu

import os
import warnings

_POSTHOG_AVAILABLE = _ilu.find_spec("posthog") is not None
if not _POSTHOG_AVAILABLE:
    warnings.warn(
        "posthog not installed. "
        "Install with: pip install posthog"
    )

from brain import memory_layer as ml


def is_posthog_available() -> bool:
    """Check if posthog is available."""
    return _POSTHOG_AVAILABLE


def get_posthog_status() -> str:
    """Get status of posthog integration."""
    if _POSTHOG_AVAILABLE:
        return "🟡 PostHog available"
    return "⚪ PostHog not installed"


def posthog_memory_add(text: str, namespace: str = "posthog") -> str:
    """Add memory using PostHog format."""
    full_text = f"[posthog] {text}"
    return ml.mem_add(full_text, ns=namespace)


def posthog_memory_search(query: str, namespace: str = "posthog", k: int = 3) -> list:
    """Search memory using PostHog query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def posthog_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[posthog] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
