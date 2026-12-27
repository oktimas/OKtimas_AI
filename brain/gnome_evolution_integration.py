"""GNOME/evolution integration for OKTIMAS.

GNOME/evolution (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/GNOME/evolution

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GNOME_EVOLUTION_URL',)
_GNOME_EVOLUTION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GNOME_EVOLUTION_ENDPOINT = _val
        break
_GNOME_EVOLUTION_AVAILABLE = bool(_GNOME_EVOLUTION_ENDPOINT)
_GNOME_EVOLUTION_IMPORT_ERROR = None if _GNOME_EVOLUTION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GNOME/evolution adapter"
)


_logger = logging.getLogger("oktimas.gnome_evolution")


def is_gnome_evolution_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GNOME_EVOLUTION_AVAILABLE


def gnome_evolution_memory_add(text: str, namespace: str = "gnome_evolution") -> str:
    """Store a note in the OKTIMAS memory layer under the GNOME/evolution namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gnome_evolution_memory_search(query: str, namespace: str = "gnome_evolution", k: int = 3) -> list:
    """Search OKTIMAS memory for GNOME/evolution notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gnome_evolution_get_info() -> dict:
    """Return GNOME/evolution integration info for discovery/registry."""
    return {
        "name": "GNOME/evolution",
        "repo": "https://github.com/GNOME/evolution",
        "license": "unverified",
        "kind": "adapter",
        "available": _GNOME_EVOLUTION_AVAILABLE,
        "load_error": _GNOME_EVOLUTION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gnome_evolution_available",
            "gnome_evolution_memory_add",
            "gnome_evolution_memory_search",
        ],
    }


__all__ = [
    "is_gnome_evolution_available",
    "gnome_evolution_memory_add",
    "gnome_evolution_memory_search",
    "gnome_evolution_get_info",
]

if _GNOME_EVOLUTION_AVAILABLE:
    _logger.info("GNOME/evolution adapter configured")
else:
    _logger.debug("GNOME/evolution adapter not configured")
