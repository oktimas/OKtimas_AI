"""phaag/nfdump integration for OKTIMAS.

phaag/nfdump (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/phaag/nfdump

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PHAAG_NFDUMP_URL',)
_PHAAG_NFDUMP_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PHAAG_NFDUMP_ENDPOINT = _val
        break
_PHAAG_NFDUMP_AVAILABLE = bool(_PHAAG_NFDUMP_ENDPOINT)
_PHAAG_NFDUMP_IMPORT_ERROR = None if _PHAAG_NFDUMP_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the phaag/nfdump adapter"
)


_logger = logging.getLogger("oktimas.phaag_nfdump")


def is_phaag_nfdump_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PHAAG_NFDUMP_AVAILABLE


def phaag_nfdump_memory_add(text: str, namespace: str = "phaag_nfdump") -> str:
    """Store a note in the OKTIMAS memory layer under the phaag/nfdump namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def phaag_nfdump_memory_search(query: str, namespace: str = "phaag_nfdump", k: int = 3) -> list:
    """Search OKTIMAS memory for phaag/nfdump notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def phaag_nfdump_get_info() -> dict:
    """Return phaag/nfdump integration info for discovery/registry."""
    return {
        "name": "phaag/nfdump",
        "repo": "https://github.com/phaag/nfdump",
        "license": "unverified",
        "kind": "adapter",
        "available": _PHAAG_NFDUMP_AVAILABLE,
        "load_error": _PHAAG_NFDUMP_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_phaag_nfdump_available",
            "phaag_nfdump_memory_add",
            "phaag_nfdump_memory_search",
        ],
    }


__all__ = [
    "is_phaag_nfdump_available",
    "phaag_nfdump_memory_add",
    "phaag_nfdump_memory_search",
    "phaag_nfdump_get_info",
]

if _PHAAG_NFDUMP_AVAILABLE:
    _logger.info("phaag/nfdump adapter configured")
else:
    _logger.debug("phaag/nfdump adapter not configured")
