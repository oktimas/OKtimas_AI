"""aigne-framework integration for OKTIMAS.

aigne-framework (NOASSERTION) [157] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/AIGNE-io/aigne-framework

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AIGNE_FRAMEWORK_URL',)
_AIGNE_FRAMEWORK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AIGNE_FRAMEWORK_ENDPOINT = _val
        break
_AIGNE_FRAMEWORK_AVAILABLE = bool(_AIGNE_FRAMEWORK_ENDPOINT)
_AIGNE_FRAMEWORK_IMPORT_ERROR = None if _AIGNE_FRAMEWORK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the aigne-framework adapter"
)


_logger = logging.getLogger("oktimas.aigne_framework")


def is_aigne_framework_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AIGNE_FRAMEWORK_AVAILABLE


def aigne_framework_memory_add(text: str, namespace: str = "aigne_framework") -> str:
    """Store a note in the OKTIMAS memory layer under the aigne-framework namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aigne_framework_memory_search(query: str, namespace: str = "aigne_framework", k: int = 3) -> list:
    """Search OKTIMAS memory for aigne-framework notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aigne_framework_get_info() -> dict:
    """Return aigne-framework integration info for discovery/registry."""
    return {
        "name": "aigne-framework",
        "repo": "https://github.com/AIGNE-io/aigne-framework",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _AIGNE_FRAMEWORK_AVAILABLE,
        "load_error": _AIGNE_FRAMEWORK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aigne_framework_available",
            "aigne_framework_memory_add",
            "aigne_framework_memory_search",
        ],
    }


__all__ = [
    "is_aigne_framework_available",
    "aigne_framework_memory_add",
    "aigne_framework_memory_search",
    "aigne_framework_get_info",
]

if _AIGNE_FRAMEWORK_AVAILABLE:
    _logger.info("aigne-framework adapter configured")
else:
    _logger.debug("aigne-framework adapter not configured")
