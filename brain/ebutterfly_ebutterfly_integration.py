"""ebutterfly/ebutterfly integration for OKTIMAS.

ebutterfly/ebutterfly (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ebutterfly/ebutterfly

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EBUTTERFLY_EBUTTERFLY_URL',)
_EBUTTERFLY_EBUTTERFLY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EBUTTERFLY_EBUTTERFLY_ENDPOINT = _val
        break
_EBUTTERFLY_EBUTTERFLY_AVAILABLE = bool(_EBUTTERFLY_EBUTTERFLY_ENDPOINT)
_EBUTTERFLY_EBUTTERFLY_IMPORT_ERROR = None if _EBUTTERFLY_EBUTTERFLY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ebutterfly/ebutterfly adapter"
)


_logger = logging.getLogger("oktimas.ebutterfly_ebutterfly")


def is_ebutterfly_ebutterfly_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EBUTTERFLY_EBUTTERFLY_AVAILABLE


def ebutterfly_ebutterfly_memory_add(text: str, namespace: str = "ebutterfly_ebutterfly") -> str:
    """Store a note in the OKTIMAS memory layer under the ebutterfly/ebutterfly namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ebutterfly_ebutterfly_memory_search(query: str, namespace: str = "ebutterfly_ebutterfly", k: int = 3) -> list:
    """Search OKTIMAS memory for ebutterfly/ebutterfly notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ebutterfly_ebutterfly_get_info() -> dict:
    """Return ebutterfly/ebutterfly integration info for discovery/registry."""
    return {
        "name": "ebutterfly/ebutterfly",
        "repo": "https://github.com/ebutterfly/ebutterfly",
        "license": "unverified",
        "kind": "adapter",
        "available": _EBUTTERFLY_EBUTTERFLY_AVAILABLE,
        "load_error": _EBUTTERFLY_EBUTTERFLY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ebutterfly_ebutterfly_available",
            "ebutterfly_ebutterfly_memory_add",
            "ebutterfly_ebutterfly_memory_search",
        ],
    }


__all__ = [
    "is_ebutterfly_ebutterfly_available",
    "ebutterfly_ebutterfly_memory_add",
    "ebutterfly_ebutterfly_memory_search",
    "ebutterfly_ebutterfly_get_info",
]

if _EBUTTERFLY_EBUTTERFLY_AVAILABLE:
    _logger.info("ebutterfly/ebutterfly adapter configured")
else:
    _logger.debug("ebutterfly/ebutterfly adapter not configured")
