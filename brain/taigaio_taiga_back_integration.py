"""taigaio/taiga-back integration for OKTIMAS.

taigaio/taiga-back (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/taigaio/taiga-back

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TAIGAIO_TAIGA_BACK_URL',)
_TAIGAIO_TAIGA_BACK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TAIGAIO_TAIGA_BACK_ENDPOINT = _val
        break
_TAIGAIO_TAIGA_BACK_AVAILABLE = bool(_TAIGAIO_TAIGA_BACK_ENDPOINT)
_TAIGAIO_TAIGA_BACK_IMPORT_ERROR = None if _TAIGAIO_TAIGA_BACK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the taigaio/taiga-back adapter"
)


_logger = logging.getLogger("oktimas.taigaio_taiga_back")


def is_taigaio_taiga_back_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TAIGAIO_TAIGA_BACK_AVAILABLE


def taigaio_taiga_back_memory_add(text: str, namespace: str = "taigaio_taiga_back") -> str:
    """Store a note in the OKTIMAS memory layer under the taigaio/taiga-back namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def taigaio_taiga_back_memory_search(query: str, namespace: str = "taigaio_taiga_back", k: int = 3) -> list:
    """Search OKTIMAS memory for taigaio/taiga-back notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def taigaio_taiga_back_get_info() -> dict:
    """Return taigaio/taiga-back integration info for discovery/registry."""
    return {
        "name": "taigaio/taiga-back",
        "repo": "https://github.com/taigaio/taiga-back",
        "license": "unverified",
        "kind": "adapter",
        "available": _TAIGAIO_TAIGA_BACK_AVAILABLE,
        "load_error": _TAIGAIO_TAIGA_BACK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_taigaio_taiga_back_available",
            "taigaio_taiga_back_memory_add",
            "taigaio_taiga_back_memory_search",
        ],
    }


__all__ = [
    "is_taigaio_taiga_back_available",
    "taigaio_taiga_back_memory_add",
    "taigaio_taiga_back_memory_search",
    "taigaio_taiga_back_get_info",
]

if _TAIGAIO_TAIGA_BACK_AVAILABLE:
    _logger.info("taigaio/taiga-back adapter configured")
else:
    _logger.debug("taigaio/taiga-back adapter not configured")
