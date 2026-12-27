"""ory-kratos integration for OKTIMAS.

ory-kratos (unverified) [1457] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ory/kratos

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_KRATOS_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KRATOS_2_ENDPOINT = _val
        break
_KRATOS_2_AVAILABLE = bool(_KRATOS_2_ENDPOINT)
_KRATOS_2_IMPORT_ERROR = None if _KRATOS_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ory-kratos adapter"
)


_logger = logging.getLogger("oktimas.kratos_2")


def is_kratos_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KRATOS_2_AVAILABLE


def kratos_2_memory_add(text: str, namespace: str = "kratos_2") -> str:
    """Store a note in the OKTIMAS memory layer under the ory-kratos namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kratos_2_memory_search(query: str, namespace: str = "kratos_2", k: int = 3) -> list:
    """Search OKTIMAS memory for ory-kratos notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kratos_2_get_info() -> dict:
    """Return ory-kratos integration info for discovery/registry."""
    return {
        "name": "ory-kratos",
        "repo": "https://github.com/ory/kratos",
        "license": "unverified",
        "kind": "adapter",
        "available": _KRATOS_2_AVAILABLE,
        "load_error": _KRATOS_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kratos_2_available",
            "kratos_2_memory_add",
            "kratos_2_memory_search",
        ],
    }


__all__ = [
    "is_kratos_2_available",
    "kratos_2_memory_add",
    "kratos_2_memory_search",
    "kratos_2_get_info",
]

if _KRATOS_2_AVAILABLE:
    _logger.info("ory-kratos adapter configured")
else:
    _logger.debug("ory-kratos adapter not configured")
