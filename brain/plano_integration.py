"""plano integration for OKTIMAS.

plano (Apache-2.0) [62] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/katanemo/plano

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PLANO_URL',)
_PLANO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PLANO_ENDPOINT = _val
        break
_PLANO_AVAILABLE = bool(_PLANO_ENDPOINT)
_PLANO_IMPORT_ERROR = None if _PLANO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the plano adapter"
)


_logger = logging.getLogger("oktimas.plano")


def is_plano_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PLANO_AVAILABLE


def plano_memory_add(text: str, namespace: str = "plano") -> str:
    """Store a note in the OKTIMAS memory layer under the plano namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def plano_memory_search(query: str, namespace: str = "plano", k: int = 3) -> list:
    """Search OKTIMAS memory for plano notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def plano_get_info() -> dict:
    """Return plano integration info for discovery/registry."""
    return {
        "name": "plano",
        "repo": "https://github.com/katanemo/plano",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _PLANO_AVAILABLE,
        "load_error": _PLANO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_plano_available",
            "plano_memory_add",
            "plano_memory_search",
        ],
    }


__all__ = [
    "is_plano_available",
    "plano_memory_add",
    "plano_memory_search",
    "plano_get_info",
]

if _PLANO_AVAILABLE:
    _logger.info("plano adapter configured")
else:
    _logger.debug("plano adapter not configured")
