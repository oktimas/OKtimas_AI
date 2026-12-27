"""sipcapture/heplify integration for OKTIMAS.

sipcapture/heplify (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sipcapture/heplify

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SIPCAPTURE_HEPLIFY_URL',)
_SIPCAPTURE_HEPLIFY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SIPCAPTURE_HEPLIFY_ENDPOINT = _val
        break
_SIPCAPTURE_HEPLIFY_AVAILABLE = bool(_SIPCAPTURE_HEPLIFY_ENDPOINT)
_SIPCAPTURE_HEPLIFY_IMPORT_ERROR = None if _SIPCAPTURE_HEPLIFY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the sipcapture/heplify adapter"
)


_logger = logging.getLogger("oktimas.sipcapture_heplify")


def is_sipcapture_heplify_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SIPCAPTURE_HEPLIFY_AVAILABLE


def sipcapture_heplify_memory_add(text: str, namespace: str = "sipcapture_heplify") -> str:
    """Store a note in the OKTIMAS memory layer under the sipcapture/heplify namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sipcapture_heplify_memory_search(query: str, namespace: str = "sipcapture_heplify", k: int = 3) -> list:
    """Search OKTIMAS memory for sipcapture/heplify notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sipcapture_heplify_get_info() -> dict:
    """Return sipcapture/heplify integration info for discovery/registry."""
    return {
        "name": "sipcapture/heplify",
        "repo": "https://github.com/sipcapture/heplify",
        "license": "unverified",
        "kind": "adapter",
        "available": _SIPCAPTURE_HEPLIFY_AVAILABLE,
        "load_error": _SIPCAPTURE_HEPLIFY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sipcapture_heplify_available",
            "sipcapture_heplify_memory_add",
            "sipcapture_heplify_memory_search",
        ],
    }


__all__ = [
    "is_sipcapture_heplify_available",
    "sipcapture_heplify_memory_add",
    "sipcapture_heplify_memory_search",
    "sipcapture_heplify_get_info",
]

if _SIPCAPTURE_HEPLIFY_AVAILABLE:
    _logger.info("sipcapture/heplify adapter configured")
else:
    _logger.debug("sipcapture/heplify adapter not configured")
