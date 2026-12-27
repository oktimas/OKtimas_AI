"""ChrisWu1997/DeepCAD integration for OKTIMAS.

ChrisWu1997/DeepCAD (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ChrisWu1997/DeepCAD

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHRISWU1997_DEEPCAD_URL',)
_CHRISWU1997_DEEPCAD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHRISWU1997_DEEPCAD_ENDPOINT = _val
        break
_CHRISWU1997_DEEPCAD_AVAILABLE = bool(_CHRISWU1997_DEEPCAD_ENDPOINT)
_CHRISWU1997_DEEPCAD_IMPORT_ERROR = None if _CHRISWU1997_DEEPCAD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ChrisWu1997/DeepCAD adapter"
)


_logger = logging.getLogger("oktimas.chriswu1997_deepcad")


def is_chriswu1997_deepcad_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHRISWU1997_DEEPCAD_AVAILABLE


def chriswu1997_deepcad_memory_add(text: str, namespace: str = "chriswu1997_deepcad") -> str:
    """Store a note in the OKTIMAS memory layer under the ChrisWu1997/DeepCAD namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def chriswu1997_deepcad_memory_search(query: str, namespace: str = "chriswu1997_deepcad", k: int = 3) -> list:
    """Search OKTIMAS memory for ChrisWu1997/DeepCAD notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def chriswu1997_deepcad_get_info() -> dict:
    """Return ChrisWu1997/DeepCAD integration info for discovery/registry."""
    return {
        "name": "ChrisWu1997/DeepCAD",
        "repo": "https://github.com/ChrisWu1997/DeepCAD",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHRISWU1997_DEEPCAD_AVAILABLE,
        "load_error": _CHRISWU1997_DEEPCAD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_chriswu1997_deepcad_available",
            "chriswu1997_deepcad_memory_add",
            "chriswu1997_deepcad_memory_search",
        ],
    }


__all__ = [
    "is_chriswu1997_deepcad_available",
    "chriswu1997_deepcad_memory_add",
    "chriswu1997_deepcad_memory_search",
    "chriswu1997_deepcad_get_info",
]

if _CHRISWU1997_DEEPCAD_AVAILABLE:
    _logger.info("ChrisWu1997/DeepCAD adapter configured")
else:
    _logger.debug("ChrisWu1997/DeepCAD adapter not configured")
