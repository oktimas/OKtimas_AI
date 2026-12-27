"""Codewhale integration for OKTIMAS.

Codewhale (MIT) [15] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/codewhale-hq/Codewhale

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CODEWHALE_I_URL',)
_CODEWHALE_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CODEWHALE_I_ENDPOINT = _val
        break
_CODEWHALE_I_AVAILABLE = bool(_CODEWHALE_I_ENDPOINT)
_CODEWHALE_I_IMPORT_ERROR = None if _CODEWHALE_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Codewhale adapter"
)


_logger = logging.getLogger("oktimas.codewhale_i")


def is_codewhale_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CODEWHALE_I_AVAILABLE


def codewhale_i_memory_add(text: str, namespace: str = "codewhale_i") -> str:
    """Store a note in the OKTIMAS memory layer under the Codewhale namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def codewhale_i_memory_search(query: str, namespace: str = "codewhale_i", k: int = 3) -> list:
    """Search OKTIMAS memory for Codewhale notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def codewhale_i_get_info() -> dict:
    """Return Codewhale integration info for discovery/registry."""
    return {
        "name": "Codewhale",
        "repo": "https://github.com/codewhale-hq/Codewhale",
        "license": "MIT",
        "kind": "adapter",
        "available": _CODEWHALE_I_AVAILABLE,
        "load_error": _CODEWHALE_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_codewhale_i_available",
            "codewhale_i_memory_add",
            "codewhale_i_memory_search",
        ],
    }


__all__ = [
    "is_codewhale_i_available",
    "codewhale_i_memory_add",
    "codewhale_i_memory_search",
    "codewhale_i_get_info",
]

if _CODEWHALE_I_AVAILABLE:
    _logger.info("Codewhale adapter configured")
else:
    _logger.debug("Codewhale adapter not configured")
