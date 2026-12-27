"""steampipe integration for OKTIMAS.

steampipe (unverified) [1594] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/turbot/steampipe

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_STEAMPIPE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STEAMPIPE_ENDPOINT = _val
        break
_STEAMPIPE_AVAILABLE = bool(_STEAMPIPE_ENDPOINT)
_STEAMPIPE_IMPORT_ERROR = None if _STEAMPIPE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the steampipe adapter"
)


_logger = logging.getLogger("oktimas.steampipe")


def is_steampipe_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STEAMPIPE_AVAILABLE


def steampipe_memory_add(text: str, namespace: str = "steampipe") -> str:
    """Store a note in the OKTIMAS memory layer under the steampipe namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def steampipe_memory_search(query: str, namespace: str = "steampipe", k: int = 3) -> list:
    """Search OKTIMAS memory for steampipe notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def steampipe_get_info() -> dict:
    """Return steampipe integration info for discovery/registry."""
    return {
        "name": "steampipe",
        "repo": "https://github.com/turbot/steampipe",
        "license": "unverified",
        "kind": "adapter",
        "available": _STEAMPIPE_AVAILABLE,
        "load_error": _STEAMPIPE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_steampipe_available",
            "steampipe_memory_add",
            "steampipe_memory_search",
        ],
    }


__all__ = [
    "is_steampipe_available",
    "steampipe_memory_add",
    "steampipe_memory_search",
    "steampipe_get_info",
]

if _STEAMPIPE_AVAILABLE:
    _logger.info("steampipe adapter configured")
else:
    _logger.debug("steampipe adapter not configured")
