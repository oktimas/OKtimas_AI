"""ian-xiaohei-illustrations integration for OKTIMAS.

ian-xiaohei-illustrations (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/helloianneo/ian-xiaohei-illustrations

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('IAN_XIAOHEI_ILLUSTRATIONS_URL',)
_IAN_XIAOHEI_ILLUSTRATIONS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _IAN_XIAOHEI_ILLUSTRATIONS_ENDPOINT = _val
        break
_IAN_XIAOHEI_ILLUSTRATIONS_AVAILABLE = bool(_IAN_XIAOHEI_ILLUSTRATIONS_ENDPOINT)
_IAN_XIAOHEI_ILLUSTRATIONS_IMPORT_ERROR = None if _IAN_XIAOHEI_ILLUSTRATIONS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ian-xiaohei-illustrations adapter"
)


_logger = logging.getLogger("oktimas.ian_xiaohei_illustrations")


def is_ian_xiaohei_illustrations_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _IAN_XIAOHEI_ILLUSTRATIONS_AVAILABLE


def ian_xiaohei_illustrations_memory_add(text: str, namespace: str = "ian_xiaohei_illustrations") -> str:
    """Store a note in the OKTIMAS memory layer under the ian-xiaohei-illustrations namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ian_xiaohei_illustrations_memory_search(query: str, namespace: str = "ian_xiaohei_illustrations", k: int = 3) -> list:
    """Search OKTIMAS memory for ian-xiaohei-illustrations notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ian_xiaohei_illustrations_get_info() -> dict:
    """Return ian-xiaohei-illustrations integration info for discovery/registry."""
    return {
        "name": "ian-xiaohei-illustrations",
        "repo": "https://github.com/helloianneo/ian-xiaohei-illustrations",
        "license": "unverified",
        "kind": "adapter",
        "available": _IAN_XIAOHEI_ILLUSTRATIONS_AVAILABLE,
        "load_error": _IAN_XIAOHEI_ILLUSTRATIONS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ian_xiaohei_illustrations_available",
            "ian_xiaohei_illustrations_memory_add",
            "ian_xiaohei_illustrations_memory_search",
        ],
    }


__all__ = [
    "is_ian_xiaohei_illustrations_available",
    "ian_xiaohei_illustrations_memory_add",
    "ian_xiaohei_illustrations_memory_search",
    "ian_xiaohei_illustrations_get_info",
]

if _IAN_XIAOHEI_ILLUSTRATIONS_AVAILABLE:
    _logger.info("ian-xiaohei-illustrations adapter configured")
else:
    _logger.debug("ian-xiaohei-illustrations adapter not configured")
