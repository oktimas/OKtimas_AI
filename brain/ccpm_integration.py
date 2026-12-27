"""ccpm integration for OKTIMAS.

ccpm (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/automazeio/ccpm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CCPM_URL',)
_CCPM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CCPM_ENDPOINT = _val
        break
_CCPM_AVAILABLE = bool(_CCPM_ENDPOINT)
_CCPM_IMPORT_ERROR = None if _CCPM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ccpm adapter"
)


_logger = logging.getLogger("oktimas.ccpm")


def is_ccpm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CCPM_AVAILABLE


def ccpm_memory_add(text: str, namespace: str = "ccpm") -> str:
    """Store a note in the OKTIMAS memory layer under the ccpm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ccpm_memory_search(query: str, namespace: str = "ccpm", k: int = 3) -> list:
    """Search OKTIMAS memory for ccpm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ccpm_get_info() -> dict:
    """Return ccpm integration info for discovery/registry."""
    return {
        "name": "ccpm",
        "repo": "https://github.com/automazeio/ccpm",
        "license": "unverified",
        "kind": "adapter",
        "available": _CCPM_AVAILABLE,
        "load_error": _CCPM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ccpm_available",
            "ccpm_memory_add",
            "ccpm_memory_search",
        ],
    }


__all__ = [
    "is_ccpm_available",
    "ccpm_memory_add",
    "ccpm_memory_search",
    "ccpm_get_info",
]

if _CCPM_AVAILABLE:
    _logger.info("ccpm adapter configured")
else:
    _logger.debug("ccpm adapter not configured")
