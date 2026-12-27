"""stefangabos/world_countries integration for OKTIMAS.

stefangabos/world_countries (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/stefangabos/world_countries

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STEFANGABOS_WORLD_COUNTRIES_URL',)
_STEFANGABOS_WORLD_COUNTRIES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STEFANGABOS_WORLD_COUNTRIES_ENDPOINT = _val
        break
_STEFANGABOS_WORLD_COUNTRIES_AVAILABLE = bool(_STEFANGABOS_WORLD_COUNTRIES_ENDPOINT)
_STEFANGABOS_WORLD_COUNTRIES_IMPORT_ERROR = None if _STEFANGABOS_WORLD_COUNTRIES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the stefangabos/world_countries adapter"
)


_logger = logging.getLogger("oktimas.stefangabos_world_countries")


def is_stefangabos_world_countries_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STEFANGABOS_WORLD_COUNTRIES_AVAILABLE


def stefangabos_world_countries_memory_add(text: str, namespace: str = "stefangabos_world_countries") -> str:
    """Store a note in the OKTIMAS memory layer under the stefangabos/world_countries namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def stefangabos_world_countries_memory_search(query: str, namespace: str = "stefangabos_world_countries", k: int = 3) -> list:
    """Search OKTIMAS memory for stefangabos/world_countries notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def stefangabos_world_countries_get_info() -> dict:
    """Return stefangabos/world_countries integration info for discovery/registry."""
    return {
        "name": "stefangabos/world_countries",
        "repo": "https://github.com/stefangabos/world_countries",
        "license": "unverified",
        "kind": "adapter",
        "available": _STEFANGABOS_WORLD_COUNTRIES_AVAILABLE,
        "load_error": _STEFANGABOS_WORLD_COUNTRIES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_stefangabos_world_countries_available",
            "stefangabos_world_countries_memory_add",
            "stefangabos_world_countries_memory_search",
        ],
    }


__all__ = [
    "is_stefangabos_world_countries_available",
    "stefangabos_world_countries_memory_add",
    "stefangabos_world_countries_memory_search",
    "stefangabos_world_countries_get_info",
]

if _STEFANGABOS_WORLD_COUNTRIES_AVAILABLE:
    _logger.info("stefangabos/world_countries adapter configured")
else:
    _logger.debug("stefangabos/world_countries adapter not configured")
