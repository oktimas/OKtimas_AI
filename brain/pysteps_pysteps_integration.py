"""pySTEPS/pysteps integration for OKTIMAS.

pySTEPS/pysteps (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pySTEPS/pysteps

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PYSTEPS_PYSTEPS_URL',)
_PYSTEPS_PYSTEPS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PYSTEPS_PYSTEPS_ENDPOINT = _val
        break
_PYSTEPS_PYSTEPS_AVAILABLE = bool(_PYSTEPS_PYSTEPS_ENDPOINT)
_PYSTEPS_PYSTEPS_IMPORT_ERROR = None if _PYSTEPS_PYSTEPS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pySTEPS/pysteps adapter"
)


_logger = logging.getLogger("oktimas.pysteps_pysteps")


def is_pysteps_pysteps_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PYSTEPS_PYSTEPS_AVAILABLE


def pysteps_pysteps_memory_add(text: str, namespace: str = "pysteps_pysteps") -> str:
    """Store a note in the OKTIMAS memory layer under the pySTEPS/pysteps namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pysteps_pysteps_memory_search(query: str, namespace: str = "pysteps_pysteps", k: int = 3) -> list:
    """Search OKTIMAS memory for pySTEPS/pysteps notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pysteps_pysteps_get_info() -> dict:
    """Return pySTEPS/pysteps integration info for discovery/registry."""
    return {
        "name": "pySTEPS/pysteps",
        "repo": "https://github.com/pySTEPS/pysteps",
        "license": "unverified",
        "kind": "adapter",
        "available": _PYSTEPS_PYSTEPS_AVAILABLE,
        "load_error": _PYSTEPS_PYSTEPS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pysteps_pysteps_available",
            "pysteps_pysteps_memory_add",
            "pysteps_pysteps_memory_search",
        ],
    }


__all__ = [
    "is_pysteps_pysteps_available",
    "pysteps_pysteps_memory_add",
    "pysteps_pysteps_memory_search",
    "pysteps_pysteps_get_info",
]

if _PYSTEPS_PYSTEPS_AVAILABLE:
    _logger.info("pySTEPS/pysteps adapter configured")
else:
    _logger.debug("pySTEPS/pysteps adapter not configured")
