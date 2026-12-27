"""subfinder integration for OKTIMAS.

subfinder (unverified) [447] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/projectdiscovery/subfinder

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SUBFINDER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SUBFINDER_ENDPOINT = _val
        break
_SUBFINDER_AVAILABLE = bool(_SUBFINDER_ENDPOINT)
_SUBFINDER_IMPORT_ERROR = None if _SUBFINDER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the subfinder adapter"
)


_logger = logging.getLogger("oktimas.subfinder")


def is_subfinder_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SUBFINDER_AVAILABLE


def subfinder_memory_add(text: str, namespace: str = "subfinder") -> str:
    """Store a note in the OKTIMAS memory layer under the subfinder namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def subfinder_memory_search(query: str, namespace: str = "subfinder", k: int = 3) -> list:
    """Search OKTIMAS memory for subfinder notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def subfinder_get_info() -> dict:
    """Return subfinder integration info for discovery/registry."""
    return {
        "name": "subfinder",
        "repo": "https://github.com/projectdiscovery/subfinder",
        "license": "unverified",
        "kind": "adapter",
        "available": _SUBFINDER_AVAILABLE,
        "load_error": _SUBFINDER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_subfinder_available",
            "subfinder_memory_add",
            "subfinder_memory_search",
        ],
    }


__all__ = [
    "is_subfinder_available",
    "subfinder_memory_add",
    "subfinder_memory_search",
    "subfinder_get_info",
]

if _SUBFINDER_AVAILABLE:
    _logger.info("subfinder adapter configured")
else:
    _logger.debug("subfinder adapter not configured")
