"""Computer Use OOTB integration for OKTIMAS.

Computer Use OOTB (MIT) [B98] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/showlab/computer_use_ootb

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COMPUTER_USE_OOTB_DIR',)
_COMPUTER_USE_OOTB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COMPUTER_USE_OOTB_ENDPOINT = _val
        break
_COMPUTER_USE_OOTB_AVAILABLE = bool(_COMPUTER_USE_OOTB_ENDPOINT)
_COMPUTER_USE_OOTB_IMPORT_ERROR = None if _COMPUTER_USE_OOTB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Computer Use OOTB adapter"
)


_logger = logging.getLogger("oktimas.computer_use_ootb")


def is_computer_use_ootb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COMPUTER_USE_OOTB_AVAILABLE


def computer_use_ootb_memory_add(text: str, namespace: str = "computer_use_ootb") -> str:
    """Store a note in the OKTIMAS memory layer under the Computer Use OOTB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def computer_use_ootb_memory_search(query: str, namespace: str = "computer_use_ootb", k: int = 3) -> list:
    """Search OKTIMAS memory for Computer Use OOTB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def computer_use_ootb_get_info() -> dict:
    """Return Computer Use OOTB integration info for discovery/registry."""
    return {
        "name": "Computer Use OOTB",
        "repo": "https://github.com/showlab/computer_use_ootb",
        "license": "MIT",
        "kind": "adapter",
        "available": _COMPUTER_USE_OOTB_AVAILABLE,
        "load_error": _COMPUTER_USE_OOTB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_computer_use_ootb_available",
            "computer_use_ootb_memory_add",
            "computer_use_ootb_memory_search",
        ],
    }


__all__ = [
    "is_computer_use_ootb_available",
    "computer_use_ootb_memory_add",
    "computer_use_ootb_memory_search",
    "computer_use_ootb_get_info",
]

if _COMPUTER_USE_OOTB_AVAILABLE:
    _logger.info("Computer Use OOTB adapter configured")
else:
    _logger.debug("Computer Use OOTB adapter not configured")
