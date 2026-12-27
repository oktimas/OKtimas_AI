"""grok-build integration for OKTIMAS.

grok-build (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/xai-org/grok-build

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GROK_BUILD_URL',)
_GROK_BUILD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GROK_BUILD_ENDPOINT = _val
        break
_GROK_BUILD_AVAILABLE = bool(_GROK_BUILD_ENDPOINT)
_GROK_BUILD_IMPORT_ERROR = None if _GROK_BUILD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the grok-build adapter"
)


_logger = logging.getLogger("oktimas.grok_build")


def is_grok_build_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GROK_BUILD_AVAILABLE


def grok_build_memory_add(text: str, namespace: str = "grok_build") -> str:
    """Store a note in the OKTIMAS memory layer under the grok-build namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def grok_build_memory_search(query: str, namespace: str = "grok_build", k: int = 3) -> list:
    """Search OKTIMAS memory for grok-build notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def grok_build_get_info() -> dict:
    """Return grok-build integration info for discovery/registry."""
    return {
        "name": "grok-build",
        "repo": "https://github.com/xai-org/grok-build",
        "license": "unverified",
        "kind": "adapter",
        "available": _GROK_BUILD_AVAILABLE,
        "load_error": _GROK_BUILD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_grok_build_available",
            "grok_build_memory_add",
            "grok_build_memory_search",
        ],
    }


__all__ = [
    "is_grok_build_available",
    "grok_build_memory_add",
    "grok_build_memory_search",
    "grok_build_get_info",
]

if _GROK_BUILD_AVAILABLE:
    _logger.info("grok-build adapter configured")
else:
    _logger.debug("grok-build adapter not configured")
