"""edict integration for OKTIMAS.

edict (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cft0808/edict

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EDICT_URL',)
_EDICT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EDICT_ENDPOINT = _val
        break
_EDICT_AVAILABLE = bool(_EDICT_ENDPOINT)
_EDICT_IMPORT_ERROR = None if _EDICT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the edict adapter"
)


_logger = logging.getLogger("oktimas.edict")


def is_edict_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EDICT_AVAILABLE


def edict_memory_add(text: str, namespace: str = "edict") -> str:
    """Store a note in the OKTIMAS memory layer under the edict namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def edict_memory_search(query: str, namespace: str = "edict", k: int = 3) -> list:
    """Search OKTIMAS memory for edict notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def edict_get_info() -> dict:
    """Return edict integration info for discovery/registry."""
    return {
        "name": "edict",
        "repo": "https://github.com/cft0808/edict",
        "license": "unverified",
        "kind": "adapter",
        "available": _EDICT_AVAILABLE,
        "load_error": _EDICT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_edict_available",
            "edict_memory_add",
            "edict_memory_search",
        ],
    }


__all__ = [
    "is_edict_available",
    "edict_memory_add",
    "edict_memory_search",
    "edict_get_info",
]

if _EDICT_AVAILABLE:
    _logger.info("edict adapter configured")
else:
    _logger.debug("edict adapter not configured")
