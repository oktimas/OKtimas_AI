"""Janus integration for OKTIMAS.

Janus (unverified) [97] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/deepseek-ai/Janus

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JANUS_URL',)
_JANUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JANUS_ENDPOINT = _val
        break
_JANUS_AVAILABLE = bool(_JANUS_ENDPOINT)
_JANUS_IMPORT_ERROR = None if _JANUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Janus adapter"
)


_logger = logging.getLogger("oktimas.janus")


def is_janus_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JANUS_AVAILABLE


def janus_memory_add(text: str, namespace: str = "janus") -> str:
    """Store a note in the OKTIMAS memory layer under the Janus namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def janus_memory_search(query: str, namespace: str = "janus", k: int = 3) -> list:
    """Search OKTIMAS memory for Janus notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def janus_get_info() -> dict:
    """Return Janus integration info for discovery/registry."""
    return {
        "name": "Janus",
        "repo": "https://github.com/deepseek-ai/Janus",
        "license": "unverified",
        "kind": "adapter",
        "available": _JANUS_AVAILABLE,
        "load_error": _JANUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_janus_available",
            "janus_memory_add",
            "janus_memory_search",
        ],
    }


__all__ = [
    "is_janus_available",
    "janus_memory_add",
    "janus_memory_search",
    "janus_get_info",
]

if _JANUS_AVAILABLE:
    _logger.info("Janus adapter configured")
else:
    _logger.debug("Janus adapter not configured")
