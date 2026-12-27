"""CARTE integration for OKTIMAS.

CARTE (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/soda-inria/carte

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CARTE_URL',)
_CARTE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CARTE_ENDPOINT = _val
        break
_CARTE_AVAILABLE = bool(_CARTE_ENDPOINT)
_CARTE_IMPORT_ERROR = None if _CARTE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CARTE adapter"
)


_logger = logging.getLogger("oktimas.carte")


def is_carte_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CARTE_AVAILABLE


def carte_memory_add(text: str, namespace: str = "carte") -> str:
    """Store a note in the OKTIMAS memory layer under the CARTE namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def carte_memory_search(query: str, namespace: str = "carte", k: int = 3) -> list:
    """Search OKTIMAS memory for CARTE notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def carte_get_info() -> dict:
    """Return CARTE integration info for discovery/registry."""
    return {
        "name": "CARTE",
        "repo": "https://github.com/soda-inria/carte",
        "license": "unverified",
        "kind": "adapter",
        "available": _CARTE_AVAILABLE,
        "load_error": _CARTE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_carte_available",
            "carte_memory_add",
            "carte_memory_search",
        ],
    }


__all__ = [
    "is_carte_available",
    "carte_memory_add",
    "carte_memory_search",
    "carte_get_info",
]

if _CARTE_AVAILABLE:
    _logger.info("CARTE adapter configured")
else:
    _logger.debug("CARTE adapter not configured")
