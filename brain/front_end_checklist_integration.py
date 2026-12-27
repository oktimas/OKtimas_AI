"""Front-End-Checklist integration for OKTIMAS.

Front-End-Checklist (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/thedaviddias/front-end-checklist

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FRONT_END_CHECKLIST_URL',)
_FRONT_END_CHECKLIST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FRONT_END_CHECKLIST_ENDPOINT = _val
        break
_FRONT_END_CHECKLIST_AVAILABLE = bool(_FRONT_END_CHECKLIST_ENDPOINT)
_FRONT_END_CHECKLIST_IMPORT_ERROR = None if _FRONT_END_CHECKLIST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Front-End-Checklist adapter"
)


_logger = logging.getLogger("oktimas.front_end_checklist")


def is_front_end_checklist_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FRONT_END_CHECKLIST_AVAILABLE


def front_end_checklist_memory_add(text: str, namespace: str = "front_end_checklist") -> str:
    """Store a note in the OKTIMAS memory layer under the Front-End-Checklist namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def front_end_checklist_memory_search(query: str, namespace: str = "front_end_checklist", k: int = 3) -> list:
    """Search OKTIMAS memory for Front-End-Checklist notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def front_end_checklist_get_info() -> dict:
    """Return Front-End-Checklist integration info for discovery/registry."""
    return {
        "name": "Front-End-Checklist",
        "repo": "https://github.com/thedaviddias/front-end-checklist",
        "license": "unverified",
        "kind": "adapter",
        "available": _FRONT_END_CHECKLIST_AVAILABLE,
        "load_error": _FRONT_END_CHECKLIST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_front_end_checklist_available",
            "front_end_checklist_memory_add",
            "front_end_checklist_memory_search",
        ],
    }


__all__ = [
    "is_front_end_checklist_available",
    "front_end_checklist_memory_add",
    "front_end_checklist_memory_search",
    "front_end_checklist_get_info",
]

if _FRONT_END_CHECKLIST_AVAILABLE:
    _logger.info("Front-End-Checklist adapter configured")
else:
    _logger.debug("Front-End-Checklist adapter not configured")
