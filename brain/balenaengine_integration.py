"""balenaEngine integration for OKTIMAS.

balenaEngine (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/balena-os/balena-engine

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BALENAENGINE_URL',)
_BALENAENGINE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BALENAENGINE_ENDPOINT = _val
        break
_BALENAENGINE_AVAILABLE = bool(_BALENAENGINE_ENDPOINT)
_BALENAENGINE_IMPORT_ERROR = None if _BALENAENGINE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the balenaEngine adapter"
)


_logger = logging.getLogger("oktimas.balenaengine")


def is_balenaengine_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BALENAENGINE_AVAILABLE


def balenaengine_memory_add(text: str, namespace: str = "balenaengine") -> str:
    """Store a note in the OKTIMAS memory layer under the balenaEngine namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def balenaengine_memory_search(query: str, namespace: str = "balenaengine", k: int = 3) -> list:
    """Search OKTIMAS memory for balenaEngine notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def balenaengine_get_info() -> dict:
    """Return balenaEngine integration info for discovery/registry."""
    return {
        "name": "balenaEngine",
        "repo": "https://github.com/balena-os/balena-engine",
        "license": "unverified",
        "kind": "adapter",
        "available": _BALENAENGINE_AVAILABLE,
        "load_error": _BALENAENGINE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_balenaengine_available",
            "balenaengine_memory_add",
            "balenaengine_memory_search",
        ],
    }


__all__ = [
    "is_balenaengine_available",
    "balenaengine_memory_add",
    "balenaengine_memory_search",
    "balenaengine_get_info",
]

if _BALENAENGINE_AVAILABLE:
    _logger.info("balenaEngine adapter configured")
else:
    _logger.debug("balenaEngine adapter not configured")
