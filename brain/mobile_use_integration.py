"""mobile-use integration for OKTIMAS.

mobile-use (Apache-2.0) [102] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/minitap-ai/mobile-use

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MOBILE_USE_URL',)
_MOBILE_USE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOBILE_USE_ENDPOINT = _val
        break
_MOBILE_USE_AVAILABLE = bool(_MOBILE_USE_ENDPOINT)
_MOBILE_USE_IMPORT_ERROR = None if _MOBILE_USE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mobile-use adapter"
)


_logger = logging.getLogger("oktimas.mobile_use")


def is_mobile_use_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOBILE_USE_AVAILABLE


def mobile_use_memory_add(text: str, namespace: str = "mobile_use") -> str:
    """Store a note in the OKTIMAS memory layer under the mobile-use namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mobile_use_memory_search(query: str, namespace: str = "mobile_use", k: int = 3) -> list:
    """Search OKTIMAS memory for mobile-use notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mobile_use_get_info() -> dict:
    """Return mobile-use integration info for discovery/registry."""
    return {
        "name": "mobile-use",
        "repo": "https://github.com/minitap-ai/mobile-use",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _MOBILE_USE_AVAILABLE,
        "load_error": _MOBILE_USE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mobile_use_available",
            "mobile_use_memory_add",
            "mobile_use_memory_search",
        ],
    }


__all__ = [
    "is_mobile_use_available",
    "mobile_use_memory_add",
    "mobile_use_memory_search",
    "mobile_use_get_info",
]

if _MOBILE_USE_AVAILABLE:
    _logger.info("mobile-use adapter configured")
else:
    _logger.debug("mobile-use adapter not configured")
