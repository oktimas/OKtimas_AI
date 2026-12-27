"""Agentlas-OS integration for OKTIMAS.

Agentlas-OS (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/agentlas-ai/Agentlas-OS

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTLAS_OS_URL',)
_AGENTLAS_OS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTLAS_OS_ENDPOINT = _val
        break
_AGENTLAS_OS_AVAILABLE = bool(_AGENTLAS_OS_ENDPOINT)
_AGENTLAS_OS_IMPORT_ERROR = None if _AGENTLAS_OS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Agentlas-OS adapter"
)


_logger = logging.getLogger("oktimas.agentlas_os")


def is_agentlas_os_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTLAS_OS_AVAILABLE


def agentlas_os_memory_add(text: str, namespace: str = "agentlas_os") -> str:
    """Store a note in the OKTIMAS memory layer under the Agentlas-OS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentlas_os_memory_search(query: str, namespace: str = "agentlas_os", k: int = 3) -> list:
    """Search OKTIMAS memory for Agentlas-OS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentlas_os_get_info() -> dict:
    """Return Agentlas-OS integration info for discovery/registry."""
    return {
        "name": "Agentlas-OS",
        "repo": "https://github.com/agentlas-ai/Agentlas-OS",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENTLAS_OS_AVAILABLE,
        "load_error": _AGENTLAS_OS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agentlas_os_available",
            "agentlas_os_memory_add",
            "agentlas_os_memory_search",
        ],
    }


__all__ = [
    "is_agentlas_os_available",
    "agentlas_os_memory_add",
    "agentlas_os_memory_search",
    "agentlas_os_get_info",
]

if _AGENTLAS_OS_AVAILABLE:
    _logger.info("Agentlas-OS adapter configured")
else:
    _logger.debug("Agentlas-OS adapter not configured")
