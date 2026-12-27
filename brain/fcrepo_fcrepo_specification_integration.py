"""fcrepo/fcrepo-specification integration for OKTIMAS.

fcrepo/fcrepo-specification (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/fcrepo/fcrepo-specification

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FCREPO_FCREPO_SPECIFICATION_URL',)
_FCREPO_FCREPO_SPECIFICATION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FCREPO_FCREPO_SPECIFICATION_ENDPOINT = _val
        break
_FCREPO_FCREPO_SPECIFICATION_AVAILABLE = bool(_FCREPO_FCREPO_SPECIFICATION_ENDPOINT)
_FCREPO_FCREPO_SPECIFICATION_IMPORT_ERROR = None if _FCREPO_FCREPO_SPECIFICATION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the fcrepo/fcrepo-specification adapter"
)


_logger = logging.getLogger("oktimas.fcrepo_fcrepo_specification")


def is_fcrepo_fcrepo_specification_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FCREPO_FCREPO_SPECIFICATION_AVAILABLE


def fcrepo_fcrepo_specification_memory_add(text: str, namespace: str = "fcrepo_fcrepo_specification") -> str:
    """Store a note in the OKTIMAS memory layer under the fcrepo/fcrepo-specification namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def fcrepo_fcrepo_specification_memory_search(query: str, namespace: str = "fcrepo_fcrepo_specification", k: int = 3) -> list:
    """Search OKTIMAS memory for fcrepo/fcrepo-specification notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def fcrepo_fcrepo_specification_get_info() -> dict:
    """Return fcrepo/fcrepo-specification integration info for discovery/registry."""
    return {
        "name": "fcrepo/fcrepo-specification",
        "repo": "https://github.com/fcrepo/fcrepo-specification",
        "license": "unverified",
        "kind": "adapter",
        "available": _FCREPO_FCREPO_SPECIFICATION_AVAILABLE,
        "load_error": _FCREPO_FCREPO_SPECIFICATION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_fcrepo_fcrepo_specification_available",
            "fcrepo_fcrepo_specification_memory_add",
            "fcrepo_fcrepo_specification_memory_search",
        ],
    }


__all__ = [
    "is_fcrepo_fcrepo_specification_available",
    "fcrepo_fcrepo_specification_memory_add",
    "fcrepo_fcrepo_specification_memory_search",
    "fcrepo_fcrepo_specification_get_info",
]

if _FCREPO_FCREPO_SPECIFICATION_AVAILABLE:
    _logger.info("fcrepo/fcrepo-specification adapter configured")
else:
    _logger.debug("fcrepo/fcrepo-specification adapter not configured")
