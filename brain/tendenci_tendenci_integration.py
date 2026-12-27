"""tendenci/tendenci integration for OKTIMAS.

tendenci/tendenci (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tendenci/tendenci

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TENDENCI_TENDENCI_URL',)
_TENDENCI_TENDENCI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TENDENCI_TENDENCI_ENDPOINT = _val
        break
_TENDENCI_TENDENCI_AVAILABLE = bool(_TENDENCI_TENDENCI_ENDPOINT)
_TENDENCI_TENDENCI_IMPORT_ERROR = None if _TENDENCI_TENDENCI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tendenci/tendenci adapter"
)


_logger = logging.getLogger("oktimas.tendenci_tendenci")


def is_tendenci_tendenci_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TENDENCI_TENDENCI_AVAILABLE


def tendenci_tendenci_memory_add(text: str, namespace: str = "tendenci_tendenci") -> str:
    """Store a note in the OKTIMAS memory layer under the tendenci/tendenci namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tendenci_tendenci_memory_search(query: str, namespace: str = "tendenci_tendenci", k: int = 3) -> list:
    """Search OKTIMAS memory for tendenci/tendenci notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tendenci_tendenci_get_info() -> dict:
    """Return tendenci/tendenci integration info for discovery/registry."""
    return {
        "name": "tendenci/tendenci",
        "repo": "https://github.com/tendenci/tendenci",
        "license": "unverified",
        "kind": "adapter",
        "available": _TENDENCI_TENDENCI_AVAILABLE,
        "load_error": _TENDENCI_TENDENCI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tendenci_tendenci_available",
            "tendenci_tendenci_memory_add",
            "tendenci_tendenci_memory_search",
        ],
    }


__all__ = [
    "is_tendenci_tendenci_available",
    "tendenci_tendenci_memory_add",
    "tendenci_tendenci_memory_search",
    "tendenci_tendenci_get_info",
]

if _TENDENCI_TENDENCI_AVAILABLE:
    _logger.info("tendenci/tendenci adapter configured")
else:
    _logger.debug("tendenci/tendenci adapter not configured")
