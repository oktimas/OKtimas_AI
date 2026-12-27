"""ego-lite integration for OKTIMAS.

ego-lite (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/citrolabs/ego-lite

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EGO_LITE_URL',)
_EGO_LITE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EGO_LITE_ENDPOINT = _val
        break
_EGO_LITE_AVAILABLE = bool(_EGO_LITE_ENDPOINT)
_EGO_LITE_IMPORT_ERROR = None if _EGO_LITE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ego-lite adapter"
)


_logger = logging.getLogger("oktimas.ego_lite")


def is_ego_lite_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EGO_LITE_AVAILABLE


def ego_lite_memory_add(text: str, namespace: str = "ego_lite") -> str:
    """Store a note in the OKTIMAS memory layer under the ego-lite namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ego_lite_memory_search(query: str, namespace: str = "ego_lite", k: int = 3) -> list:
    """Search OKTIMAS memory for ego-lite notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ego_lite_get_info() -> dict:
    """Return ego-lite integration info for discovery/registry."""
    return {
        "name": "ego-lite",
        "repo": "https://github.com/citrolabs/ego-lite",
        "license": "unverified",
        "kind": "adapter",
        "available": _EGO_LITE_AVAILABLE,
        "load_error": _EGO_LITE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ego_lite_available",
            "ego_lite_memory_add",
            "ego_lite_memory_search",
        ],
    }


__all__ = [
    "is_ego_lite_available",
    "ego_lite_memory_add",
    "ego_lite_memory_search",
    "ego_lite_get_info",
]

if _EGO_LITE_AVAILABLE:
    _logger.info("ego-lite adapter configured")
else:
    _logger.debug("ego-lite adapter not configured")
