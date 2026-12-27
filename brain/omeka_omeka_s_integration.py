"""omeka/omeka-s integration for OKTIMAS.

omeka/omeka-s (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/omeka/omeka-s

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OMEKA_OMEKA_S_URL',)
_OMEKA_OMEKA_S_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OMEKA_OMEKA_S_ENDPOINT = _val
        break
_OMEKA_OMEKA_S_AVAILABLE = bool(_OMEKA_OMEKA_S_ENDPOINT)
_OMEKA_OMEKA_S_IMPORT_ERROR = None if _OMEKA_OMEKA_S_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the omeka/omeka-s adapter"
)


_logger = logging.getLogger("oktimas.omeka_omeka_s")


def is_omeka_omeka_s_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OMEKA_OMEKA_S_AVAILABLE


def omeka_omeka_s_memory_add(text: str, namespace: str = "omeka_omeka_s") -> str:
    """Store a note in the OKTIMAS memory layer under the omeka/omeka-s namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def omeka_omeka_s_memory_search(query: str, namespace: str = "omeka_omeka_s", k: int = 3) -> list:
    """Search OKTIMAS memory for omeka/omeka-s notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def omeka_omeka_s_get_info() -> dict:
    """Return omeka/omeka-s integration info for discovery/registry."""
    return {
        "name": "omeka/omeka-s",
        "repo": "https://github.com/omeka/omeka-s",
        "license": "unverified",
        "kind": "adapter",
        "available": _OMEKA_OMEKA_S_AVAILABLE,
        "load_error": _OMEKA_OMEKA_S_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_omeka_omeka_s_available",
            "omeka_omeka_s_memory_add",
            "omeka_omeka_s_memory_search",
        ],
    }


__all__ = [
    "is_omeka_omeka_s_available",
    "omeka_omeka_s_memory_add",
    "omeka_omeka_s_memory_search",
    "omeka_omeka_s_get_info",
]

if _OMEKA_OMEKA_S_AVAILABLE:
    _logger.info("omeka/omeka-s adapter configured")
else:
    _logger.debug("omeka/omeka-s adapter not configured")
