"""AMReX-Codes/amrex integration for OKTIMAS.

AMReX-Codes/amrex (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/amrex-codes/amrex

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AMREX_CODES_AMREX_URL',)
_AMREX_CODES_AMREX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AMREX_CODES_AMREX_ENDPOINT = _val
        break
_AMREX_CODES_AMREX_AVAILABLE = bool(_AMREX_CODES_AMREX_ENDPOINT)
_AMREX_CODES_AMREX_IMPORT_ERROR = None if _AMREX_CODES_AMREX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AMReX-Codes/amrex adapter"
)


_logger = logging.getLogger("oktimas.amrex_codes_amrex")


def is_amrex_codes_amrex_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AMREX_CODES_AMREX_AVAILABLE


def amrex_codes_amrex_memory_add(text: str, namespace: str = "amrex_codes_amrex") -> str:
    """Store a note in the OKTIMAS memory layer under the AMReX-Codes/amrex namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def amrex_codes_amrex_memory_search(query: str, namespace: str = "amrex_codes_amrex", k: int = 3) -> list:
    """Search OKTIMAS memory for AMReX-Codes/amrex notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def amrex_codes_amrex_get_info() -> dict:
    """Return AMReX-Codes/amrex integration info for discovery/registry."""
    return {
        "name": "AMReX-Codes/amrex",
        "repo": "https://github.com/amrex-codes/amrex",
        "license": "unverified",
        "kind": "adapter",
        "available": _AMREX_CODES_AMREX_AVAILABLE,
        "load_error": _AMREX_CODES_AMREX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_amrex_codes_amrex_available",
            "amrex_codes_amrex_memory_add",
            "amrex_codes_amrex_memory_search",
        ],
    }


__all__ = [
    "is_amrex_codes_amrex_available",
    "amrex_codes_amrex_memory_add",
    "amrex_codes_amrex_memory_search",
    "amrex_codes_amrex_get_info",
]

if _AMREX_CODES_AMREX_AVAILABLE:
    _logger.info("AMReX-Codes/amrex adapter configured")
else:
    _logger.debug("AMReX-Codes/amrex adapter not configured")
