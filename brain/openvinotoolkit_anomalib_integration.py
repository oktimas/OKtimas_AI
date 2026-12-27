"""openvinotoolkit/anomalib integration for OKTIMAS.

openvinotoolkit/anomalib (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openvinotoolkit/anomalib

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENVINOTOOLKIT_ANOMALIB_URL',)
_OPENVINOTOOLKIT_ANOMALIB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENVINOTOOLKIT_ANOMALIB_ENDPOINT = _val
        break
_OPENVINOTOOLKIT_ANOMALIB_AVAILABLE = bool(_OPENVINOTOOLKIT_ANOMALIB_ENDPOINT)
_OPENVINOTOOLKIT_ANOMALIB_IMPORT_ERROR = None if _OPENVINOTOOLKIT_ANOMALIB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openvinotoolkit/anomalib adapter"
)


_logger = logging.getLogger("oktimas.openvinotoolkit_anomalib")


def is_openvinotoolkit_anomalib_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENVINOTOOLKIT_ANOMALIB_AVAILABLE


def openvinotoolkit_anomalib_memory_add(text: str, namespace: str = "openvinotoolkit_anomalib") -> str:
    """Store a note in the OKTIMAS memory layer under the openvinotoolkit/anomalib namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openvinotoolkit_anomalib_memory_search(query: str, namespace: str = "openvinotoolkit_anomalib", k: int = 3) -> list:
    """Search OKTIMAS memory for openvinotoolkit/anomalib notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openvinotoolkit_anomalib_get_info() -> dict:
    """Return openvinotoolkit/anomalib integration info for discovery/registry."""
    return {
        "name": "openvinotoolkit/anomalib",
        "repo": "https://github.com/openvinotoolkit/anomalib",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENVINOTOOLKIT_ANOMALIB_AVAILABLE,
        "load_error": _OPENVINOTOOLKIT_ANOMALIB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openvinotoolkit_anomalib_available",
            "openvinotoolkit_anomalib_memory_add",
            "openvinotoolkit_anomalib_memory_search",
        ],
    }


__all__ = [
    "is_openvinotoolkit_anomalib_available",
    "openvinotoolkit_anomalib_memory_add",
    "openvinotoolkit_anomalib_memory_search",
    "openvinotoolkit_anomalib_get_info",
]

if _OPENVINOTOOLKIT_ANOMALIB_AVAILABLE:
    _logger.info("openvinotoolkit/anomalib adapter configured")
else:
    _logger.debug("openvinotoolkit/anomalib adapter not configured")
