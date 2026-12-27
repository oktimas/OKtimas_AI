"""ouroboros integration for OKTIMAS.

ouroboros (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/q00/ouroboros

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OUROBOROS_URL',)
_OUROBOROS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OUROBOROS_ENDPOINT = _val
        break
_OUROBOROS_AVAILABLE = bool(_OUROBOROS_ENDPOINT)
_OUROBOROS_IMPORT_ERROR = None if _OUROBOROS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ouroboros adapter"
)


_logger = logging.getLogger("oktimas.ouroboros")


def is_ouroboros_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OUROBOROS_AVAILABLE


def ouroboros_memory_add(text: str, namespace: str = "ouroboros") -> str:
    """Store a note in the OKTIMAS memory layer under the ouroboros namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ouroboros_memory_search(query: str, namespace: str = "ouroboros", k: int = 3) -> list:
    """Search OKTIMAS memory for ouroboros notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ouroboros_get_info() -> dict:
    """Return ouroboros integration info for discovery/registry."""
    return {
        "name": "ouroboros",
        "repo": "https://github.com/q00/ouroboros",
        "license": "unverified",
        "kind": "adapter",
        "available": _OUROBOROS_AVAILABLE,
        "load_error": _OUROBOROS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ouroboros_available",
            "ouroboros_memory_add",
            "ouroboros_memory_search",
        ],
    }


__all__ = [
    "is_ouroboros_available",
    "ouroboros_memory_add",
    "ouroboros_memory_search",
    "ouroboros_get_info",
]

if _OUROBOROS_AVAILABLE:
    _logger.info("ouroboros adapter configured")
else:
    _logger.debug("ouroboros adapter not configured")
