"""GothenburgBitFactory/taskwarrior integration for OKTIMAS.

GothenburgBitFactory/taskwarrior (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/GothenburgBitFactory/taskwarrior

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GOTHENBURGBITFACTORY_TASKWARRIOR_URL',)
_GOTHENBURGBITFACTORY_TASKWARRIOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GOTHENBURGBITFACTORY_TASKWARRIOR_ENDPOINT = _val
        break
_GOTHENBURGBITFACTORY_TASKWARRIOR_AVAILABLE = bool(_GOTHENBURGBITFACTORY_TASKWARRIOR_ENDPOINT)
_GOTHENBURGBITFACTORY_TASKWARRIOR_IMPORT_ERROR = None if _GOTHENBURGBITFACTORY_TASKWARRIOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GothenburgBitFactory/taskwarrior adapter"
)


_logger = logging.getLogger("oktimas.gothenburgbitfactory_taskwarrior")


def is_gothenburgbitfactory_taskwarrior_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GOTHENBURGBITFACTORY_TASKWARRIOR_AVAILABLE


def gothenburgbitfactory_taskwarrior_memory_add(text: str, namespace: str = "gothenburgbitfactory_taskwarrior") -> str:
    """Store a note in the OKTIMAS memory layer under the GothenburgBitFactory/taskwarrior namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gothenburgbitfactory_taskwarrior_memory_search(query: str, namespace: str = "gothenburgbitfactory_taskwarrior", k: int = 3) -> list:
    """Search OKTIMAS memory for GothenburgBitFactory/taskwarrior notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gothenburgbitfactory_taskwarrior_get_info() -> dict:
    """Return GothenburgBitFactory/taskwarrior integration info for discovery/registry."""
    return {
        "name": "GothenburgBitFactory/taskwarrior",
        "repo": "https://github.com/GothenburgBitFactory/taskwarrior",
        "license": "unverified",
        "kind": "adapter",
        "available": _GOTHENBURGBITFACTORY_TASKWARRIOR_AVAILABLE,
        "load_error": _GOTHENBURGBITFACTORY_TASKWARRIOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gothenburgbitfactory_taskwarrior_available",
            "gothenburgbitfactory_taskwarrior_memory_add",
            "gothenburgbitfactory_taskwarrior_memory_search",
        ],
    }


__all__ = [
    "is_gothenburgbitfactory_taskwarrior_available",
    "gothenburgbitfactory_taskwarrior_memory_add",
    "gothenburgbitfactory_taskwarrior_memory_search",
    "gothenburgbitfactory_taskwarrior_get_info",
]

if _GOTHENBURGBITFACTORY_TASKWARRIOR_AVAILABLE:
    _logger.info("GothenburgBitFactory/taskwarrior adapter configured")
else:
    _logger.debug("GothenburgBitFactory/taskwarrior adapter not configured")
