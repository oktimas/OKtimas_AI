"""LIDA integration for OKTIMAS.

LIDA (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/lida

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LIDA_URL',)
_LIDA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LIDA_ENDPOINT = _val
        break
_LIDA_AVAILABLE = bool(_LIDA_ENDPOINT)
_LIDA_IMPORT_ERROR = None if _LIDA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LIDA adapter"
)


_logger = logging.getLogger("oktimas.lida")


def is_lida_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LIDA_AVAILABLE


def lida_memory_add(text: str, namespace: str = "lida") -> str:
    """Store a note in the OKTIMAS memory layer under the LIDA namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def lida_memory_search(query: str, namespace: str = "lida", k: int = 3) -> list:
    """Search OKTIMAS memory for LIDA notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def lida_get_info() -> dict:
    """Return LIDA integration info for discovery/registry."""
    return {
        "name": "LIDA",
        "repo": "https://github.com/microsoft/lida",
        "license": "unverified",
        "kind": "adapter",
        "available": _LIDA_AVAILABLE,
        "load_error": _LIDA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_lida_available",
            "lida_memory_add",
            "lida_memory_search",
        ],
    }


__all__ = [
    "is_lida_available",
    "lida_memory_add",
    "lida_memory_search",
    "lida_get_info",
]

if _LIDA_AVAILABLE:
    _logger.info("LIDA adapter configured")
else:
    _logger.debug("LIDA adapter not configured")
