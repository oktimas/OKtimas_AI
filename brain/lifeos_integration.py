"""LifeOS integration for OKTIMAS.

LifeOS (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/danielmiessler/LifeOS

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIFEOS_URL',)
_LIFEOS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIFEOS_ENDPOINT = _val
        break
_LIFEOS_AVAILABLE = bool(_LIFEOS_ENDPOINT)
_LIFEOS_IMPORT_ERROR = None if _LIFEOS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LifeOS adapter"
)


_logger = logging.getLogger("oktimas.lifeos")


def is_lifeos_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIFEOS_AVAILABLE


def lifeos_memory_add(text: str, namespace: str = "lifeos") -> str:
    """Store a note in the OKTIMAS memory layer under the LifeOS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lifeos_memory_search(query: str, namespace: str = "lifeos", k: int = 3) -> list:
    """Search OKTIMAS memory for LifeOS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lifeos_get_info() -> dict:
    """Return LifeOS integration info for discovery/registry."""
    return {
        "name": "LifeOS",
        "repo": "https://github.com/danielmiessler/LifeOS",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIFEOS_AVAILABLE,
        "load_error": _LIFEOS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lifeos_available",
            "lifeos_memory_add",
            "lifeos_memory_search",
        ],
    }


__all__ = [
    "is_lifeos_available",
    "lifeos_memory_add",
    "lifeos_memory_search",
    "lifeos_get_info",
]

if _LIFEOS_AVAILABLE:
    _logger.info("LifeOS adapter configured")
else:
    _logger.debug("LifeOS adapter not configured")
