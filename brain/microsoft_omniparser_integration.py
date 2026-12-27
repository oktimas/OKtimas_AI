"""OmniParser integration for OKTIMAS.

OmniParser (license CC-BY-4.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/omniparser

License: CC-BY-4.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MICROSOFT_OMNIPARSER_URL',)
_MICROSOFT_OMNIPARSER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MICROSOFT_OMNIPARSER_ENDPOINT = _val
        break
_MICROSOFT_OMNIPARSER_AVAILABLE = bool(_MICROSOFT_OMNIPARSER_ENDPOINT)
_MICROSOFT_OMNIPARSER_IMPORT_ERROR = None if _MICROSOFT_OMNIPARSER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OmniParser adapter"
)


_logger = logging.getLogger("oktimas.microsoft_omniparser")


def is_microsoft_omniparser_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MICROSOFT_OMNIPARSER_AVAILABLE


def microsoft_omniparser_memory_add(text: str, namespace: str = "microsoft_omniparser") -> str:
    """Store a note in the OKTIMAS memory layer under the OmniParser namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def microsoft_omniparser_memory_search(query: str, namespace: str = "microsoft_omniparser", k: int = 3) -> list:
    """Search OKTIMAS memory for OmniParser notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def microsoft_omniparser_get_info() -> dict:
    """Return OmniParser integration info for discovery/registry."""
    return {
        "name": "OmniParser",
        "repo": "https://github.com/microsoft/omniparser",
        "license": "CC-BY-4.0",
        "kind": "adapter",
        "available": _MICROSOFT_OMNIPARSER_AVAILABLE,
        "load_error": _MICROSOFT_OMNIPARSER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_microsoft_omniparser_available",
            "microsoft_omniparser_memory_add",
            "microsoft_omniparser_memory_search",
        ],
    }


__all__ = [
    "is_microsoft_omniparser_available",
    "microsoft_omniparser_memory_add",
    "microsoft_omniparser_memory_search",
    "microsoft_omniparser_get_info",
]

if _MICROSOFT_OMNIPARSER_AVAILABLE:
    _logger.info("OmniParser adapter configured")
else:
    _logger.debug("OmniParser adapter not configured")
