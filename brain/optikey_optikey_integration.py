"""OptiKey/OptiKey integration for OKTIMAS.

OptiKey/OptiKey (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OptiKey/OptiKey

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPTIKEY_OPTIKEY_URL',)
_OPTIKEY_OPTIKEY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPTIKEY_OPTIKEY_ENDPOINT = _val
        break
_OPTIKEY_OPTIKEY_AVAILABLE = bool(_OPTIKEY_OPTIKEY_ENDPOINT)
_OPTIKEY_OPTIKEY_IMPORT_ERROR = None if _OPTIKEY_OPTIKEY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OptiKey/OptiKey adapter"
)


_logger = logging.getLogger("oktimas.optikey_optikey")


def is_optikey_optikey_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPTIKEY_OPTIKEY_AVAILABLE


def optikey_optikey_memory_add(text: str, namespace: str = "optikey_optikey") -> str:
    """Store a note in the OKTIMAS memory layer under the OptiKey/OptiKey namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def optikey_optikey_memory_search(query: str, namespace: str = "optikey_optikey", k: int = 3) -> list:
    """Search OKTIMAS memory for OptiKey/OptiKey notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def optikey_optikey_get_info() -> dict:
    """Return OptiKey/OptiKey integration info for discovery/registry."""
    return {
        "name": "OptiKey/OptiKey",
        "repo": "https://github.com/OptiKey/OptiKey",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPTIKEY_OPTIKEY_AVAILABLE,
        "load_error": _OPTIKEY_OPTIKEY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_optikey_optikey_available",
            "optikey_optikey_memory_add",
            "optikey_optikey_memory_search",
        ],
    }


__all__ = [
    "is_optikey_optikey_available",
    "optikey_optikey_memory_add",
    "optikey_optikey_memory_search",
    "optikey_optikey_get_info",
]

if _OPTIKEY_OPTIKEY_AVAILABLE:
    _logger.info("OptiKey/OptiKey adapter configured")
else:
    _logger.debug("OptiKey/OptiKey adapter not configured")
