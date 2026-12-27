"""solidcraft integration for OKTIMAS.

solidcraft (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tangency-labs/solidcraft

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SOLIDCRAFT_URL',)
_SOLIDCRAFT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SOLIDCRAFT_ENDPOINT = _val
        break
_SOLIDCRAFT_AVAILABLE = bool(_SOLIDCRAFT_ENDPOINT)
_SOLIDCRAFT_IMPORT_ERROR = None if _SOLIDCRAFT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the solidcraft adapter"
)


_logger = logging.getLogger("oktimas.solidcraft")


def is_solidcraft_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SOLIDCRAFT_AVAILABLE


def solidcraft_memory_add(text: str, namespace: str = "solidcraft") -> str:
    """Store a note in the OKTIMAS memory layer under the solidcraft namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def solidcraft_memory_search(query: str, namespace: str = "solidcraft", k: int = 3) -> list:
    """Search OKTIMAS memory for solidcraft notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def solidcraft_get_info() -> dict:
    """Return solidcraft integration info for discovery/registry."""
    return {
        "name": "solidcraft",
        "repo": "https://github.com/tangency-labs/solidcraft",
        "license": "unverified",
        "kind": "adapter",
        "available": _SOLIDCRAFT_AVAILABLE,
        "load_error": _SOLIDCRAFT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_solidcraft_available",
            "solidcraft_memory_add",
            "solidcraft_memory_search",
        ],
    }


__all__ = [
    "is_solidcraft_available",
    "solidcraft_memory_add",
    "solidcraft_memory_search",
    "solidcraft_get_info",
]

if _SOLIDCRAFT_AVAILABLE:
    _logger.info("solidcraft adapter configured")
else:
    _logger.debug("solidcraft adapter not configured")
