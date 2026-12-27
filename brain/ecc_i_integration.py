"""ECC integration for OKTIMAS.

ECC (MIT) [2] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/affaan-m/ECC

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ECC_I_URL',)
_ECC_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ECC_I_ENDPOINT = _val
        break
_ECC_I_AVAILABLE = bool(_ECC_I_ENDPOINT)
_ECC_I_IMPORT_ERROR = None if _ECC_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ECC adapter"
)


_logger = logging.getLogger("oktimas.ecc_i")


def is_ecc_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ECC_I_AVAILABLE


def ecc_i_memory_add(text: str, namespace: str = "ecc_i") -> str:
    """Store a note in the OKTIMAS memory layer under the ECC namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ecc_i_memory_search(query: str, namespace: str = "ecc_i", k: int = 3) -> list:
    """Search OKTIMAS memory for ECC notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ecc_i_get_info() -> dict:
    """Return ECC integration info for discovery/registry."""
    return {
        "name": "ECC",
        "repo": "https://github.com/affaan-m/ECC",
        "license": "MIT",
        "kind": "adapter",
        "available": _ECC_I_AVAILABLE,
        "load_error": _ECC_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ecc_i_available",
            "ecc_i_memory_add",
            "ecc_i_memory_search",
        ],
    }


__all__ = [
    "is_ecc_i_available",
    "ecc_i_memory_add",
    "ecc_i_memory_search",
    "ecc_i_get_info",
]

if _ECC_I_AVAILABLE:
    _logger.info("ECC adapter configured")
else:
    _logger.debug("ECC adapter not configured")
