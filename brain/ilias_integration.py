"""ILIAS integration for OKTIMAS.

ILIAS (unverified) [1042] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ILIAS-eLearning/ILIAS

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ILIAS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ILIAS_ENDPOINT = _val
        break
_ILIAS_AVAILABLE = bool(_ILIAS_ENDPOINT)
_ILIAS_IMPORT_ERROR = None if _ILIAS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ILIAS adapter"
)


_logger = logging.getLogger("oktimas.ilias")


def is_ilias_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ILIAS_AVAILABLE


def ilias_memory_add(text: str, namespace: str = "ilias") -> str:
    """Store a note in the OKTIMAS memory layer under the ILIAS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ilias_memory_search(query: str, namespace: str = "ilias", k: int = 3) -> list:
    """Search OKTIMAS memory for ILIAS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ilias_get_info() -> dict:
    """Return ILIAS integration info for discovery/registry."""
    return {
        "name": "ILIAS",
        "repo": "https://github.com/ILIAS-eLearning/ILIAS",
        "license": "unverified",
        "kind": "adapter",
        "available": _ILIAS_AVAILABLE,
        "load_error": _ILIAS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ilias_available",
            "ilias_memory_add",
            "ilias_memory_search",
        ],
    }


__all__ = [
    "is_ilias_available",
    "ilias_memory_add",
    "ilias_memory_search",
    "ilias_get_info",
]

if _ILIAS_AVAILABLE:
    _logger.info("ILIAS adapter configured")
else:
    _logger.debug("ILIAS adapter not configured")
