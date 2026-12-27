"""PixArt-sigma integration for OKTIMAS.

PixArt-sigma (unverified) [570] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/PixArt-alpha/PixArt-sigma

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PIXART_SIGMA_URL',)
_PIXART_SIGMA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PIXART_SIGMA_ENDPOINT = _val
        break
_PIXART_SIGMA_AVAILABLE = bool(_PIXART_SIGMA_ENDPOINT)
_PIXART_SIGMA_IMPORT_ERROR = None if _PIXART_SIGMA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PixArt-sigma adapter"
)


_logger = logging.getLogger("oktimas.pixart_sigma")


def is_pixart_sigma_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PIXART_SIGMA_AVAILABLE


def pixart_sigma_memory_add(text: str, namespace: str = "pixart_sigma") -> str:
    """Store a note in the OKTIMAS memory layer under the PixArt-sigma namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pixart_sigma_memory_search(query: str, namespace: str = "pixart_sigma", k: int = 3) -> list:
    """Search OKTIMAS memory for PixArt-sigma notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pixart_sigma_get_info() -> dict:
    """Return PixArt-sigma integration info for discovery/registry."""
    return {
        "name": "PixArt-sigma",
        "repo": "https://github.com/PixArt-alpha/PixArt-sigma",
        "license": "unverified",
        "kind": "adapter",
        "available": _PIXART_SIGMA_AVAILABLE,
        "load_error": _PIXART_SIGMA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pixart_sigma_available",
            "pixart_sigma_memory_add",
            "pixart_sigma_memory_search",
        ],
    }


__all__ = [
    "is_pixart_sigma_available",
    "pixart_sigma_memory_add",
    "pixart_sigma_memory_search",
    "pixart_sigma_get_info",
]

if _PIXART_SIGMA_AVAILABLE:
    _logger.info("PixArt-sigma adapter configured")
else:
    _logger.debug("PixArt-sigma adapter not configured")
