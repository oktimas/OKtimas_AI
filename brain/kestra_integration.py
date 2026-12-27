"""Kestra integration for OKTIMAS.

Kestra (unverified) [557] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kestra-io/kestra

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_KESTRA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KESTRA_ENDPOINT = _val
        break
_KESTRA_AVAILABLE = bool(_KESTRA_ENDPOINT)
_KESTRA_IMPORT_ERROR = None if _KESTRA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Kestra adapter"
)


_logger = logging.getLogger("oktimas.kestra")


def is_kestra_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KESTRA_AVAILABLE


def kestra_memory_add(text: str, namespace: str = "kestra") -> str:
    """Store a note in the OKTIMAS memory layer under the Kestra namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kestra_memory_search(query: str, namespace: str = "kestra", k: int = 3) -> list:
    """Search OKTIMAS memory for Kestra notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kestra_get_info() -> dict:
    """Return Kestra integration info for discovery/registry."""
    return {
        "name": "Kestra",
        "repo": "https://github.com/kestra-io/kestra",
        "license": "unverified",
        "kind": "adapter",
        "available": _KESTRA_AVAILABLE,
        "load_error": _KESTRA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kestra_available",
            "kestra_memory_add",
            "kestra_memory_search",
        ],
    }


__all__ = [
    "is_kestra_available",
    "kestra_memory_add",
    "kestra_memory_search",
    "kestra_get_info",
]

if _KESTRA_AVAILABLE:
    _logger.info("Kestra adapter configured")
else:
    _logger.debug("Kestra adapter not configured")
