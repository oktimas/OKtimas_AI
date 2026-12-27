"""ArcReel integration for OKTIMAS.

ArcReel (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/arcreel/arcreel

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ARCREEL_URL',)
_ARCREEL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ARCREEL_ENDPOINT = _val
        break
_ARCREEL_AVAILABLE = bool(_ARCREEL_ENDPOINT)
_ARCREEL_IMPORT_ERROR = None if _ARCREEL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ArcReel adapter"
)


_logger = logging.getLogger("oktimas.arcreel")


def is_arcreel_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ARCREEL_AVAILABLE


def arcreel_memory_add(text: str, namespace: str = "arcreel") -> str:
    """Store a note in the OKTIMAS memory layer under the ArcReel namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def arcreel_memory_search(query: str, namespace: str = "arcreel", k: int = 3) -> list:
    """Search OKTIMAS memory for ArcReel notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def arcreel_get_info() -> dict:
    """Return ArcReel integration info for discovery/registry."""
    return {
        "name": "ArcReel",
        "repo": "https://github.com/arcreel/arcreel",
        "license": "unverified",
        "kind": "adapter",
        "available": _ARCREEL_AVAILABLE,
        "load_error": _ARCREEL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_arcreel_available",
            "arcreel_memory_add",
            "arcreel_memory_search",
        ],
    }


__all__ = [
    "is_arcreel_available",
    "arcreel_memory_add",
    "arcreel_memory_search",
    "arcreel_get_info",
]

if _ARCREEL_AVAILABLE:
    _logger.info("ArcReel adapter configured")
else:
    _logger.debug("ArcReel adapter not configured")
