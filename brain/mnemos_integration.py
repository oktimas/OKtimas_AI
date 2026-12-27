"""Mnemos integration for OKTIMAS.

Mnemos (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/anthony-maio/mnemos

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MNEMOS_URL',)
_MNEMOS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MNEMOS_ENDPOINT = _val
        break
_MNEMOS_AVAILABLE = bool(_MNEMOS_ENDPOINT)
_MNEMOS_IMPORT_ERROR = None if _MNEMOS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Mnemos adapter"
)


_logger = logging.getLogger("oktimas.mnemos")


def is_mnemos_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MNEMOS_AVAILABLE


def mnemos_memory_add(text: str, namespace: str = "mnemos") -> str:
    """Store a note in the OKTIMAS memory layer under the Mnemos namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mnemos_memory_search(query: str, namespace: str = "mnemos", k: int = 3) -> list:
    """Search OKTIMAS memory for Mnemos notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mnemos_get_info() -> dict:
    """Return Mnemos integration info for discovery/registry."""
    return {
        "name": "Mnemos",
        "repo": "https://github.com/anthony-maio/mnemos",
        "license": "unverified",
        "kind": "adapter",
        "available": _MNEMOS_AVAILABLE,
        "load_error": _MNEMOS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mnemos_available",
            "mnemos_memory_add",
            "mnemos_memory_search",
        ],
    }


__all__ = [
    "is_mnemos_available",
    "mnemos_memory_add",
    "mnemos_memory_search",
    "mnemos_get_info",
]

if _MNEMOS_AVAILABLE:
    _logger.info("Mnemos adapter configured")
else:
    _logger.debug("Mnemos adapter not configured")
