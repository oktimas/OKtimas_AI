"""Psi4 integration for OKTIMAS.

Psi4 (unverified) [985] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/psi4/psi4

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_PSI4_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PSI4_ENDPOINT = _val
        break
_PSI4_AVAILABLE = bool(_PSI4_ENDPOINT)
_PSI4_IMPORT_ERROR = None if _PSI4_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Psi4 adapter"
)


_logger = logging.getLogger("oktimas.psi4")


def is_psi4_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PSI4_AVAILABLE


def psi4_memory_add(text: str, namespace: str = "psi4") -> str:
    """Store a note in the OKTIMAS memory layer under the Psi4 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def psi4_memory_search(query: str, namespace: str = "psi4", k: int = 3) -> list:
    """Search OKTIMAS memory for Psi4 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def psi4_get_info() -> dict:
    """Return Psi4 integration info for discovery/registry."""
    return {
        "name": "Psi4",
        "repo": "https://github.com/psi4/psi4",
        "license": "unverified",
        "kind": "adapter",
        "available": _PSI4_AVAILABLE,
        "load_error": _PSI4_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_psi4_available",
            "psi4_memory_add",
            "psi4_memory_search",
        ],
    }


__all__ = [
    "is_psi4_available",
    "psi4_memory_add",
    "psi4_memory_search",
    "psi4_get_info",
]

if _PSI4_AVAILABLE:
    _logger.info("Psi4 adapter configured")
else:
    _logger.debug("Psi4 adapter not configured")
