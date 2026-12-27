"""FreeFem/FreeFem-sources integration for OKTIMAS.

FreeFem/FreeFem-sources (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/freefem/freefem-sources

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FREEFEM_FREEFEM_SOURCES_URL',)
_FREEFEM_FREEFEM_SOURCES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FREEFEM_FREEFEM_SOURCES_ENDPOINT = _val
        break
_FREEFEM_FREEFEM_SOURCES_AVAILABLE = bool(_FREEFEM_FREEFEM_SOURCES_ENDPOINT)
_FREEFEM_FREEFEM_SOURCES_IMPORT_ERROR = None if _FREEFEM_FREEFEM_SOURCES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the FreeFem/FreeFem-sources adapter"
)


_logger = logging.getLogger("oktimas.freefem_freefem_sources")


def is_freefem_freefem_sources_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FREEFEM_FREEFEM_SOURCES_AVAILABLE


def freefem_freefem_sources_memory_add(text: str, namespace: str = "freefem_freefem_sources") -> str:
    """Store a note in the OKTIMAS memory layer under the FreeFem/FreeFem-sources namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def freefem_freefem_sources_memory_search(query: str, namespace: str = "freefem_freefem_sources", k: int = 3) -> list:
    """Search OKTIMAS memory for FreeFem/FreeFem-sources notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def freefem_freefem_sources_get_info() -> dict:
    """Return FreeFem/FreeFem-sources integration info for discovery/registry."""
    return {
        "name": "FreeFem/FreeFem-sources",
        "repo": "https://github.com/freefem/freefem-sources",
        "license": "unverified",
        "kind": "adapter",
        "available": _FREEFEM_FREEFEM_SOURCES_AVAILABLE,
        "load_error": _FREEFEM_FREEFEM_SOURCES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_freefem_freefem_sources_available",
            "freefem_freefem_sources_memory_add",
            "freefem_freefem_sources_memory_search",
        ],
    }


__all__ = [
    "is_freefem_freefem_sources_available",
    "freefem_freefem_sources_memory_add",
    "freefem_freefem_sources_memory_search",
    "freefem_freefem_sources_get_info",
]

if _FREEFEM_FREEFEM_SOURCES_AVAILABLE:
    _logger.info("FreeFem/FreeFem-sources adapter configured")
else:
    _logger.debug("FreeFem/FreeFem-sources adapter not configured")
