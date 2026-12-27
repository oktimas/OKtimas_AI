"""TailorDev/Watson integration for OKTIMAS.

TailorDev/Watson (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TailorDev/Watson

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TAILORDEV_WATSON_URL',)
_TAILORDEV_WATSON_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TAILORDEV_WATSON_ENDPOINT = _val
        break
_TAILORDEV_WATSON_AVAILABLE = bool(_TAILORDEV_WATSON_ENDPOINT)
_TAILORDEV_WATSON_IMPORT_ERROR = None if _TAILORDEV_WATSON_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TailorDev/Watson adapter"
)


_logger = logging.getLogger("oktimas.tailordev_watson")


def is_tailordev_watson_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TAILORDEV_WATSON_AVAILABLE


def tailordev_watson_memory_add(text: str, namespace: str = "tailordev_watson") -> str:
    """Store a note in the OKTIMAS memory layer under the TailorDev/Watson namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tailordev_watson_memory_search(query: str, namespace: str = "tailordev_watson", k: int = 3) -> list:
    """Search OKTIMAS memory for TailorDev/Watson notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tailordev_watson_get_info() -> dict:
    """Return TailorDev/Watson integration info for discovery/registry."""
    return {
        "name": "TailorDev/Watson",
        "repo": "https://github.com/TailorDev/Watson",
        "license": "unverified",
        "kind": "adapter",
        "available": _TAILORDEV_WATSON_AVAILABLE,
        "load_error": _TAILORDEV_WATSON_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tailordev_watson_available",
            "tailordev_watson_memory_add",
            "tailordev_watson_memory_search",
        ],
    }


__all__ = [
    "is_tailordev_watson_available",
    "tailordev_watson_memory_add",
    "tailordev_watson_memory_search",
    "tailordev_watson_get_info",
]

if _TAILORDEV_WATSON_AVAILABLE:
    _logger.info("TailorDev/Watson adapter configured")
else:
    _logger.debug("TailorDev/Watson adapter not configured")
