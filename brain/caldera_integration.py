"""caldera integration for OKTIMAS.

caldera (license Apache-2.0) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/apache/caldera

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CALDERA_URL',)
_CALDERA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CALDERA_ENDPOINT = _val
        break
_CALDERA_AVAILABLE = bool(_CALDERA_ENDPOINT)
_CALDERA_IMPORT_ERROR = None if _CALDERA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the caldera adapter"
)


_logger = logging.getLogger("oktimas.caldera")


def is_caldera_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CALDERA_AVAILABLE


def caldera_memory_add(text: str, namespace: str = "caldera") -> str:
    """Store a note in the OKTIMAS memory layer under the caldera namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def caldera_memory_search(query: str, namespace: str = "caldera", k: int = 3) -> list:
    """Search OKTIMAS memory for caldera notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def caldera_get_info() -> dict:
    """Return caldera integration info for discovery/registry."""
    return {
        "name": "caldera",
        "repo": "https://github.com/apache/caldera",
        "license": "unverified",
        "kind": "adapter",
        "available": _CALDERA_AVAILABLE,
        "load_error": _CALDERA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_caldera_available",
            "caldera_memory_add",
            "caldera_memory_search",
        ],
    }


__all__ = [
    "is_caldera_available",
    "caldera_memory_add",
    "caldera_memory_search",
    "caldera_get_info",
]

if _CALDERA_AVAILABLE:
    _logger.info("caldera adapter configured")
else:
    _logger.debug("caldera adapter not configured")
