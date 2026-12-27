"""openboxes/openboxes-core integration for OKTIMAS.

openboxes/openboxes-core (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openboxes/openboxes-core

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENBOXES_OPENBOXES_CORE_URL',)
_OPENBOXES_OPENBOXES_CORE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENBOXES_OPENBOXES_CORE_ENDPOINT = _val
        break
_OPENBOXES_OPENBOXES_CORE_AVAILABLE = bool(_OPENBOXES_OPENBOXES_CORE_ENDPOINT)
_OPENBOXES_OPENBOXES_CORE_IMPORT_ERROR = None if _OPENBOXES_OPENBOXES_CORE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openboxes/openboxes-core adapter"
)


_logger = logging.getLogger("oktimas.openboxes_openboxes_core")


def is_openboxes_openboxes_core_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENBOXES_OPENBOXES_CORE_AVAILABLE


def openboxes_openboxes_core_memory_add(text: str, namespace: str = "openboxes_openboxes_core") -> str:
    """Store a note in the OKTIMAS memory layer under the openboxes/openboxes-core namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openboxes_openboxes_core_memory_search(query: str, namespace: str = "openboxes_openboxes_core", k: int = 3) -> list:
    """Search OKTIMAS memory for openboxes/openboxes-core notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openboxes_openboxes_core_get_info() -> dict:
    """Return openboxes/openboxes-core integration info for discovery/registry."""
    return {
        "name": "openboxes/openboxes-core",
        "repo": "https://github.com/openboxes/openboxes-core",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENBOXES_OPENBOXES_CORE_AVAILABLE,
        "load_error": _OPENBOXES_OPENBOXES_CORE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openboxes_openboxes_core_available",
            "openboxes_openboxes_core_memory_add",
            "openboxes_openboxes_core_memory_search",
        ],
    }


__all__ = [
    "is_openboxes_openboxes_core_available",
    "openboxes_openboxes_core_memory_add",
    "openboxes_openboxes_core_memory_search",
    "openboxes_openboxes_core_get_info",
]

if _OPENBOXES_OPENBOXES_CORE_AVAILABLE:
    _logger.info("openboxes/openboxes-core adapter configured")
else:
    _logger.debug("openboxes/openboxes-core adapter not configured")
