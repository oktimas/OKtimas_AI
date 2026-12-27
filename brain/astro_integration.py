"""Astro integration for OKTIMAS.

Astro (unverified) [494] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/withastro/astro

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ASTRO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ASTRO_ENDPOINT = _val
        break
_ASTRO_AVAILABLE = bool(_ASTRO_ENDPOINT)
_ASTRO_IMPORT_ERROR = None if _ASTRO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Astro adapter"
)


_logger = logging.getLogger("oktimas.astro")


def is_astro_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ASTRO_AVAILABLE


def astro_memory_add(text: str, namespace: str = "astro") -> str:
    """Store a note in the OKTIMAS memory layer under the Astro namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def astro_memory_search(query: str, namespace: str = "astro", k: int = 3) -> list:
    """Search OKTIMAS memory for Astro notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def astro_get_info() -> dict:
    """Return Astro integration info for discovery/registry."""
    return {
        "name": "Astro",
        "repo": "https://github.com/withastro/astro",
        "license": "unverified",
        "kind": "adapter",
        "available": _ASTRO_AVAILABLE,
        "load_error": _ASTRO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_astro_available",
            "astro_memory_add",
            "astro_memory_search",
        ],
    }


__all__ = [
    "is_astro_available",
    "astro_memory_add",
    "astro_memory_search",
    "astro_get_info",
]

if _ASTRO_AVAILABLE:
    _logger.info("Astro adapter configured")
else:
    _logger.debug("Astro adapter not configured")
