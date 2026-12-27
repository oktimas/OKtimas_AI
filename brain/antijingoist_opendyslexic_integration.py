"""antijingoist/opendyslexic integration for OKTIMAS.

antijingoist/opendyslexic (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/antijingoist/opendyslexic

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ANTIJINGOIST_OPENDYSLEXIC_URL',)
_ANTIJINGOIST_OPENDYSLEXIC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ANTIJINGOIST_OPENDYSLEXIC_ENDPOINT = _val
        break
_ANTIJINGOIST_OPENDYSLEXIC_AVAILABLE = bool(_ANTIJINGOIST_OPENDYSLEXIC_ENDPOINT)
_ANTIJINGOIST_OPENDYSLEXIC_IMPORT_ERROR = None if _ANTIJINGOIST_OPENDYSLEXIC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the antijingoist/opendyslexic adapter"
)


_logger = logging.getLogger("oktimas.antijingoist_opendyslexic")


def is_antijingoist_opendyslexic_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ANTIJINGOIST_OPENDYSLEXIC_AVAILABLE


def antijingoist_opendyslexic_memory_add(text: str, namespace: str = "antijingoist_opendyslexic") -> str:
    """Store a note in the OKTIMAS memory layer under the antijingoist/opendyslexic namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def antijingoist_opendyslexic_memory_search(query: str, namespace: str = "antijingoist_opendyslexic", k: int = 3) -> list:
    """Search OKTIMAS memory for antijingoist/opendyslexic notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def antijingoist_opendyslexic_get_info() -> dict:
    """Return antijingoist/opendyslexic integration info for discovery/registry."""
    return {
        "name": "antijingoist/opendyslexic",
        "repo": "https://github.com/antijingoist/opendyslexic",
        "license": "unverified",
        "kind": "adapter",
        "available": _ANTIJINGOIST_OPENDYSLEXIC_AVAILABLE,
        "load_error": _ANTIJINGOIST_OPENDYSLEXIC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_antijingoist_opendyslexic_available",
            "antijingoist_opendyslexic_memory_add",
            "antijingoist_opendyslexic_memory_search",
        ],
    }


__all__ = [
    "is_antijingoist_opendyslexic_available",
    "antijingoist_opendyslexic_memory_add",
    "antijingoist_opendyslexic_memory_search",
    "antijingoist_opendyslexic_get_info",
]

if _ANTIJINGOIST_OPENDYSLEXIC_AVAILABLE:
    _logger.info("antijingoist/opendyslexic adapter configured")
else:
    _logger.debug("antijingoist/opendyslexic adapter not configured")
