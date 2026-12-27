"""sabre-io/Baikal integration for OKTIMAS.

sabre-io/Baikal (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sabre-io/Baikal

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SABRE_IO_BAIKAL_URL',)
_SABRE_IO_BAIKAL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SABRE_IO_BAIKAL_ENDPOINT = _val
        break
_SABRE_IO_BAIKAL_AVAILABLE = bool(_SABRE_IO_BAIKAL_ENDPOINT)
_SABRE_IO_BAIKAL_IMPORT_ERROR = None if _SABRE_IO_BAIKAL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the sabre-io/Baikal adapter"
)


_logger = logging.getLogger("oktimas.sabre_io_baikal")


def is_sabre_io_baikal_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SABRE_IO_BAIKAL_AVAILABLE


def sabre_io_baikal_memory_add(text: str, namespace: str = "sabre_io_baikal") -> str:
    """Store a note in the OKTIMAS memory layer under the sabre-io/Baikal namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sabre_io_baikal_memory_search(query: str, namespace: str = "sabre_io_baikal", k: int = 3) -> list:
    """Search OKTIMAS memory for sabre-io/Baikal notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sabre_io_baikal_get_info() -> dict:
    """Return sabre-io/Baikal integration info for discovery/registry."""
    return {
        "name": "sabre-io/Baikal",
        "repo": "https://github.com/sabre-io/Baikal",
        "license": "unverified",
        "kind": "adapter",
        "available": _SABRE_IO_BAIKAL_AVAILABLE,
        "load_error": _SABRE_IO_BAIKAL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sabre_io_baikal_available",
            "sabre_io_baikal_memory_add",
            "sabre_io_baikal_memory_search",
        ],
    }


__all__ = [
    "is_sabre_io_baikal_available",
    "sabre_io_baikal_memory_add",
    "sabre_io_baikal_memory_search",
    "sabre_io_baikal_get_info",
]

if _SABRE_IO_BAIKAL_AVAILABLE:
    _logger.info("sabre-io/Baikal adapter configured")
else:
    _logger.debug("sabre-io/Baikal adapter not configured")
