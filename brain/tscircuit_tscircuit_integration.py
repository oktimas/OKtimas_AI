"""tscircuit/tscircuit integration for OKTIMAS.

tscircuit/tscircuit (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/tscircuit/tscircuit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TSCIRCUIT_TSCIRCUIT_URL',)
_TSCIRCUIT_TSCIRCUIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TSCIRCUIT_TSCIRCUIT_ENDPOINT = _val
        break
_TSCIRCUIT_TSCIRCUIT_AVAILABLE = bool(_TSCIRCUIT_TSCIRCUIT_ENDPOINT)
_TSCIRCUIT_TSCIRCUIT_IMPORT_ERROR = None if _TSCIRCUIT_TSCIRCUIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tscircuit/tscircuit adapter"
)


_logger = logging.getLogger("oktimas.tscircuit_tscircuit")


def is_tscircuit_tscircuit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TSCIRCUIT_TSCIRCUIT_AVAILABLE


def tscircuit_tscircuit_memory_add(text: str, namespace: str = "tscircuit_tscircuit") -> str:
    """Store a note in the OKTIMAS memory layer under the tscircuit/tscircuit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tscircuit_tscircuit_memory_search(query: str, namespace: str = "tscircuit_tscircuit", k: int = 3) -> list:
    """Search OKTIMAS memory for tscircuit/tscircuit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tscircuit_tscircuit_get_info() -> dict:
    """Return tscircuit/tscircuit integration info for discovery/registry."""
    return {
        "name": "tscircuit/tscircuit",
        "repo": "https://github.com/tscircuit/tscircuit",
        "license": "unverified",
        "kind": "adapter",
        "available": _TSCIRCUIT_TSCIRCUIT_AVAILABLE,
        "load_error": _TSCIRCUIT_TSCIRCUIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tscircuit_tscircuit_available",
            "tscircuit_tscircuit_memory_add",
            "tscircuit_tscircuit_memory_search",
        ],
    }


__all__ = [
    "is_tscircuit_tscircuit_available",
    "tscircuit_tscircuit_memory_add",
    "tscircuit_tscircuit_memory_search",
    "tscircuit_tscircuit_get_info",
]

if _TSCIRCUIT_TSCIRCUIT_AVAILABLE:
    _logger.info("tscircuit/tscircuit adapter configured")
else:
    _logger.debug("tscircuit/tscircuit adapter not configured")
