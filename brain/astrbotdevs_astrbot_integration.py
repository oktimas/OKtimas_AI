"""AstrBot integration for OKTIMAS.

AstrBot (license AGPL-3.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/astrbotdevs/astrbot

License: AGPL-3.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ASTRBOTDEVS_ASTRBOT_URL',)
_ASTRBOTDEVS_ASTRBOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ASTRBOTDEVS_ASTRBOT_ENDPOINT = _val
        break
_ASTRBOTDEVS_ASTRBOT_AVAILABLE = bool(_ASTRBOTDEVS_ASTRBOT_ENDPOINT)
_ASTRBOTDEVS_ASTRBOT_IMPORT_ERROR = None if _ASTRBOTDEVS_ASTRBOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AstrBot adapter"
)


_logger = logging.getLogger("oktimas.astrbotdevs_astrbot")


def is_astrbotdevs_astrbot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ASTRBOTDEVS_ASTRBOT_AVAILABLE


def astrbotdevs_astrbot_memory_add(text: str, namespace: str = "astrbotdevs_astrbot") -> str:
    """Store a note in the OKTIMAS memory layer under the AstrBot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def astrbotdevs_astrbot_memory_search(query: str, namespace: str = "astrbotdevs_astrbot", k: int = 3) -> list:
    """Search OKTIMAS memory for AstrBot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def astrbotdevs_astrbot_get_info() -> dict:
    """Return AstrBot integration info for discovery/registry."""
    return {
        "name": "AstrBot",
        "repo": "https://github.com/astrbotdevs/astrbot",
        "license": "AGPL-3.0",
        "kind": "adapter",
        "available": _ASTRBOTDEVS_ASTRBOT_AVAILABLE,
        "load_error": _ASTRBOTDEVS_ASTRBOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_astrbotdevs_astrbot_available",
            "astrbotdevs_astrbot_memory_add",
            "astrbotdevs_astrbot_memory_search",
        ],
    }


__all__ = [
    "is_astrbotdevs_astrbot_available",
    "astrbotdevs_astrbot_memory_add",
    "astrbotdevs_astrbot_memory_search",
    "astrbotdevs_astrbot_get_info",
]

if _ASTRBOTDEVS_ASTRBOT_AVAILABLE:
    _logger.info("AstrBot adapter configured")
else:
    _logger.debug("AstrBot adapter not configured")
