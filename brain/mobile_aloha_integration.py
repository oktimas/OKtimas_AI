"""Mobile ALOHA integration for OKTIMAS.

Mobile ALOHA (unverified) [517] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/MarkFzp/mobile-aloha

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MOBILE_ALOHA_URL',)
_MOBILE_ALOHA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOBILE_ALOHA_ENDPOINT = _val
        break
_MOBILE_ALOHA_AVAILABLE = bool(_MOBILE_ALOHA_ENDPOINT)
_MOBILE_ALOHA_IMPORT_ERROR = None if _MOBILE_ALOHA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Mobile ALOHA adapter"
)


_logger = logging.getLogger("oktimas.mobile_aloha")


def is_mobile_aloha_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOBILE_ALOHA_AVAILABLE


def mobile_aloha_memory_add(text: str, namespace: str = "mobile_aloha") -> str:
    """Store a note in the OKTIMAS memory layer under the Mobile ALOHA namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mobile_aloha_memory_search(query: str, namespace: str = "mobile_aloha", k: int = 3) -> list:
    """Search OKTIMAS memory for Mobile ALOHA notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mobile_aloha_get_info() -> dict:
    """Return Mobile ALOHA integration info for discovery/registry."""
    return {
        "name": "Mobile ALOHA",
        "repo": "https://github.com/MarkFzp/mobile-aloha",
        "license": "unverified",
        "kind": "adapter",
        "available": _MOBILE_ALOHA_AVAILABLE,
        "load_error": _MOBILE_ALOHA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mobile_aloha_available",
            "mobile_aloha_memory_add",
            "mobile_aloha_memory_search",
        ],
    }


__all__ = [
    "is_mobile_aloha_available",
    "mobile_aloha_memory_add",
    "mobile_aloha_memory_search",
    "mobile_aloha_get_info",
]

if _MOBILE_ALOHA_AVAILABLE:
    _logger.info("Mobile ALOHA adapter configured")
else:
    _logger.debug("Mobile ALOHA adapter not configured")
