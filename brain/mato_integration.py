"""mato integration for OKTIMAS.

mato (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/matomo-org/matomo

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MATO_URL',)
_MATO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MATO_ENDPOINT = _val
        break
_MATO_AVAILABLE = bool(_MATO_ENDPOINT)
_MATO_IMPORT_ERROR = None if _MATO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mato adapter"
)


_logger = logging.getLogger("oktimas.mato")


def is_mato_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MATO_AVAILABLE


def mato_memory_add(text: str, namespace: str = "mato") -> str:
    """Store a note in the OKTIMAS memory layer under the mato namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mato_memory_search(query: str, namespace: str = "mato", k: int = 3) -> list:
    """Search OKTIMAS memory for mato notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mato_get_info() -> dict:
    """Return mato integration info for discovery/registry."""
    return {
        "name": "mato",
        "repo": "https://github.com/matomo-org/matomo",
        "license": "unverified",
        "kind": "adapter",
        "available": _MATO_AVAILABLE,
        "load_error": _MATO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mato_available",
            "mato_memory_add",
            "mato_memory_search",
        ],
    }


__all__ = [
    "is_mato_available",
    "mato_memory_add",
    "mato_memory_search",
    "mato_get_info",
]

if _MATO_AVAILABLE:
    _logger.info("mato adapter configured")
else:
    _logger.debug("mato adapter not configured")
