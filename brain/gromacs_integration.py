"""GROMACS integration for OKTIMAS.

GROMACS (unverified) [977] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gromacs/gromacs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GROMACS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GROMACS_ENDPOINT = _val
        break
_GROMACS_AVAILABLE = bool(_GROMACS_ENDPOINT)
_GROMACS_IMPORT_ERROR = None if _GROMACS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GROMACS adapter"
)


_logger = logging.getLogger("oktimas.gromacs")


def is_gromacs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GROMACS_AVAILABLE


def gromacs_memory_add(text: str, namespace: str = "gromacs") -> str:
    """Store a note in the OKTIMAS memory layer under the GROMACS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gromacs_memory_search(query: str, namespace: str = "gromacs", k: int = 3) -> list:
    """Search OKTIMAS memory for GROMACS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gromacs_get_info() -> dict:
    """Return GROMACS integration info for discovery/registry."""
    return {
        "name": "GROMACS",
        "repo": "https://github.com/gromacs/gromacs",
        "license": "unverified",
        "kind": "adapter",
        "available": _GROMACS_AVAILABLE,
        "load_error": _GROMACS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gromacs_available",
            "gromacs_memory_add",
            "gromacs_memory_search",
        ],
    }


__all__ = [
    "is_gromacs_available",
    "gromacs_memory_add",
    "gromacs_memory_search",
    "gromacs_get_info",
]

if _GROMACS_AVAILABLE:
    _logger.info("GROMACS adapter configured")
else:
    _logger.debug("GROMACS adapter not configured")
