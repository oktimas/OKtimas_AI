"""yao integration for OKTIMAS.

yao (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/yaoapp/yao

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('YAO_URL',)
_YAO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _YAO_ENDPOINT = _val
        break
_YAO_AVAILABLE = bool(_YAO_ENDPOINT)
_YAO_IMPORT_ERROR = None if _YAO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the yao adapter"
)


_logger = logging.getLogger("oktimas.yao")


def is_yao_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _YAO_AVAILABLE


def yao_memory_add(text: str, namespace: str = "yao") -> str:
    """Store a note in the OKTIMAS memory layer under the yao namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def yao_memory_search(query: str, namespace: str = "yao", k: int = 3) -> list:
    """Search OKTIMAS memory for yao notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def yao_get_info() -> dict:
    """Return yao integration info for discovery/registry."""
    return {
        "name": "yao",
        "repo": "https://github.com/yaoapp/yao",
        "license": "unverified",
        "kind": "adapter",
        "available": _YAO_AVAILABLE,
        "load_error": _YAO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_yao_available",
            "yao_memory_add",
            "yao_memory_search",
        ],
    }


__all__ = [
    "is_yao_available",
    "yao_memory_add",
    "yao_memory_search",
    "yao_get_info",
]

if _YAO_AVAILABLE:
    _logger.info("yao adapter configured")
else:
    _logger.debug("yao adapter not configured")
