"""Coze Loop integration for OKTIMAS.

Coze Loop (unverified) [307] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/coze-dev/coze-loop

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COZE_LOOP_URL',)
_COZE_LOOP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COZE_LOOP_ENDPOINT = _val
        break
_COZE_LOOP_AVAILABLE = bool(_COZE_LOOP_ENDPOINT)
_COZE_LOOP_IMPORT_ERROR = None if _COZE_LOOP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Coze Loop adapter"
)


_logger = logging.getLogger("oktimas.coze_loop")


def is_coze_loop_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COZE_LOOP_AVAILABLE


def coze_loop_memory_add(text: str, namespace: str = "coze_loop") -> str:
    """Store a note in the OKTIMAS memory layer under the Coze Loop namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def coze_loop_memory_search(query: str, namespace: str = "coze_loop", k: int = 3) -> list:
    """Search OKTIMAS memory for Coze Loop notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def coze_loop_get_info() -> dict:
    """Return Coze Loop integration info for discovery/registry."""
    return {
        "name": "Coze Loop",
        "repo": "https://github.com/coze-dev/coze-loop",
        "license": "unverified",
        "kind": "adapter",
        "available": _COZE_LOOP_AVAILABLE,
        "load_error": _COZE_LOOP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_coze_loop_available",
            "coze_loop_memory_add",
            "coze_loop_memory_search",
        ],
    }


__all__ = [
    "is_coze_loop_available",
    "coze_loop_memory_add",
    "coze_loop_memory_search",
    "coze_loop_get_info",
]

if _COZE_LOOP_AVAILABLE:
    _logger.info("Coze Loop adapter configured")
else:
    _logger.debug("Coze Loop adapter not configured")
