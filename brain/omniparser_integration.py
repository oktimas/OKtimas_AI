"""OmniParser integration for OKTIMAS.

OmniParser (MIT) [B72] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/OmniParser

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OMNIPARSER_DIR',)
_OMNIPARSER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OMNIPARSER_ENDPOINT = _val
        break
_OMNIPARSER_AVAILABLE = bool(_OMNIPARSER_ENDPOINT)
_OMNIPARSER_IMPORT_ERROR = None if _OMNIPARSER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OmniParser adapter"
)


_logger = logging.getLogger("oktimas.omniparser")


def is_omniparser_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OMNIPARSER_AVAILABLE


def omniparser_memory_add(text: str, namespace: str = "omniparser") -> str:
    """Store a note in the OKTIMAS memory layer under the OmniParser namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def omniparser_memory_search(query: str, namespace: str = "omniparser", k: int = 3) -> list:
    """Search OKTIMAS memory for OmniParser notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def omniparser_get_info() -> dict:
    """Return OmniParser integration info for discovery/registry."""
    return {
        "name": "OmniParser",
        "repo": "https://github.com/microsoft/OmniParser",
        "license": "MIT",
        "kind": "adapter",
        "available": _OMNIPARSER_AVAILABLE,
        "load_error": _OMNIPARSER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_omniparser_available",
            "omniparser_memory_add",
            "omniparser_memory_search",
        ],
    }


__all__ = [
    "is_omniparser_available",
    "omniparser_memory_add",
    "omniparser_memory_search",
    "omniparser_get_info",
]

if _OMNIPARSER_AVAILABLE:
    _logger.info("OmniParser adapter configured")
else:
    _logger.debug("OmniParser adapter not configured")
