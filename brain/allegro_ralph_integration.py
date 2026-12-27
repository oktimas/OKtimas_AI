"""allegro/ralph integration for OKTIMAS.

allegro/ralph (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/allegro/ralph

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ALLEGRO_RALPH_URL',)
_ALLEGRO_RALPH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ALLEGRO_RALPH_ENDPOINT = _val
        break
_ALLEGRO_RALPH_AVAILABLE = bool(_ALLEGRO_RALPH_ENDPOINT)
_ALLEGRO_RALPH_IMPORT_ERROR = None if _ALLEGRO_RALPH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the allegro/ralph adapter"
)


_logger = logging.getLogger("oktimas.allegro_ralph")


def is_allegro_ralph_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ALLEGRO_RALPH_AVAILABLE


def allegro_ralph_memory_add(text: str, namespace: str = "allegro_ralph") -> str:
    """Store a note in the OKTIMAS memory layer under the allegro/ralph namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def allegro_ralph_memory_search(query: str, namespace: str = "allegro_ralph", k: int = 3) -> list:
    """Search OKTIMAS memory for allegro/ralph notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def allegro_ralph_get_info() -> dict:
    """Return allegro/ralph integration info for discovery/registry."""
    return {
        "name": "allegro/ralph",
        "repo": "https://github.com/allegro/ralph",
        "license": "unverified",
        "kind": "adapter",
        "available": _ALLEGRO_RALPH_AVAILABLE,
        "load_error": _ALLEGRO_RALPH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_allegro_ralph_available",
            "allegro_ralph_memory_add",
            "allegro_ralph_memory_search",
        ],
    }


__all__ = [
    "is_allegro_ralph_available",
    "allegro_ralph_memory_add",
    "allegro_ralph_memory_search",
    "allegro_ralph_get_info",
]

if _ALLEGRO_RALPH_AVAILABLE:
    _logger.info("allegro/ralph adapter configured")
else:
    _logger.debug("allegro/ralph adapter not configured")
