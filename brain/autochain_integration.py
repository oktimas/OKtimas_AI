"""AutoChain integration for OKTIMAS.

AutoChain (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/forethought-technologies/autochain

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTOCHAIN_URL',)
_AUTOCHAIN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTOCHAIN_ENDPOINT = _val
        break
_AUTOCHAIN_AVAILABLE = bool(_AUTOCHAIN_ENDPOINT)
_AUTOCHAIN_IMPORT_ERROR = None if _AUTOCHAIN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AutoChain adapter"
)


_logger = logging.getLogger("oktimas.autochain")


def is_autochain_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTOCHAIN_AVAILABLE


def autochain_memory_add(text: str, namespace: str = "autochain") -> str:
    """Store a note in the OKTIMAS memory layer under the AutoChain namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def autochain_memory_search(query: str, namespace: str = "autochain", k: int = 3) -> list:
    """Search OKTIMAS memory for AutoChain notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def autochain_get_info() -> dict:
    """Return AutoChain integration info for discovery/registry."""
    return {
        "name": "AutoChain",
        "repo": "https://github.com/forethought-technologies/autochain",
        "license": "unverified",
        "kind": "adapter",
        "available": _AUTOCHAIN_AVAILABLE,
        "load_error": _AUTOCHAIN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_autochain_available",
            "autochain_memory_add",
            "autochain_memory_search",
        ],
    }


__all__ = [
    "is_autochain_available",
    "autochain_memory_add",
    "autochain_memory_search",
    "autochain_get_info",
]

if _AUTOCHAIN_AVAILABLE:
    _logger.info("AutoChain adapter configured")
else:
    _logger.debug("AutoChain adapter not configured")
