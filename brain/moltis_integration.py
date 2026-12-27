"""moltis integration for OKTIMAS.

moltis (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/moltis-org/moltis

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MOLTIS_URL',)
_MOLTIS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOLTIS_ENDPOINT = _val
        break
_MOLTIS_AVAILABLE = bool(_MOLTIS_ENDPOINT)
_MOLTIS_IMPORT_ERROR = None if _MOLTIS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the moltis adapter"
)


_logger = logging.getLogger("oktimas.moltis")


def is_moltis_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOLTIS_AVAILABLE


def moltis_memory_add(text: str, namespace: str = "moltis") -> str:
    """Store a note in the OKTIMAS memory layer under the moltis namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def moltis_memory_search(query: str, namespace: str = "moltis", k: int = 3) -> list:
    """Search OKTIMAS memory for moltis notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def moltis_get_info() -> dict:
    """Return moltis integration info for discovery/registry."""
    return {
        "name": "moltis",
        "repo": "https://github.com/moltis-org/moltis",
        "license": "unverified",
        "kind": "adapter",
        "available": _MOLTIS_AVAILABLE,
        "load_error": _MOLTIS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_moltis_available",
            "moltis_memory_add",
            "moltis_memory_search",
        ],
    }


__all__ = [
    "is_moltis_available",
    "moltis_memory_add",
    "moltis_memory_search",
    "moltis_get_info",
]

if _MOLTIS_AVAILABLE:
    _logger.info("moltis adapter configured")
else:
    _logger.debug("moltis adapter not configured")
