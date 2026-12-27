"""obscura integration for OKTIMAS.

obscura (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/h4ckf0r0day/obscura

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OBSCURA_URL',)
_OBSCURA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OBSCURA_ENDPOINT = _val
        break
_OBSCURA_AVAILABLE = bool(_OBSCURA_ENDPOINT)
_OBSCURA_IMPORT_ERROR = None if _OBSCURA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the obscura adapter"
)


_logger = logging.getLogger("oktimas.obscura")


def is_obscura_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OBSCURA_AVAILABLE


def obscura_memory_add(text: str, namespace: str = "obscura") -> str:
    """Store a note in the OKTIMAS memory layer under the obscura namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def obscura_memory_search(query: str, namespace: str = "obscura", k: int = 3) -> list:
    """Search OKTIMAS memory for obscura notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def obscura_get_info() -> dict:
    """Return obscura integration info for discovery/registry."""
    return {
        "name": "obscura",
        "repo": "https://github.com/h4ckf0r0day/obscura",
        "license": "unverified",
        "kind": "adapter",
        "available": _OBSCURA_AVAILABLE,
        "load_error": _OBSCURA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_obscura_available",
            "obscura_memory_add",
            "obscura_memory_search",
        ],
    }


__all__ = [
    "is_obscura_available",
    "obscura_memory_add",
    "obscura_memory_search",
    "obscura_get_info",
]

if _OBSCURA_AVAILABLE:
    _logger.info("obscura adapter configured")
else:
    _logger.debug("obscura adapter not configured")
