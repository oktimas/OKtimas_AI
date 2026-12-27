"""edx-platform integration for OKTIMAS.

edx-platform (unverified) [1349] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openedx/openedx-platform

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_EDX_PLATFORM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EDX_PLATFORM_ENDPOINT = _val
        break
_EDX_PLATFORM_AVAILABLE = bool(_EDX_PLATFORM_ENDPOINT)
_EDX_PLATFORM_IMPORT_ERROR = None if _EDX_PLATFORM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the edx-platform adapter"
)


_logger = logging.getLogger("oktimas.edx_platform")


def is_edx_platform_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EDX_PLATFORM_AVAILABLE


def edx_platform_memory_add(text: str, namespace: str = "edx_platform") -> str:
    """Store a note in the OKTIMAS memory layer under the edx-platform namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def edx_platform_memory_search(query: str, namespace: str = "edx_platform", k: int = 3) -> list:
    """Search OKTIMAS memory for edx-platform notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def edx_platform_get_info() -> dict:
    """Return edx-platform integration info for discovery/registry."""
    return {
        "name": "edx-platform",
        "repo": "https://github.com/openedx/openedx-platform",
        "license": "unverified",
        "kind": "adapter",
        "available": _EDX_PLATFORM_AVAILABLE,
        "load_error": _EDX_PLATFORM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_edx_platform_available",
            "edx_platform_memory_add",
            "edx_platform_memory_search",
        ],
    }


__all__ = [
    "is_edx_platform_available",
    "edx_platform_memory_add",
    "edx_platform_memory_search",
    "edx_platform_get_info",
]

if _EDX_PLATFORM_AVAILABLE:
    _logger.info("edx-platform adapter configured")
else:
    _logger.debug("edx-platform adapter not configured")
