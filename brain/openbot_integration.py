"""openbot integration for OKTIMAS.

openbot (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nightly-labs/openbot

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENBOT_URL',)
_OPENBOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENBOT_ENDPOINT = _val
        break
_OPENBOT_AVAILABLE = bool(_OPENBOT_ENDPOINT)
_OPENBOT_IMPORT_ERROR = None if _OPENBOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openbot adapter"
)


_logger = logging.getLogger("oktimas.openbot")


def is_openbot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENBOT_AVAILABLE


def openbot_memory_add(text: str, namespace: str = "openbot") -> str:
    """Store a note in the OKTIMAS memory layer under the openbot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openbot_memory_search(query: str, namespace: str = "openbot", k: int = 3) -> list:
    """Search OKTIMAS memory for openbot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openbot_get_info() -> dict:
    """Return openbot integration info for discovery/registry."""
    return {
        "name": "openbot",
        "repo": "https://github.com/nightly-labs/openbot",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENBOT_AVAILABLE,
        "load_error": _OPENBOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openbot_available",
            "openbot_memory_add",
            "openbot_memory_search",
        ],
    }


__all__ = [
    "is_openbot_available",
    "openbot_memory_add",
    "openbot_memory_search",
    "openbot_get_info",
]

if _OPENBOT_AVAILABLE:
    _logger.info("openbot adapter configured")
else:
    _logger.debug("openbot adapter not configured")
