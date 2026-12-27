"""photonix/photoix integration for OKTIMAS.

photonix/photoix (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/photonix/photoix

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PHOTONIX_PHOTOIX_URL',)
_PHOTONIX_PHOTOIX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PHOTONIX_PHOTOIX_ENDPOINT = _val
        break
_PHOTONIX_PHOTOIX_AVAILABLE = bool(_PHOTONIX_PHOTOIX_ENDPOINT)
_PHOTONIX_PHOTOIX_IMPORT_ERROR = None if _PHOTONIX_PHOTOIX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the photonix/photoix adapter"
)


_logger = logging.getLogger("oktimas.photonix_photoix")


def is_photonix_photoix_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PHOTONIX_PHOTOIX_AVAILABLE


def photonix_photoix_memory_add(text: str, namespace: str = "photonix_photoix") -> str:
    """Store a note in the OKTIMAS memory layer under the photonix/photoix namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def photonix_photoix_memory_search(query: str, namespace: str = "photonix_photoix", k: int = 3) -> list:
    """Search OKTIMAS memory for photonix/photoix notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def photonix_photoix_get_info() -> dict:
    """Return photonix/photoix integration info for discovery/registry."""
    return {
        "name": "photonix/photoix",
        "repo": "https://github.com/photonix/photoix",
        "license": "unverified",
        "kind": "adapter",
        "available": _PHOTONIX_PHOTOIX_AVAILABLE,
        "load_error": _PHOTONIX_PHOTOIX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_photonix_photoix_available",
            "photonix_photoix_memory_add",
            "photonix_photoix_memory_search",
        ],
    }


__all__ = [
    "is_photonix_photoix_available",
    "photonix_photoix_memory_add",
    "photonix_photoix_memory_search",
    "photonix_photoix_get_info",
]

if _PHOTONIX_PHOTOIX_AVAILABLE:
    _logger.info("photonix/photoix adapter configured")
else:
    _logger.debug("photonix/photoix adapter not configured")
