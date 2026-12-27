"""Qbot integration for OKTIMAS.

Qbot (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/UFund-Me/Qbot

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('QBOT_URL',)
_QBOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _QBOT_ENDPOINT = _val
        break
_QBOT_AVAILABLE = bool(_QBOT_ENDPOINT)
_QBOT_IMPORT_ERROR = None if _QBOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Qbot adapter"
)


_logger = logging.getLogger("oktimas.qbot")


def is_qbot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _QBOT_AVAILABLE


def qbot_memory_add(text: str, namespace: str = "qbot") -> str:
    """Store a note in the OKTIMAS memory layer under the Qbot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def qbot_memory_search(query: str, namespace: str = "qbot", k: int = 3) -> list:
    """Search OKTIMAS memory for Qbot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def qbot_get_info() -> dict:
    """Return Qbot integration info for discovery/registry."""
    return {
        "name": "Qbot",
        "repo": "https://github.com/UFund-Me/Qbot",
        "license": "unverified",
        "kind": "adapter",
        "available": _QBOT_AVAILABLE,
        "load_error": _QBOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_qbot_available",
            "qbot_memory_add",
            "qbot_memory_search",
        ],
    }


__all__ = [
    "is_qbot_available",
    "qbot_memory_add",
    "qbot_memory_search",
    "qbot_get_info",
]

if _QBOT_AVAILABLE:
    _logger.info("Qbot adapter configured")
else:
    _logger.debug("Qbot adapter not configured")
