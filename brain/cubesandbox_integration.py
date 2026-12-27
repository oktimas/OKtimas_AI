"""CubeSandbox integration for OKTIMAS.

CubeSandbox (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TencentCloud/CubeSandbox

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CUBESANDBOX_URL',)
_CUBESANDBOX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CUBESANDBOX_ENDPOINT = _val
        break
_CUBESANDBOX_AVAILABLE = bool(_CUBESANDBOX_ENDPOINT)
_CUBESANDBOX_IMPORT_ERROR = None if _CUBESANDBOX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CubeSandbox adapter"
)


_logger = logging.getLogger("oktimas.cubesandbox")


def is_cubesandbox_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CUBESANDBOX_AVAILABLE


def cubesandbox_memory_add(text: str, namespace: str = "cubesandbox") -> str:
    """Store a note in the OKTIMAS memory layer under the CubeSandbox namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cubesandbox_memory_search(query: str, namespace: str = "cubesandbox", k: int = 3) -> list:
    """Search OKTIMAS memory for CubeSandbox notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cubesandbox_get_info() -> dict:
    """Return CubeSandbox integration info for discovery/registry."""
    return {
        "name": "CubeSandbox",
        "repo": "https://github.com/TencentCloud/CubeSandbox",
        "license": "unverified",
        "kind": "adapter",
        "available": _CUBESANDBOX_AVAILABLE,
        "load_error": _CUBESANDBOX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cubesandbox_available",
            "cubesandbox_memory_add",
            "cubesandbox_memory_search",
        ],
    }


__all__ = [
    "is_cubesandbox_available",
    "cubesandbox_memory_add",
    "cubesandbox_memory_search",
    "cubesandbox_get_info",
]

if _CUBESANDBOX_AVAILABLE:
    _logger.info("CubeSandbox adapter configured")
else:
    _logger.debug("CubeSandbox adapter not configured")
