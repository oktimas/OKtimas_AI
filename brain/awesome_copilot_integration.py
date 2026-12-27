"""awesome-copilot integration for OKTIMAS.

awesome-copilot (unverified) [618] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/github/awesome-copilot

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AWESOME_COPILOT_URL',)
_AWESOME_COPILOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_COPILOT_ENDPOINT = _val
        break
_AWESOME_COPILOT_AVAILABLE = bool(_AWESOME_COPILOT_ENDPOINT)
_AWESOME_COPILOT_IMPORT_ERROR = None if _AWESOME_COPILOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the awesome-copilot adapter"
)


_logger = logging.getLogger("oktimas.awesome_copilot")


def is_awesome_copilot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_COPILOT_AVAILABLE


def awesome_copilot_memory_add(text: str, namespace: str = "awesome_copilot") -> str:
    """Store a note in the OKTIMAS memory layer under the awesome-copilot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_copilot_memory_search(query: str, namespace: str = "awesome_copilot", k: int = 3) -> list:
    """Search OKTIMAS memory for awesome-copilot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_copilot_get_info() -> dict:
    """Return awesome-copilot integration info for discovery/registry."""
    return {
        "name": "awesome-copilot",
        "repo": "https://github.com/github/awesome-copilot",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_COPILOT_AVAILABLE,
        "load_error": _AWESOME_COPILOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_copilot_available",
            "awesome_copilot_memory_add",
            "awesome_copilot_memory_search",
        ],
    }


__all__ = [
    "is_awesome_copilot_available",
    "awesome_copilot_memory_add",
    "awesome_copilot_memory_search",
    "awesome_copilot_get_info",
]

if _AWESOME_COPILOT_AVAILABLE:
    _logger.info("awesome-copilot adapter configured")
else:
    _logger.debug("awesome-copilot adapter not configured")
