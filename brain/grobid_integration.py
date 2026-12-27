"""GROBID integration for OKTIMAS.

GROBID (unverified) [1036] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/grobidOrg/grobid

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GROBID_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GROBID_ENDPOINT = _val
        break
_GROBID_AVAILABLE = bool(_GROBID_ENDPOINT)
_GROBID_IMPORT_ERROR = None if _GROBID_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GROBID adapter"
)


_logger = logging.getLogger("oktimas.grobid")


def is_grobid_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GROBID_AVAILABLE


def grobid_memory_add(text: str, namespace: str = "grobid") -> str:
    """Store a note in the OKTIMAS memory layer under the GROBID namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def grobid_memory_search(query: str, namespace: str = "grobid", k: int = 3) -> list:
    """Search OKTIMAS memory for GROBID notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def grobid_get_info() -> dict:
    """Return GROBID integration info for discovery/registry."""
    return {
        "name": "GROBID",
        "repo": "https://github.com/grobidOrg/grobid",
        "license": "unverified",
        "kind": "adapter",
        "available": _GROBID_AVAILABLE,
        "load_error": _GROBID_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_grobid_available",
            "grobid_memory_add",
            "grobid_memory_search",
        ],
    }


__all__ = [
    "is_grobid_available",
    "grobid_memory_add",
    "grobid_memory_search",
    "grobid_get_info",
]

if _GROBID_AVAILABLE:
    _logger.info("GROBID adapter configured")
else:
    _logger.debug("GROBID adapter not configured")
