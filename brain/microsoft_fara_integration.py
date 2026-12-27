"""fara integration for OKTIMAS.

fara (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/fara

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MICROSOFT_FARA_URL',)
_MICROSOFT_FARA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MICROSOFT_FARA_ENDPOINT = _val
        break
_MICROSOFT_FARA_AVAILABLE = bool(_MICROSOFT_FARA_ENDPOINT)
_MICROSOFT_FARA_IMPORT_ERROR = None if _MICROSOFT_FARA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the fara adapter"
)


_logger = logging.getLogger("oktimas.microsoft_fara")


def is_microsoft_fara_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MICROSOFT_FARA_AVAILABLE


def microsoft_fara_memory_add(text: str, namespace: str = "microsoft_fara") -> str:
    """Store a note in the OKTIMAS memory layer under the fara namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def microsoft_fara_memory_search(query: str, namespace: str = "microsoft_fara", k: int = 3) -> list:
    """Search OKTIMAS memory for fara notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def microsoft_fara_get_info() -> dict:
    """Return fara integration info for discovery/registry."""
    return {
        "name": "fara",
        "repo": "https://github.com/microsoft/fara",
        "license": "MIT",
        "kind": "adapter",
        "available": _MICROSOFT_FARA_AVAILABLE,
        "load_error": _MICROSOFT_FARA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_microsoft_fara_available",
            "microsoft_fara_memory_add",
            "microsoft_fara_memory_search",
        ],
    }


__all__ = [
    "is_microsoft_fara_available",
    "microsoft_fara_memory_add",
    "microsoft_fara_memory_search",
    "microsoft_fara_get_info",
]

if _MICROSOFT_FARA_AVAILABLE:
    _logger.info("fara adapter configured")
else:
    _logger.debug("fara adapter not configured")
