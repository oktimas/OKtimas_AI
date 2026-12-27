"""ai-goofish-monitor integration for OKTIMAS.

ai-goofish-monitor (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Usagi-org/ai-goofish-monitor

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AI_GOOFISH_MONITOR_URL',)
_AI_GOOFISH_MONITOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AI_GOOFISH_MONITOR_ENDPOINT = _val
        break
_AI_GOOFISH_MONITOR_AVAILABLE = bool(_AI_GOOFISH_MONITOR_ENDPOINT)
_AI_GOOFISH_MONITOR_IMPORT_ERROR = None if _AI_GOOFISH_MONITOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ai-goofish-monitor adapter"
)


_logger = logging.getLogger("oktimas.ai_goofish_monitor")


def is_ai_goofish_monitor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AI_GOOFISH_MONITOR_AVAILABLE


def ai_goofish_monitor_memory_add(text: str, namespace: str = "ai_goofish_monitor") -> str:
    """Store a note in the OKTIMAS memory layer under the ai-goofish-monitor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ai_goofish_monitor_memory_search(query: str, namespace: str = "ai_goofish_monitor", k: int = 3) -> list:
    """Search OKTIMAS memory for ai-goofish-monitor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ai_goofish_monitor_get_info() -> dict:
    """Return ai-goofish-monitor integration info for discovery/registry."""
    return {
        "name": "ai-goofish-monitor",
        "repo": "https://github.com/Usagi-org/ai-goofish-monitor",
        "license": "unverified",
        "kind": "adapter",
        "available": _AI_GOOFISH_MONITOR_AVAILABLE,
        "load_error": _AI_GOOFISH_MONITOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ai_goofish_monitor_available",
            "ai_goofish_monitor_memory_add",
            "ai_goofish_monitor_memory_search",
        ],
    }


__all__ = [
    "is_ai_goofish_monitor_available",
    "ai_goofish_monitor_memory_add",
    "ai_goofish_monitor_memory_search",
    "ai_goofish_monitor_get_info",
]

if _AI_GOOFISH_MONITOR_AVAILABLE:
    _logger.info("ai-goofish-monitor adapter configured")
else:
    _logger.debug("ai-goofish-monitor adapter not configured")
