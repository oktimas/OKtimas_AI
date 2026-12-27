"""loomio/loomio integration for OKTIMAS.

loomio/loomio (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/loomio/loomio

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LOOMIO_LOOMIO_URL',)
_LOOMIO_LOOMIO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LOOMIO_LOOMIO_ENDPOINT = _val
        break
_LOOMIO_LOOMIO_AVAILABLE = bool(_LOOMIO_LOOMIO_ENDPOINT)
_LOOMIO_LOOMIO_IMPORT_ERROR = None if _LOOMIO_LOOMIO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the loomio/loomio adapter"
)


_logger = logging.getLogger("oktimas.loomio_loomio")


def is_loomio_loomio_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LOOMIO_LOOMIO_AVAILABLE


def loomio_loomio_memory_add(text: str, namespace: str = "loomio_loomio") -> str:
    """Store a note in the OKTIMAS memory layer under the loomio/loomio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def loomio_loomio_memory_search(query: str, namespace: str = "loomio_loomio", k: int = 3) -> list:
    """Search OKTIMAS memory for loomio/loomio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def loomio_loomio_get_info() -> dict:
    """Return loomio/loomio integration info for discovery/registry."""
    return {
        "name": "loomio/loomio",
        "repo": "https://github.com/loomio/loomio",
        "license": "unverified",
        "kind": "adapter",
        "available": _LOOMIO_LOOMIO_AVAILABLE,
        "load_error": _LOOMIO_LOOMIO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_loomio_loomio_available",
            "loomio_loomio_memory_add",
            "loomio_loomio_memory_search",
        ],
    }


__all__ = [
    "is_loomio_loomio_available",
    "loomio_loomio_memory_add",
    "loomio_loomio_memory_search",
    "loomio_loomio_get_info",
]

if _LOOMIO_LOOMIO_AVAILABLE:
    _logger.info("loomio/loomio adapter configured")
else:
    _logger.debug("loomio/loomio adapter not configured")
