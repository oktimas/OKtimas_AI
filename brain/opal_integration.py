"""opal integration for OKTIMAS.

opal (unverified) [1455] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/permitio/opal

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPAL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPAL_ENDPOINT = _val
        break
_OPAL_AVAILABLE = bool(_OPAL_ENDPOINT)
_OPAL_IMPORT_ERROR = None if _OPAL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the opal adapter"
)


_logger = logging.getLogger("oktimas.opal")


def is_opal_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPAL_AVAILABLE


def opal_memory_add(text: str, namespace: str = "opal") -> str:
    """Store a note in the OKTIMAS memory layer under the opal namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opal_memory_search(query: str, namespace: str = "opal", k: int = 3) -> list:
    """Search OKTIMAS memory for opal notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opal_get_info() -> dict:
    """Return opal integration info for discovery/registry."""
    return {
        "name": "opal",
        "repo": "https://github.com/permitio/opal",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPAL_AVAILABLE,
        "load_error": _OPAL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opal_available",
            "opal_memory_add",
            "opal_memory_search",
        ],
    }


__all__ = [
    "is_opal_available",
    "opal_memory_add",
    "opal_memory_search",
    "opal_get_info",
]

if _OPAL_AVAILABLE:
    _logger.info("opal adapter configured")
else:
    _logger.debug("opal adapter not configured")
