"""SikuliX integration for OKTIMAS.

SikuliX (unverified) [48] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/oculix-org/SikuliX1

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SIKULIX_URL',)
_SIKULIX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SIKULIX_ENDPOINT = _val
        break
_SIKULIX_AVAILABLE = bool(_SIKULIX_ENDPOINT)
_SIKULIX_IMPORT_ERROR = None if _SIKULIX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SikuliX adapter"
)


_logger = logging.getLogger("oktimas.sikulix")


def is_sikulix_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SIKULIX_AVAILABLE


def sikulix_memory_add(text: str, namespace: str = "sikulix") -> str:
    """Store a note in the OKTIMAS memory layer under the SikuliX namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sikulix_memory_search(query: str, namespace: str = "sikulix", k: int = 3) -> list:
    """Search OKTIMAS memory for SikuliX notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sikulix_get_info() -> dict:
    """Return SikuliX integration info for discovery/registry."""
    return {
        "name": "SikuliX",
        "repo": "https://github.com/oculix-org/SikuliX1",
        "license": "unverified",
        "kind": "adapter",
        "available": _SIKULIX_AVAILABLE,
        "load_error": _SIKULIX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sikulix_available",
            "sikulix_memory_add",
            "sikulix_memory_search",
        ],
    }


__all__ = [
    "is_sikulix_available",
    "sikulix_memory_add",
    "sikulix_memory_search",
    "sikulix_get_info",
]

if _SIKULIX_AVAILABLE:
    _logger.info("SikuliX adapter configured")
else:
    _logger.debug("SikuliX adapter not configured")
