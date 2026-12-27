"""sealos integration for OKTIMAS.

sealos (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/labring/sealos

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SEALOS_URL',)
_SEALOS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SEALOS_ENDPOINT = _val
        break
_SEALOS_AVAILABLE = bool(_SEALOS_ENDPOINT)
_SEALOS_IMPORT_ERROR = None if _SEALOS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the sealos adapter"
)


_logger = logging.getLogger("oktimas.sealos")


def is_sealos_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SEALOS_AVAILABLE


def sealos_memory_add(text: str, namespace: str = "sealos") -> str:
    """Store a note in the OKTIMAS memory layer under the sealos namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sealos_memory_search(query: str, namespace: str = "sealos", k: int = 3) -> list:
    """Search OKTIMAS memory for sealos notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sealos_get_info() -> dict:
    """Return sealos integration info for discovery/registry."""
    return {
        "name": "sealos",
        "repo": "https://github.com/labring/sealos",
        "license": "unverified",
        "kind": "adapter",
        "available": _SEALOS_AVAILABLE,
        "load_error": _SEALOS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sealos_available",
            "sealos_memory_add",
            "sealos_memory_search",
        ],
    }


__all__ = [
    "is_sealos_available",
    "sealos_memory_add",
    "sealos_memory_search",
    "sealos_get_info",
]

if _SEALOS_AVAILABLE:
    _logger.info("sealos adapter configured")
else:
    _logger.debug("sealos adapter not configured")
