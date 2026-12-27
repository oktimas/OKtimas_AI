"""Glyph integration for OKTIMAS.

Glyph (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/thu-coai/glyph

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GLYPH_URL',)
_GLYPH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GLYPH_ENDPOINT = _val
        break
_GLYPH_AVAILABLE = bool(_GLYPH_ENDPOINT)
_GLYPH_IMPORT_ERROR = None if _GLYPH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Glyph adapter"
)


_logger = logging.getLogger("oktimas.glyph")


def is_glyph_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GLYPH_AVAILABLE


def glyph_memory_add(text: str, namespace: str = "glyph") -> str:
    """Store a note in the OKTIMAS memory layer under the Glyph namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def glyph_memory_search(query: str, namespace: str = "glyph", k: int = 3) -> list:
    """Search OKTIMAS memory for Glyph notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def glyph_get_info() -> dict:
    """Return Glyph integration info for discovery/registry."""
    return {
        "name": "Glyph",
        "repo": "https://github.com/thu-coai/glyph",
        "license": "unverified",
        "kind": "adapter",
        "available": _GLYPH_AVAILABLE,
        "load_error": _GLYPH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_glyph_available",
            "glyph_memory_add",
            "glyph_memory_search",
        ],
    }


__all__ = [
    "is_glyph_available",
    "glyph_memory_add",
    "glyph_memory_search",
    "glyph_get_info",
]

if _GLYPH_AVAILABLE:
    _logger.info("Glyph adapter configured")
else:
    _logger.debug("Glyph adapter not configured")
