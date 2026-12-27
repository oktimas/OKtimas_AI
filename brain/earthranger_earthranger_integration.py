"""EarthRanger/EarthRanger integration for OKTIMAS.

EarthRanger/EarthRanger (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/EarthRanger/EarthRanger

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EARTHRANGER_EARTHRANGER_URL',)
_EARTHRANGER_EARTHRANGER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EARTHRANGER_EARTHRANGER_ENDPOINT = _val
        break
_EARTHRANGER_EARTHRANGER_AVAILABLE = bool(_EARTHRANGER_EARTHRANGER_ENDPOINT)
_EARTHRANGER_EARTHRANGER_IMPORT_ERROR = None if _EARTHRANGER_EARTHRANGER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the EarthRanger/EarthRanger adapter"
)


_logger = logging.getLogger("oktimas.earthranger_earthranger")


def is_earthranger_earthranger_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EARTHRANGER_EARTHRANGER_AVAILABLE


def earthranger_earthranger_memory_add(text: str, namespace: str = "earthranger_earthranger") -> str:
    """Store a note in the OKTIMAS memory layer under the EarthRanger/EarthRanger namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def earthranger_earthranger_memory_search(query: str, namespace: str = "earthranger_earthranger", k: int = 3) -> list:
    """Search OKTIMAS memory for EarthRanger/EarthRanger notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def earthranger_earthranger_get_info() -> dict:
    """Return EarthRanger/EarthRanger integration info for discovery/registry."""
    return {
        "name": "EarthRanger/EarthRanger",
        "repo": "https://github.com/EarthRanger/EarthRanger",
        "license": "unverified",
        "kind": "adapter",
        "available": _EARTHRANGER_EARTHRANGER_AVAILABLE,
        "load_error": _EARTHRANGER_EARTHRANGER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_earthranger_earthranger_available",
            "earthranger_earthranger_memory_add",
            "earthranger_earthranger_memory_search",
        ],
    }


__all__ = [
    "is_earthranger_earthranger_available",
    "earthranger_earthranger_memory_add",
    "earthranger_earthranger_memory_search",
    "earthranger_earthranger_get_info",
]

if _EARTHRANGER_EARTHRANGER_AVAILABLE:
    _logger.info("EarthRanger/EarthRanger adapter configured")
else:
    _logger.debug("EarthRanger/EarthRanger adapter not configured")
