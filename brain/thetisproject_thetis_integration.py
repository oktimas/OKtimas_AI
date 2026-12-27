"""thetisproject/thetis integration for OKTIMAS.

thetisproject/thetis (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/thetisproject/thetis

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('THETISPROJECT_THETIS_URL',)
_THETISPROJECT_THETIS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _THETISPROJECT_THETIS_ENDPOINT = _val
        break
_THETISPROJECT_THETIS_AVAILABLE = bool(_THETISPROJECT_THETIS_ENDPOINT)
_THETISPROJECT_THETIS_IMPORT_ERROR = None if _THETISPROJECT_THETIS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the thetisproject/thetis adapter"
)


_logger = logging.getLogger("oktimas.thetisproject_thetis")


def is_thetisproject_thetis_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _THETISPROJECT_THETIS_AVAILABLE


def thetisproject_thetis_memory_add(text: str, namespace: str = "thetisproject_thetis") -> str:
    """Store a note in the OKTIMAS memory layer under the thetisproject/thetis namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def thetisproject_thetis_memory_search(query: str, namespace: str = "thetisproject_thetis", k: int = 3) -> list:
    """Search OKTIMAS memory for thetisproject/thetis notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def thetisproject_thetis_get_info() -> dict:
    """Return thetisproject/thetis integration info for discovery/registry."""
    return {
        "name": "thetisproject/thetis",
        "repo": "https://github.com/thetisproject/thetis",
        "license": "unverified",
        "kind": "adapter",
        "available": _THETISPROJECT_THETIS_AVAILABLE,
        "load_error": _THETISPROJECT_THETIS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_thetisproject_thetis_available",
            "thetisproject_thetis_memory_add",
            "thetisproject_thetis_memory_search",
        ],
    }


__all__ = [
    "is_thetisproject_thetis_available",
    "thetisproject_thetis_memory_add",
    "thetisproject_thetis_memory_search",
    "thetisproject_thetis_get_info",
]

if _THETISPROJECT_THETIS_AVAILABLE:
    _logger.info("thetisproject/thetis adapter configured")
else:
    _logger.debug("thetisproject/thetis adapter not configured")
