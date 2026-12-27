"""apotdevin/thunderhub integration for OKTIMAS.

apotdevin/thunderhub (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/apotdevin/thunderhub

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('APOTDEVIN_THUNDERHUB_URL',)
_APOTDEVIN_THUNDERHUB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _APOTDEVIN_THUNDERHUB_ENDPOINT = _val
        break
_APOTDEVIN_THUNDERHUB_AVAILABLE = bool(_APOTDEVIN_THUNDERHUB_ENDPOINT)
_APOTDEVIN_THUNDERHUB_IMPORT_ERROR = None if _APOTDEVIN_THUNDERHUB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the apotdevin/thunderhub adapter"
)


_logger = logging.getLogger("oktimas.apotdevin_thunderhub")


def is_apotdevin_thunderhub_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _APOTDEVIN_THUNDERHUB_AVAILABLE


def apotdevin_thunderhub_memory_add(text: str, namespace: str = "apotdevin_thunderhub") -> str:
    """Store a note in the OKTIMAS memory layer under the apotdevin/thunderhub namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def apotdevin_thunderhub_memory_search(query: str, namespace: str = "apotdevin_thunderhub", k: int = 3) -> list:
    """Search OKTIMAS memory for apotdevin/thunderhub notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def apotdevin_thunderhub_get_info() -> dict:
    """Return apotdevin/thunderhub integration info for discovery/registry."""
    return {
        "name": "apotdevin/thunderhub",
        "repo": "https://github.com/apotdevin/thunderhub",
        "license": "unverified",
        "kind": "adapter",
        "available": _APOTDEVIN_THUNDERHUB_AVAILABLE,
        "load_error": _APOTDEVIN_THUNDERHUB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_apotdevin_thunderhub_available",
            "apotdevin_thunderhub_memory_add",
            "apotdevin_thunderhub_memory_search",
        ],
    }


__all__ = [
    "is_apotdevin_thunderhub_available",
    "apotdevin_thunderhub_memory_add",
    "apotdevin_thunderhub_memory_search",
    "apotdevin_thunderhub_get_info",
]

if _APOTDEVIN_THUNDERHUB_AVAILABLE:
    _logger.info("apotdevin/thunderhub adapter configured")
else:
    _logger.debug("apotdevin/thunderhub adapter not configured")
