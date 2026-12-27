"""Ghidra integration for OKTIMAS.

Ghidra (unverified) [444] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NationalSecurityAgency/ghidra

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GHIDRA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GHIDRA_ENDPOINT = _val
        break
_GHIDRA_AVAILABLE = bool(_GHIDRA_ENDPOINT)
_GHIDRA_IMPORT_ERROR = None if _GHIDRA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Ghidra adapter"
)


_logger = logging.getLogger("oktimas.ghidra")


def is_ghidra_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GHIDRA_AVAILABLE


def ghidra_memory_add(text: str, namespace: str = "ghidra") -> str:
    """Store a note in the OKTIMAS memory layer under the Ghidra namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ghidra_memory_search(query: str, namespace: str = "ghidra", k: int = 3) -> list:
    """Search OKTIMAS memory for Ghidra notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ghidra_get_info() -> dict:
    """Return Ghidra integration info for discovery/registry."""
    return {
        "name": "Ghidra",
        "repo": "https://github.com/NationalSecurityAgency/ghidra",
        "license": "unverified",
        "kind": "adapter",
        "available": _GHIDRA_AVAILABLE,
        "load_error": _GHIDRA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ghidra_available",
            "ghidra_memory_add",
            "ghidra_memory_search",
        ],
    }


__all__ = [
    "is_ghidra_available",
    "ghidra_memory_add",
    "ghidra_memory_search",
    "ghidra_get_info",
]

if _GHIDRA_AVAILABLE:
    _logger.info("Ghidra adapter configured")
else:
    _logger.debug("Ghidra adapter not configured")
