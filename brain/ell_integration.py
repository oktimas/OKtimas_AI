"""ell integration for OKTIMAS.

ell (unverified) [339] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/MadcowD/ell

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ELL_URL',)
_ELL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ELL_ENDPOINT = _val
        break
_ELL_AVAILABLE = bool(_ELL_ENDPOINT)
_ELL_IMPORT_ERROR = None if _ELL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ell adapter"
)


_logger = logging.getLogger("oktimas.ell")


def is_ell_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ELL_AVAILABLE


def ell_memory_add(text: str, namespace: str = "ell") -> str:
    """Store a note in the OKTIMAS memory layer under the ell namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ell_memory_search(query: str, namespace: str = "ell", k: int = 3) -> list:
    """Search OKTIMAS memory for ell notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ell_get_info() -> dict:
    """Return ell integration info for discovery/registry."""
    return {
        "name": "ell",
        "repo": "https://github.com/MadcowD/ell",
        "license": "unverified",
        "kind": "adapter",
        "available": _ELL_AVAILABLE,
        "load_error": _ELL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ell_available",
            "ell_memory_add",
            "ell_memory_search",
        ],
    }


__all__ = [
    "is_ell_available",
    "ell_memory_add",
    "ell_memory_search",
    "ell_get_info",
]

if _ELL_AVAILABLE:
    _logger.info("ell adapter configured")
else:
    _logger.debug("ell adapter not configured")
