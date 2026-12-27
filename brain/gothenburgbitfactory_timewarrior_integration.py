"""GothenburgBitFactory/timewarrior integration for OKTIMAS.

GothenburgBitFactory/timewarrior (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/GothenburgBitFactory/timewarrior

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GOTHENBURGBITFACTORY_TIMEWARRIOR_URL',)
_GOTHENBURGBITFACTORY_TIMEWARRIOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GOTHENBURGBITFACTORY_TIMEWARRIOR_ENDPOINT = _val
        break
_GOTHENBURGBITFACTORY_TIMEWARRIOR_AVAILABLE = bool(_GOTHENBURGBITFACTORY_TIMEWARRIOR_ENDPOINT)
_GOTHENBURGBITFACTORY_TIMEWARRIOR_IMPORT_ERROR = None if _GOTHENBURGBITFACTORY_TIMEWARRIOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GothenburgBitFactory/timewarrior adapter"
)


_logger = logging.getLogger("oktimas.gothenburgbitfactory_timewarrior")


def is_gothenburgbitfactory_timewarrior_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GOTHENBURGBITFACTORY_TIMEWARRIOR_AVAILABLE


def gothenburgbitfactory_timewarrior_memory_add(text: str, namespace: str = "gothenburgbitfactory_timewarrior") -> str:
    """Store a note in the OKTIMAS memory layer under the GothenburgBitFactory/timewarrior namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gothenburgbitfactory_timewarrior_memory_search(query: str, namespace: str = "gothenburgbitfactory_timewarrior", k: int = 3) -> list:
    """Search OKTIMAS memory for GothenburgBitFactory/timewarrior notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gothenburgbitfactory_timewarrior_get_info() -> dict:
    """Return GothenburgBitFactory/timewarrior integration info for discovery/registry."""
    return {
        "name": "GothenburgBitFactory/timewarrior",
        "repo": "https://github.com/GothenburgBitFactory/timewarrior",
        "license": "unverified",
        "kind": "adapter",
        "available": _GOTHENBURGBITFACTORY_TIMEWARRIOR_AVAILABLE,
        "load_error": _GOTHENBURGBITFACTORY_TIMEWARRIOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gothenburgbitfactory_timewarrior_available",
            "gothenburgbitfactory_timewarrior_memory_add",
            "gothenburgbitfactory_timewarrior_memory_search",
        ],
    }


__all__ = [
    "is_gothenburgbitfactory_timewarrior_available",
    "gothenburgbitfactory_timewarrior_memory_add",
    "gothenburgbitfactory_timewarrior_memory_search",
    "gothenburgbitfactory_timewarrior_get_info",
]

if _GOTHENBURGBITFACTORY_TIMEWARRIOR_AVAILABLE:
    _logger.info("GothenburgBitFactory/timewarrior adapter configured")
else:
    _logger.debug("GothenburgBitFactory/timewarrior adapter not configured")
