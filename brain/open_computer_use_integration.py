"""open-computer-use integration for OKTIMAS.

open-computer-use (MIT) [107] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/iFurySt/open-computer-use

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_COMPUTER_USE_URL',)
_OPEN_COMPUTER_USE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_COMPUTER_USE_ENDPOINT = _val
        break
_OPEN_COMPUTER_USE_AVAILABLE = bool(_OPEN_COMPUTER_USE_ENDPOINT)
_OPEN_COMPUTER_USE_IMPORT_ERROR = None if _OPEN_COMPUTER_USE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the open-computer-use adapter"
)


_logger = logging.getLogger("oktimas.open_computer_use")


def is_open_computer_use_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_COMPUTER_USE_AVAILABLE


def open_computer_use_memory_add(text: str, namespace: str = "open_computer_use") -> str:
    """Store a note in the OKTIMAS memory layer under the open-computer-use namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_computer_use_memory_search(query: str, namespace: str = "open_computer_use", k: int = 3) -> list:
    """Search OKTIMAS memory for open-computer-use notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_computer_use_get_info() -> dict:
    """Return open-computer-use integration info for discovery/registry."""
    return {
        "name": "open-computer-use",
        "repo": "https://github.com/iFurySt/open-computer-use",
        "license": "MIT",
        "kind": "adapter",
        "available": _OPEN_COMPUTER_USE_AVAILABLE,
        "load_error": _OPEN_COMPUTER_USE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_computer_use_available",
            "open_computer_use_memory_add",
            "open_computer_use_memory_search",
        ],
    }


__all__ = [
    "is_open_computer_use_available",
    "open_computer_use_memory_add",
    "open_computer_use_memory_search",
    "open_computer_use_get_info",
]

if _OPEN_COMPUTER_USE_AVAILABLE:
    _logger.info("open-computer-use adapter configured")
else:
    _logger.debug("open-computer-use adapter not configured")
