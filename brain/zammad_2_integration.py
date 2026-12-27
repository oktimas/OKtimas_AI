"""Zammad integration for OKTIMAS.

Zammad (unverified) [1209] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zammad/zammad

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ZAMMAD_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZAMMAD_2_ENDPOINT = _val
        break
_ZAMMAD_2_AVAILABLE = bool(_ZAMMAD_2_ENDPOINT)
_ZAMMAD_2_IMPORT_ERROR = None if _ZAMMAD_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Zammad adapter"
)


_logger = logging.getLogger("oktimas.zammad_2")


def is_zammad_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZAMMAD_2_AVAILABLE


def zammad_2_memory_add(text: str, namespace: str = "zammad_2") -> str:
    """Store a note in the OKTIMAS memory layer under the Zammad namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zammad_2_memory_search(query: str, namespace: str = "zammad_2", k: int = 3) -> list:
    """Search OKTIMAS memory for Zammad notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zammad_2_get_info() -> dict:
    """Return Zammad integration info for discovery/registry."""
    return {
        "name": "Zammad",
        "repo": "https://github.com/zammad/zammad",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZAMMAD_2_AVAILABLE,
        "load_error": _ZAMMAD_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zammad_2_available",
            "zammad_2_memory_add",
            "zammad_2_memory_search",
        ],
    }


__all__ = [
    "is_zammad_2_available",
    "zammad_2_memory_add",
    "zammad_2_memory_search",
    "zammad_2_get_info",
]

if _ZAMMAD_2_AVAILABLE:
    _logger.info("Zammad adapter configured")
else:
    _logger.debug("Zammad adapter not configured")
