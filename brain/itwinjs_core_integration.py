"""iTwin.js integration for OKTIMAS.

iTwin.js (unverified) [871] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/iTwin/itwinjs-core

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ITWINJS_CORE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ITWINJS_CORE_ENDPOINT = _val
        break
_ITWINJS_CORE_AVAILABLE = bool(_ITWINJS_CORE_ENDPOINT)
_ITWINJS_CORE_IMPORT_ERROR = None if _ITWINJS_CORE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the iTwin.js adapter"
)


_logger = logging.getLogger("oktimas.itwinjs_core")


def is_itwinjs_core_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ITWINJS_CORE_AVAILABLE


def itwinjs_core_memory_add(text: str, namespace: str = "itwinjs_core") -> str:
    """Store a note in the OKTIMAS memory layer under the iTwin.js namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def itwinjs_core_memory_search(query: str, namespace: str = "itwinjs_core", k: int = 3) -> list:
    """Search OKTIMAS memory for iTwin.js notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def itwinjs_core_get_info() -> dict:
    """Return iTwin.js integration info for discovery/registry."""
    return {
        "name": "iTwin.js",
        "repo": "https://github.com/iTwin/itwinjs-core",
        "license": "unverified",
        "kind": "adapter",
        "available": _ITWINJS_CORE_AVAILABLE,
        "load_error": _ITWINJS_CORE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_itwinjs_core_available",
            "itwinjs_core_memory_add",
            "itwinjs_core_memory_search",
        ],
    }


__all__ = [
    "is_itwinjs_core_available",
    "itwinjs_core_memory_add",
    "itwinjs_core_memory_search",
    "itwinjs_core_get_info",
]

if _ITWINJS_CORE_AVAILABLE:
    _logger.info("iTwin.js adapter configured")
else:
    _logger.debug("iTwin.js adapter not configured")
