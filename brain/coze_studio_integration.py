"""Coze Studio integration for OKTIMAS.

Coze Studio (unverified) [306] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/coze-dev/coze-studio

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COZE_STUDIO_URL',)
_COZE_STUDIO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COZE_STUDIO_ENDPOINT = _val
        break
_COZE_STUDIO_AVAILABLE = bool(_COZE_STUDIO_ENDPOINT)
_COZE_STUDIO_IMPORT_ERROR = None if _COZE_STUDIO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Coze Studio adapter"
)


_logger = logging.getLogger("oktimas.coze_studio")


def is_coze_studio_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COZE_STUDIO_AVAILABLE


def coze_studio_memory_add(text: str, namespace: str = "coze_studio") -> str:
    """Store a note in the OKTIMAS memory layer under the Coze Studio namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def coze_studio_memory_search(query: str, namespace: str = "coze_studio", k: int = 3) -> list:
    """Search OKTIMAS memory for Coze Studio notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def coze_studio_get_info() -> dict:
    """Return Coze Studio integration info for discovery/registry."""
    return {
        "name": "Coze Studio",
        "repo": "https://github.com/coze-dev/coze-studio",
        "license": "unverified",
        "kind": "adapter",
        "available": _COZE_STUDIO_AVAILABLE,
        "load_error": _COZE_STUDIO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_coze_studio_available",
            "coze_studio_memory_add",
            "coze_studio_memory_search",
        ],
    }


__all__ = [
    "is_coze_studio_available",
    "coze_studio_memory_add",
    "coze_studio_memory_search",
    "coze_studio_get_info",
]

if _COZE_STUDIO_AVAILABLE:
    _logger.info("Coze Studio adapter configured")
else:
    _logger.debug("Coze Studio adapter not configured")
