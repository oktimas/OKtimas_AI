"""MuseScore integration for OKTIMAS.

MuseScore (unverified) [1414] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/musescore/MuseScore

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MUSESCORE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MUSESCORE_ENDPOINT = _val
        break
_MUSESCORE_AVAILABLE = bool(_MUSESCORE_ENDPOINT)
_MUSESCORE_IMPORT_ERROR = None if _MUSESCORE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MuseScore adapter"
)


_logger = logging.getLogger("oktimas.musescore")


def is_musescore_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MUSESCORE_AVAILABLE


def musescore_memory_add(text: str, namespace: str = "musescore") -> str:
    """Store a note in the OKTIMAS memory layer under the MuseScore namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def musescore_memory_search(query: str, namespace: str = "musescore", k: int = 3) -> list:
    """Search OKTIMAS memory for MuseScore notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def musescore_get_info() -> dict:
    """Return MuseScore integration info for discovery/registry."""
    return {
        "name": "MuseScore",
        "repo": "https://github.com/musescore/MuseScore",
        "license": "unverified",
        "kind": "adapter",
        "available": _MUSESCORE_AVAILABLE,
        "load_error": _MUSESCORE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_musescore_available",
            "musescore_memory_add",
            "musescore_memory_search",
        ],
    }


__all__ = [
    "is_musescore_available",
    "musescore_memory_add",
    "musescore_memory_search",
    "musescore_get_info",
]

if _MUSESCORE_AVAILABLE:
    _logger.info("MuseScore adapter configured")
else:
    _logger.debug("MuseScore adapter not configured")
