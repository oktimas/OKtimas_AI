"""adapt_framework integration for OKTIMAS.

adapt_framework (unverified) [1402] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/adaptlearning/adapt_framework

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ADAPT_FRAMEWORK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ADAPT_FRAMEWORK_ENDPOINT = _val
        break
_ADAPT_FRAMEWORK_AVAILABLE = bool(_ADAPT_FRAMEWORK_ENDPOINT)
_ADAPT_FRAMEWORK_IMPORT_ERROR = None if _ADAPT_FRAMEWORK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the adapt_framework adapter"
)


_logger = logging.getLogger("oktimas.adapt_framework")


def is_adapt_framework_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ADAPT_FRAMEWORK_AVAILABLE


def adapt_framework_memory_add(text: str, namespace: str = "adapt_framework") -> str:
    """Store a note in the OKTIMAS memory layer under the adapt_framework namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def adapt_framework_memory_search(query: str, namespace: str = "adapt_framework", k: int = 3) -> list:
    """Search OKTIMAS memory for adapt_framework notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def adapt_framework_get_info() -> dict:
    """Return adapt_framework integration info for discovery/registry."""
    return {
        "name": "adapt_framework",
        "repo": "https://github.com/adaptlearning/adapt_framework",
        "license": "unverified",
        "kind": "adapter",
        "available": _ADAPT_FRAMEWORK_AVAILABLE,
        "load_error": _ADAPT_FRAMEWORK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_adapt_framework_available",
            "adapt_framework_memory_add",
            "adapt_framework_memory_search",
        ],
    }


__all__ = [
    "is_adapt_framework_available",
    "adapt_framework_memory_add",
    "adapt_framework_memory_search",
    "adapt_framework_get_info",
]

if _ADAPT_FRAMEWORK_AVAILABLE:
    _logger.info("adapt_framework adapter configured")
else:
    _logger.debug("adapt_framework adapter not configured")
