"""Open WebUI integration for OKtimas — Web UI framework support.

Provides OKtimas-native access to Open WebUI's web interface framework.
"""
from __future__ import annotations

import os
import warnings

_OPEN_WEBUI_AVAILABLE = False
try:
    import open_webui
    _OPEN_WEBUI_AVAILABLE = True
except Exception:
    _OPEN_WEBUI_AVAILABLE = False
    warnings.warn(
        "open-webui not installed. "
        "Install with: pip install open-webui"
    )

from brain import memory_layer as ml


def is_open_webui_available() -> bool:
    """Check if open-webui is available."""
    return _OPEN_WEBUI_AVAILABLE


def get_open_webui_status() -> str:
    """Get status of open-webui integration."""
    if _OPEN_WEBUI_AVAILABLE:
        return "🟡 Open WebUI available"
    return "⚪ Open WebUI not installed"


def open_webui_get_info() -> dict:
    """Return Open WebUI integration info for discovery/registry."""
    return {
        "name": "Open WebUI",
        "repo": "https://github.com/open-webui/open-webui",
        "license": "BSD-3-Clause",
        "available": _OPEN_WEBUI_AVAILABLE,
        "status": get_open_webui_status(),
        "capabilities": [
            "is_open_webui_available",
            "open_webui_memory_add",
            "open_webui_memory_search",
            "open_webui_record_output",
        ],
    }


def open_webui_memory_add(text: str, namespace: str = "open_webui") -> str:
    """Add memory using Open WebUI format."""
    full_text = f"[open_webui] {text}"
    return ml.mem_add(full_text, ns=namespace)


def open_webui_memory_search(query: str, namespace: str = "open_webui", k: int = 3) -> list:
    """Search memory using Open WebUI query format."""
    text = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (text or "").splitlines():
        if line.strip().startswith("M-"):  # type: ignore[attr-defined]
            body = line.split(": ", 1)[-1]
            rows.append({"text": body})
    return rows


def open_webui_record_output(agent_label: str, task: str, output: str) -> None:
    """Record output for cross-agent recall."""
    if not output or not output.strip():
        return
    from brain import empire_kernel as ek
    summary = f"[open_webui] {agent_label} on '{task[:80]}': {output[:300]}"
    ek.record_output(agent_label, task, summary)
