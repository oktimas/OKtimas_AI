"""skele-crew integration for OKTIMAS.

skele-crew (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/q3ik/skele-crew

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SKELE_CREW_URL',)
_SKELE_CREW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SKELE_CREW_ENDPOINT = _val
        break
_SKELE_CREW_AVAILABLE = bool(_SKELE_CREW_ENDPOINT)
_SKELE_CREW_IMPORT_ERROR = None if _SKELE_CREW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the skele-crew adapter"
)


_logger = logging.getLogger("oktimas.skele_crew")


def is_skele_crew_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SKELE_CREW_AVAILABLE


def skele_crew_memory_add(text: str, namespace: str = "skele_crew") -> str:
    """Store a note in the OKTIMAS memory layer under the skele-crew namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def skele_crew_memory_search(query: str, namespace: str = "skele_crew", k: int = 3) -> list:
    """Search OKTIMAS memory for skele-crew notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def skele_crew_get_info() -> dict:
    """Return skele-crew integration info for discovery/registry."""
    return {
        "name": "skele-crew",
        "repo": "https://github.com/q3ik/skele-crew",
        "license": "unverified",
        "kind": "adapter",
        "available": _SKELE_CREW_AVAILABLE,
        "load_error": _SKELE_CREW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_skele_crew_available",
            "skele_crew_memory_add",
            "skele_crew_memory_search",
        ],
    }


__all__ = [
    "is_skele_crew_available",
    "skele_crew_memory_add",
    "skele_crew_memory_search",
    "skele_crew_get_info",
]

if _SKELE_CREW_AVAILABLE:
    _logger.info("skele-crew adapter configured")
else:
    _logger.debug("skele-crew adapter not configured")
