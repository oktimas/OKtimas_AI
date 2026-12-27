"""gantt integration for OKTIMAS.

gantt (license MIT) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/frappe/gantt

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GANTT_URL',)
_GANTT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GANTT_ENDPOINT = _val
        break
_GANTT_AVAILABLE = bool(_GANTT_ENDPOINT)
_GANTT_IMPORT_ERROR = None if _GANTT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gantt adapter"
)


_logger = logging.getLogger("oktimas.gantt")


def is_gantt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GANTT_AVAILABLE


def gantt_memory_add(text: str, namespace: str = "gantt") -> str:
    """Store a note in the OKTIMAS memory layer under the gantt namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gantt_memory_search(query: str, namespace: str = "gantt", k: int = 3) -> list:
    """Search OKTIMAS memory for gantt notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gantt_get_info() -> dict:
    """Return gantt integration info for discovery/registry."""
    return {
        "name": "gantt",
        "repo": "https://github.com/frappe/gantt",
        "license": "unverified",
        "kind": "adapter",
        "available": _GANTT_AVAILABLE,
        "load_error": _GANTT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gantt_available",
            "gantt_memory_add",
            "gantt_memory_search",
        ],
    }


__all__ = [
    "is_gantt_available",
    "gantt_memory_add",
    "gantt_memory_search",
    "gantt_get_info",
]

if _GANTT_AVAILABLE:
    _logger.info("gantt adapter configured")
else:
    _logger.debug("gantt adapter not configured")
