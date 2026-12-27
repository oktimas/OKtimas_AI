"""firefly-iii integration for OKTIMAS.

firefly-iii (unverified) [1546] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/firefly-iii/firefly-iii

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_FIREFLY_III_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FIREFLY_III_ENDPOINT = _val
        break
_FIREFLY_III_AVAILABLE = bool(_FIREFLY_III_ENDPOINT)
_FIREFLY_III_IMPORT_ERROR = None if _FIREFLY_III_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the firefly-iii adapter"
)


_logger = logging.getLogger("oktimas.firefly_iii")


def is_firefly_iii_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FIREFLY_III_AVAILABLE


def firefly_iii_memory_add(text: str, namespace: str = "firefly_iii") -> str:
    """Store a note in the OKTIMAS memory layer under the firefly-iii namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def firefly_iii_memory_search(query: str, namespace: str = "firefly_iii", k: int = 3) -> list:
    """Search OKTIMAS memory for firefly-iii notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def firefly_iii_get_info() -> dict:
    """Return firefly-iii integration info for discovery/registry."""
    return {
        "name": "firefly-iii",
        "repo": "https://github.com/firefly-iii/firefly-iii",
        "license": "unverified",
        "kind": "adapter",
        "available": _FIREFLY_III_AVAILABLE,
        "load_error": _FIREFLY_III_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_firefly_iii_available",
            "firefly_iii_memory_add",
            "firefly_iii_memory_search",
        ],
    }


__all__ = [
    "is_firefly_iii_available",
    "firefly_iii_memory_add",
    "firefly_iii_memory_search",
    "firefly_iii_get_info",
]

if _FIREFLY_III_AVAILABLE:
    _logger.info("firefly-iii adapter configured")
else:
    _logger.debug("firefly-iii adapter not configured")
