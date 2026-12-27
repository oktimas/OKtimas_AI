"""Paradev integration for OKTIMAS.

Paradev (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/paradevai/paradev

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PARADEV_URL',)
_PARADEV_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PARADEV_ENDPOINT = _val
        break
_PARADEV_AVAILABLE = bool(_PARADEV_ENDPOINT)
_PARADEV_IMPORT_ERROR = None if _PARADEV_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Paradev adapter"
)


_logger = logging.getLogger("oktimas.paradev")


def is_paradev_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PARADEV_AVAILABLE


def paradev_memory_add(text: str, namespace: str = "paradev") -> str:
    """Store a note in the OKTIMAS memory layer under the Paradev namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def paradev_memory_search(query: str, namespace: str = "paradev", k: int = 3) -> list:
    """Search OKTIMAS memory for Paradev notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def paradev_get_info() -> dict:
    """Return Paradev integration info for discovery/registry."""
    return {
        "name": "Paradev",
        "repo": "https://github.com/paradevai/paradev",
        "license": "unverified",
        "kind": "adapter",
        "available": _PARADEV_AVAILABLE,
        "load_error": _PARADEV_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_paradev_available",
            "paradev_memory_add",
            "paradev_memory_search",
        ],
    }


__all__ = [
    "is_paradev_available",
    "paradev_memory_add",
    "paradev_memory_search",
    "paradev_get_info",
]

if _PARADEV_AVAILABLE:
    _logger.info("Paradev adapter configured")
else:
    _logger.debug("Paradev adapter not configured")
