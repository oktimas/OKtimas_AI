"""pmgbergen/porepy integration for OKTIMAS.

pmgbergen/porepy (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/pmgbergen/porepy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PMGBERGEN_POREPY_URL',)
_PMGBERGEN_POREPY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PMGBERGEN_POREPY_ENDPOINT = _val
        break
_PMGBERGEN_POREPY_AVAILABLE = bool(_PMGBERGEN_POREPY_ENDPOINT)
_PMGBERGEN_POREPY_IMPORT_ERROR = None if _PMGBERGEN_POREPY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pmgbergen/porepy adapter"
)


_logger = logging.getLogger("oktimas.pmgbergen_porepy")


def is_pmgbergen_porepy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PMGBERGEN_POREPY_AVAILABLE


def pmgbergen_porepy_memory_add(text: str, namespace: str = "pmgbergen_porepy") -> str:
    """Store a note in the OKTIMAS memory layer under the pmgbergen/porepy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pmgbergen_porepy_memory_search(query: str, namespace: str = "pmgbergen_porepy", k: int = 3) -> list:
    """Search OKTIMAS memory for pmgbergen/porepy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pmgbergen_porepy_get_info() -> dict:
    """Return pmgbergen/porepy integration info for discovery/registry."""
    return {
        "name": "pmgbergen/porepy",
        "repo": "https://github.com/pmgbergen/porepy",
        "license": "unverified",
        "kind": "adapter",
        "available": _PMGBERGEN_POREPY_AVAILABLE,
        "load_error": _PMGBERGEN_POREPY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pmgbergen_porepy_available",
            "pmgbergen_porepy_memory_add",
            "pmgbergen_porepy_memory_search",
        ],
    }


__all__ = [
    "is_pmgbergen_porepy_available",
    "pmgbergen_porepy_memory_add",
    "pmgbergen_porepy_memory_search",
    "pmgbergen_porepy_get_info",
]

if _PMGBERGEN_POREPY_AVAILABLE:
    _logger.info("pmgbergen/porepy adapter configured")
else:
    _logger.debug("pmgbergen/porepy adapter not configured")
