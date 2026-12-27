"""grobid integration for OKTIMAS.

grobid (unverified) [1426] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/grobidOrg/grobid

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GROBID_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GROBID_2_ENDPOINT = _val
        break
_GROBID_2_AVAILABLE = bool(_GROBID_2_ENDPOINT)
_GROBID_2_IMPORT_ERROR = None if _GROBID_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the grobid adapter"
)


_logger = logging.getLogger("oktimas.grobid_2")


def is_grobid_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GROBID_2_AVAILABLE


def grobid_2_memory_add(text: str, namespace: str = "grobid_2") -> str:
    """Store a note in the OKTIMAS memory layer under the grobid namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def grobid_2_memory_search(query: str, namespace: str = "grobid_2", k: int = 3) -> list:
    """Search OKTIMAS memory for grobid notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def grobid_2_get_info() -> dict:
    """Return grobid integration info for discovery/registry."""
    return {
        "name": "grobid",
        "repo": "https://github.com/grobidOrg/grobid",
        "license": "unverified",
        "kind": "adapter",
        "available": _GROBID_2_AVAILABLE,
        "load_error": _GROBID_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_grobid_2_available",
            "grobid_2_memory_add",
            "grobid_2_memory_search",
        ],
    }


__all__ = [
    "is_grobid_2_available",
    "grobid_2_memory_add",
    "grobid_2_memory_search",
    "grobid_2_get_info",
]

if _GROBID_2_AVAILABLE:
    _logger.info("grobid adapter configured")
else:
    _logger.debug("grobid adapter not configured")
