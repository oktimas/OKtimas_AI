"""WeKnora integration for OKTIMAS.

WeKnora (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Tencent/WeKnora

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WEKNORA_URL',)
_WEKNORA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WEKNORA_ENDPOINT = _val
        break
_WEKNORA_AVAILABLE = bool(_WEKNORA_ENDPOINT)
_WEKNORA_IMPORT_ERROR = None if _WEKNORA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the WeKnora adapter"
)


_logger = logging.getLogger("oktimas.weknora")


def is_weknora_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WEKNORA_AVAILABLE


def weknora_memory_add(text: str, namespace: str = "weknora") -> str:
    """Store a note in the OKTIMAS memory layer under the WeKnora namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def weknora_memory_search(query: str, namespace: str = "weknora", k: int = 3) -> list:
    """Search OKTIMAS memory for WeKnora notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def weknora_get_info() -> dict:
    """Return WeKnora integration info for discovery/registry."""
    return {
        "name": "WeKnora",
        "repo": "https://github.com/Tencent/WeKnora",
        "license": "unverified",
        "kind": "adapter",
        "available": _WEKNORA_AVAILABLE,
        "load_error": _WEKNORA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_weknora_available",
            "weknora_memory_add",
            "weknora_memory_search",
        ],
    }


__all__ = [
    "is_weknora_available",
    "weknora_memory_add",
    "weknora_memory_search",
    "weknora_get_info",
]

if _WEKNORA_AVAILABLE:
    _logger.info("WeKnora adapter configured")
else:
    _logger.debug("WeKnora adapter not configured")
