"""manubot/manubot integration for OKTIMAS.

manubot/manubot (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/manubot/manubot

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MANUBOT_MANUBOT_URL',)
_MANUBOT_MANUBOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MANUBOT_MANUBOT_ENDPOINT = _val
        break
_MANUBOT_MANUBOT_AVAILABLE = bool(_MANUBOT_MANUBOT_ENDPOINT)
_MANUBOT_MANUBOT_IMPORT_ERROR = None if _MANUBOT_MANUBOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the manubot/manubot adapter"
)


_logger = logging.getLogger("oktimas.manubot_manubot")


def is_manubot_manubot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MANUBOT_MANUBOT_AVAILABLE


def manubot_manubot_memory_add(text: str, namespace: str = "manubot_manubot") -> str:
    """Store a note in the OKTIMAS memory layer under the manubot/manubot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def manubot_manubot_memory_search(query: str, namespace: str = "manubot_manubot", k: int = 3) -> list:
    """Search OKTIMAS memory for manubot/manubot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def manubot_manubot_get_info() -> dict:
    """Return manubot/manubot integration info for discovery/registry."""
    return {
        "name": "manubot/manubot",
        "repo": "https://github.com/manubot/manubot",
        "license": "unverified",
        "kind": "adapter",
        "available": _MANUBOT_MANUBOT_AVAILABLE,
        "load_error": _MANUBOT_MANUBOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_manubot_manubot_available",
            "manubot_manubot_memory_add",
            "manubot_manubot_memory_search",
        ],
    }


__all__ = [
    "is_manubot_manubot_available",
    "manubot_manubot_memory_add",
    "manubot_manubot_memory_search",
    "manubot_manubot_get_info",
]

if _MANUBOT_MANUBOT_AVAILABLE:
    _logger.info("manubot/manubot adapter configured")
else:
    _logger.debug("manubot/manubot adapter not configured")
