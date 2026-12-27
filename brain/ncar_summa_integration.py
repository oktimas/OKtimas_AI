"""NCAR/summa integration for OKTIMAS.

NCAR/summa (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NCAR/summa

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NCAR_SUMMA_URL',)
_NCAR_SUMMA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NCAR_SUMMA_ENDPOINT = _val
        break
_NCAR_SUMMA_AVAILABLE = bool(_NCAR_SUMMA_ENDPOINT)
_NCAR_SUMMA_IMPORT_ERROR = None if _NCAR_SUMMA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NCAR/summa adapter"
)


_logger = logging.getLogger("oktimas.ncar_summa")


def is_ncar_summa_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NCAR_SUMMA_AVAILABLE


def ncar_summa_memory_add(text: str, namespace: str = "ncar_summa") -> str:
    """Store a note in the OKTIMAS memory layer under the NCAR/summa namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ncar_summa_memory_search(query: str, namespace: str = "ncar_summa", k: int = 3) -> list:
    """Search OKTIMAS memory for NCAR/summa notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ncar_summa_get_info() -> dict:
    """Return NCAR/summa integration info for discovery/registry."""
    return {
        "name": "NCAR/summa",
        "repo": "https://github.com/NCAR/summa",
        "license": "unverified",
        "kind": "adapter",
        "available": _NCAR_SUMMA_AVAILABLE,
        "load_error": _NCAR_SUMMA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ncar_summa_available",
            "ncar_summa_memory_add",
            "ncar_summa_memory_search",
        ],
    }


__all__ = [
    "is_ncar_summa_available",
    "ncar_summa_memory_add",
    "ncar_summa_memory_search",
    "ncar_summa_get_info",
]

if _NCAR_SUMMA_AVAILABLE:
    _logger.info("NCAR/summa adapter configured")
else:
    _logger.debug("NCAR/summa adapter not configured")
