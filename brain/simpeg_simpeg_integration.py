"""simpeg/simpeg integration for OKTIMAS.

simpeg/simpeg (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/simpeg/simpeg

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SIMPEG_SIMPEG_URL',)
_SIMPEG_SIMPEG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SIMPEG_SIMPEG_ENDPOINT = _val
        break
_SIMPEG_SIMPEG_AVAILABLE = bool(_SIMPEG_SIMPEG_ENDPOINT)
_SIMPEG_SIMPEG_IMPORT_ERROR = None if _SIMPEG_SIMPEG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the simpeg/simpeg adapter"
)


_logger = logging.getLogger("oktimas.simpeg_simpeg")


def is_simpeg_simpeg_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SIMPEG_SIMPEG_AVAILABLE


def simpeg_simpeg_memory_add(text: str, namespace: str = "simpeg_simpeg") -> str:
    """Store a note in the OKTIMAS memory layer under the simpeg/simpeg namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def simpeg_simpeg_memory_search(query: str, namespace: str = "simpeg_simpeg", k: int = 3) -> list:
    """Search OKTIMAS memory for simpeg/simpeg notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def simpeg_simpeg_get_info() -> dict:
    """Return simpeg/simpeg integration info for discovery/registry."""
    return {
        "name": "simpeg/simpeg",
        "repo": "https://github.com/simpeg/simpeg",
        "license": "unverified",
        "kind": "adapter",
        "available": _SIMPEG_SIMPEG_AVAILABLE,
        "load_error": _SIMPEG_SIMPEG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_simpeg_simpeg_available",
            "simpeg_simpeg_memory_add",
            "simpeg_simpeg_memory_search",
        ],
    }


__all__ = [
    "is_simpeg_simpeg_available",
    "simpeg_simpeg_memory_add",
    "simpeg_simpeg_memory_search",
    "simpeg_simpeg_get_info",
]

if _SIMPEG_SIMPEG_AVAILABLE:
    _logger.info("simpeg/simpeg adapter configured")
else:
    _logger.debug("simpeg/simpeg adapter not configured")
