"""kwant integration for OKTIMAS.

kwant (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alexsergivan/kwant

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KWANT_URL',)
_KWANT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KWANT_ENDPOINT = _val
        break
_KWANT_AVAILABLE = bool(_KWANT_ENDPOINT)
_KWANT_IMPORT_ERROR = None if _KWANT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kwant adapter"
)


_logger = logging.getLogger("oktimas.kwant")


def is_kwant_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KWANT_AVAILABLE


def kwant_memory_add(text: str, namespace: str = "kwant") -> str:
    """Store a note in the OKTIMAS memory layer under the kwant namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def kwant_memory_search(query: str, namespace: str = "kwant", k: int = 3) -> list:
    """Search OKTIMAS memory for kwant notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def kwant_get_info() -> dict:
    """Return kwant integration info for discovery/registry."""
    return {
        "name": "kwant",
        "repo": "https://github.com/alexsergivan/kwant",
        "license": "unverified",
        "kind": "adapter",
        "available": _KWANT_AVAILABLE,
        "load_error": _KWANT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_kwant_available",
            "kwant_memory_add",
            "kwant_memory_search",
        ],
    }


__all__ = [
    "is_kwant_available",
    "kwant_memory_add",
    "kwant_memory_search",
    "kwant_get_info",
]

if _KWANT_AVAILABLE:
    _logger.info("kwant adapter configured")
else:
    _logger.debug("kwant adapter not configured")
