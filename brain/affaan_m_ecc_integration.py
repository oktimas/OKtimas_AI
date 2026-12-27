"""ECC integration for OKTIMAS.

ECC (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/affaan-m/ecc

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AFFAAN_M_ECC_URL',)
_AFFAAN_M_ECC_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AFFAAN_M_ECC_ENDPOINT = _val
        break
_AFFAAN_M_ECC_AVAILABLE = bool(_AFFAAN_M_ECC_ENDPOINT)
_AFFAAN_M_ECC_IMPORT_ERROR = None if _AFFAAN_M_ECC_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ECC adapter"
)


_logger = logging.getLogger("oktimas.affaan_m_ecc")


def is_affaan_m_ecc_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AFFAAN_M_ECC_AVAILABLE


def affaan_m_ecc_memory_add(text: str, namespace: str = "affaan_m_ecc") -> str:
    """Store a note in the OKTIMAS memory layer under the ECC namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def affaan_m_ecc_memory_search(query: str, namespace: str = "affaan_m_ecc", k: int = 3) -> list:
    """Search OKTIMAS memory for ECC notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def affaan_m_ecc_get_info() -> dict:
    """Return ECC integration info for discovery/registry."""
    return {
        "name": "ECC",
        "repo": "https://github.com/affaan-m/ecc",
        "license": "MIT",
        "kind": "adapter",
        "available": _AFFAAN_M_ECC_AVAILABLE,
        "load_error": _AFFAAN_M_ECC_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_affaan_m_ecc_available",
            "affaan_m_ecc_memory_add",
            "affaan_m_ecc_memory_search",
        ],
    }


__all__ = [
    "is_affaan_m_ecc_available",
    "affaan_m_ecc_memory_add",
    "affaan_m_ecc_memory_search",
    "affaan_m_ecc_get_info",
]

if _AFFAAN_M_ECC_AVAILABLE:
    _logger.info("ECC adapter configured")
else:
    _logger.debug("ECC adapter not configured")
