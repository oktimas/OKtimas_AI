"""Ory Kratos integration for OKTIMAS.

Ory Kratos (unverified) [415] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ory/kratos

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_KRATOS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KRATOS_ENDPOINT = _val
        break
_KRATOS_AVAILABLE = bool(_KRATOS_ENDPOINT)
_KRATOS_IMPORT_ERROR = None if _KRATOS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Ory Kratos adapter"
)


_logger = logging.getLogger("oktimas.kratos")


def is_kratos_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KRATOS_AVAILABLE


def kratos_memory_add(text: str, namespace: str = "kratos") -> str:
    """Store a note in the OKTIMAS memory layer under the Ory Kratos namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kratos_memory_search(query: str, namespace: str = "kratos", k: int = 3) -> list:
    """Search OKTIMAS memory for Ory Kratos notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kratos_get_info() -> dict:
    """Return Ory Kratos integration info for discovery/registry."""
    return {
        "name": "Ory Kratos",
        "repo": "https://github.com/ory/kratos",
        "license": "unverified",
        "kind": "adapter",
        "available": _KRATOS_AVAILABLE,
        "load_error": _KRATOS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kratos_available",
            "kratos_memory_add",
            "kratos_memory_search",
        ],
    }


__all__ = [
    "is_kratos_available",
    "kratos_memory_add",
    "kratos_memory_search",
    "kratos_get_info",
]

if _KRATOS_AVAILABLE:
    _logger.info("Ory Kratos adapter configured")
else:
    _logger.debug("Ory Kratos adapter not configured")
