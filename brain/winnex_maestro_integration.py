"""Winnex Maestro integration for OKTIMAS.

Winnex Maestro (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/winnex-ai/winnex-xfactor

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WINNEX_MAESTRO_URL',)
_WINNEX_MAESTRO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WINNEX_MAESTRO_ENDPOINT = _val
        break
_WINNEX_MAESTRO_AVAILABLE = bool(_WINNEX_MAESTRO_ENDPOINT)
_WINNEX_MAESTRO_IMPORT_ERROR = None if _WINNEX_MAESTRO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Winnex Maestro adapter"
)


_logger = logging.getLogger("oktimas.winnex_maestro")


def is_winnex_maestro_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WINNEX_MAESTRO_AVAILABLE


def winnex_maestro_memory_add(text: str, namespace: str = "winnex_maestro") -> str:
    """Store a note in the OKTIMAS memory layer under the Winnex Maestro namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def winnex_maestro_memory_search(query: str, namespace: str = "winnex_maestro", k: int = 3) -> list:
    """Search OKTIMAS memory for Winnex Maestro notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def winnex_maestro_get_info() -> dict:
    """Return Winnex Maestro integration info for discovery/registry."""
    return {
        "name": "Winnex Maestro",
        "repo": "https://github.com/winnex-ai/winnex-xfactor",
        "license": "unverified",
        "kind": "adapter",
        "available": _WINNEX_MAESTRO_AVAILABLE,
        "load_error": _WINNEX_MAESTRO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_winnex_maestro_available",
            "winnex_maestro_memory_add",
            "winnex_maestro_memory_search",
        ],
    }


__all__ = [
    "is_winnex_maestro_available",
    "winnex_maestro_memory_add",
    "winnex_maestro_memory_search",
    "winnex_maestro_get_info",
]

if _WINNEX_MAESTRO_AVAILABLE:
    _logger.info("Winnex Maestro adapter configured")
else:
    _logger.debug("Winnex Maestro adapter not configured")
