"""mainsail-crew/mainsail integration for OKTIMAS.

mainsail-crew/mainsail (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mainsail-crew/mainsail

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MAINSAIL_CREW_MAINSAIL_URL',)
_MAINSAIL_CREW_MAINSAIL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MAINSAIL_CREW_MAINSAIL_ENDPOINT = _val
        break
_MAINSAIL_CREW_MAINSAIL_AVAILABLE = bool(_MAINSAIL_CREW_MAINSAIL_ENDPOINT)
_MAINSAIL_CREW_MAINSAIL_IMPORT_ERROR = None if _MAINSAIL_CREW_MAINSAIL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mainsail-crew/mainsail adapter"
)


_logger = logging.getLogger("oktimas.mainsail_crew_mainsail")


def is_mainsail_crew_mainsail_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MAINSAIL_CREW_MAINSAIL_AVAILABLE


def mainsail_crew_mainsail_memory_add(text: str, namespace: str = "mainsail_crew_mainsail") -> str:
    """Store a note in the OKTIMAS memory layer under the mainsail-crew/mainsail namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mainsail_crew_mainsail_memory_search(query: str, namespace: str = "mainsail_crew_mainsail", k: int = 3) -> list:
    """Search OKTIMAS memory for mainsail-crew/mainsail notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mainsail_crew_mainsail_get_info() -> dict:
    """Return mainsail-crew/mainsail integration info for discovery/registry."""
    return {
        "name": "mainsail-crew/mainsail",
        "repo": "https://github.com/mainsail-crew/mainsail",
        "license": "unverified",
        "kind": "adapter",
        "available": _MAINSAIL_CREW_MAINSAIL_AVAILABLE,
        "load_error": _MAINSAIL_CREW_MAINSAIL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mainsail_crew_mainsail_available",
            "mainsail_crew_mainsail_memory_add",
            "mainsail_crew_mainsail_memory_search",
        ],
    }


__all__ = [
    "is_mainsail_crew_mainsail_available",
    "mainsail_crew_mainsail_memory_add",
    "mainsail_crew_mainsail_memory_search",
    "mainsail_crew_mainsail_get_info",
]

if _MAINSAIL_CREW_MAINSAIL_AVAILABLE:
    _logger.info("mainsail-crew/mainsail adapter configured")
else:
    _logger.debug("mainsail-crew/mainsail adapter not configured")
