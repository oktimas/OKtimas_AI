"""goutoujunshi integration for OKTIMAS.

goutoujunshi (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/shengjidaguai-china/goutoujunshi

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GOUTOUJUNSHI_URL',)
_GOUTOUJUNSHI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GOUTOUJUNSHI_ENDPOINT = _val
        break
_GOUTOUJUNSHI_AVAILABLE = bool(_GOUTOUJUNSHI_ENDPOINT)
_GOUTOUJUNSHI_IMPORT_ERROR = None if _GOUTOUJUNSHI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the goutoujunshi adapter"
)


_logger = logging.getLogger("oktimas.goutoujunshi")


def is_goutoujunshi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GOUTOUJUNSHI_AVAILABLE


def goutoujunshi_memory_add(text: str, namespace: str = "goutoujunshi") -> str:
    """Store a note in the OKTIMAS memory layer under the goutoujunshi namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def goutoujunshi_memory_search(query: str, namespace: str = "goutoujunshi", k: int = 3) -> list:
    """Search OKTIMAS memory for goutoujunshi notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def goutoujunshi_get_info() -> dict:
    """Return goutoujunshi integration info for discovery/registry."""
    return {
        "name": "goutoujunshi",
        "repo": "https://github.com/shengjidaguai-china/goutoujunshi",
        "license": "unverified",
        "kind": "adapter",
        "available": _GOUTOUJUNSHI_AVAILABLE,
        "load_error": _GOUTOUJUNSHI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_goutoujunshi_available",
            "goutoujunshi_memory_add",
            "goutoujunshi_memory_search",
        ],
    }


__all__ = [
    "is_goutoujunshi_available",
    "goutoujunshi_memory_add",
    "goutoujunshi_memory_search",
    "goutoujunshi_get_info",
]

if _GOUTOUJUNSHI_AVAILABLE:
    _logger.info("goutoujunshi adapter configured")
else:
    _logger.debug("goutoujunshi adapter not configured")
