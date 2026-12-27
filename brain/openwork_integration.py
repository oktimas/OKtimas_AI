"""openwork integration for OKTIMAS.

openwork (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/different-ai/openwork

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENWORK_URL',)
_OPENWORK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENWORK_ENDPOINT = _val
        break
_OPENWORK_AVAILABLE = bool(_OPENWORK_ENDPOINT)
_OPENWORK_IMPORT_ERROR = None if _OPENWORK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openwork adapter"
)


_logger = logging.getLogger("oktimas.openwork")


def is_openwork_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENWORK_AVAILABLE


def openwork_memory_add(text: str, namespace: str = "openwork") -> str:
    """Store a note in the OKTIMAS memory layer under the openwork namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openwork_memory_search(query: str, namespace: str = "openwork", k: int = 3) -> list:
    """Search OKTIMAS memory for openwork notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openwork_get_info() -> dict:
    """Return openwork integration info for discovery/registry."""
    return {
        "name": "openwork",
        "repo": "https://github.com/different-ai/openwork",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENWORK_AVAILABLE,
        "load_error": _OPENWORK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openwork_available",
            "openwork_memory_add",
            "openwork_memory_search",
        ],
    }


__all__ = [
    "is_openwork_available",
    "openwork_memory_add",
    "openwork_memory_search",
    "openwork_get_info",
]

if _OPENWORK_AVAILABLE:
    _logger.info("openwork adapter configured")
else:
    _logger.debug("openwork adapter not configured")
