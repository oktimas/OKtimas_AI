"""awesome-selfhosted integration for OKTIMAS.

awesome-selfhosted (unverified) [1619] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/awesome-selfhosted/awesome-selfhosted

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_AWESOME_SELFHOSTED_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_SELFHOSTED_ENDPOINT = _val
        break
_AWESOME_SELFHOSTED_AVAILABLE = bool(_AWESOME_SELFHOSTED_ENDPOINT)
_AWESOME_SELFHOSTED_IMPORT_ERROR = None if _AWESOME_SELFHOSTED_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the awesome-selfhosted adapter"
)


_logger = logging.getLogger("oktimas.awesome_selfhosted")


def is_awesome_selfhosted_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_SELFHOSTED_AVAILABLE


def awesome_selfhosted_memory_add(text: str, namespace: str = "awesome_selfhosted") -> str:
    """Store a note in the OKTIMAS memory layer under the awesome-selfhosted namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_selfhosted_memory_search(query: str, namespace: str = "awesome_selfhosted", k: int = 3) -> list:
    """Search OKTIMAS memory for awesome-selfhosted notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_selfhosted_get_info() -> dict:
    """Return awesome-selfhosted integration info for discovery/registry."""
    return {
        "name": "awesome-selfhosted",
        "repo": "https://github.com/awesome-selfhosted/awesome-selfhosted",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_SELFHOSTED_AVAILABLE,
        "load_error": _AWESOME_SELFHOSTED_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_selfhosted_available",
            "awesome_selfhosted_memory_add",
            "awesome_selfhosted_memory_search",
        ],
    }


__all__ = [
    "is_awesome_selfhosted_available",
    "awesome_selfhosted_memory_add",
    "awesome_selfhosted_memory_search",
    "awesome_selfhosted_get_info",
]

if _AWESOME_SELFHOSTED_AVAILABLE:
    _logger.info("awesome-selfhosted adapter configured")
else:
    _logger.debug("awesome-selfhosted adapter not configured")
