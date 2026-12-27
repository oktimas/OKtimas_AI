"""SolveSpace integration for OKTIMAS.

SolveSpace (unverified) [881] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/solvespace/solvespace

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SOLVESPACE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SOLVESPACE_ENDPOINT = _val
        break
_SOLVESPACE_AVAILABLE = bool(_SOLVESPACE_ENDPOINT)
_SOLVESPACE_IMPORT_ERROR = None if _SOLVESPACE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SolveSpace adapter"
)


_logger = logging.getLogger("oktimas.solvespace")


def is_solvespace_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SOLVESPACE_AVAILABLE


def solvespace_memory_add(text: str, namespace: str = "solvespace") -> str:
    """Store a note in the OKTIMAS memory layer under the SolveSpace namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def solvespace_memory_search(query: str, namespace: str = "solvespace", k: int = 3) -> list:
    """Search OKTIMAS memory for SolveSpace notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def solvespace_get_info() -> dict:
    """Return SolveSpace integration info for discovery/registry."""
    return {
        "name": "SolveSpace",
        "repo": "https://github.com/solvespace/solvespace",
        "license": "unverified",
        "kind": "adapter",
        "available": _SOLVESPACE_AVAILABLE,
        "load_error": _SOLVESPACE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_solvespace_available",
            "solvespace_memory_add",
            "solvespace_memory_search",
        ],
    }


__all__ = [
    "is_solvespace_available",
    "solvespace_memory_add",
    "solvespace_memory_search",
    "solvespace_get_info",
]

if _SOLVESPACE_AVAILABLE:
    _logger.info("SolveSpace adapter configured")
else:
    _logger.debug("SolveSpace adapter not configured")
