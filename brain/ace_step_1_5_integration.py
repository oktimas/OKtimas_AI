"""ACE-Music/ACE-Step-1.5 integration for OKTIMAS.

ACE-Music/ACE-Step-1.5 (MIT) [1641] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ACE-Music/ACE-Step-1.5

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ACE_STEP_1_5_URL',)
_ACE_STEP_1_5_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ACE_STEP_1_5_ENDPOINT = _val
        break
_ACE_STEP_1_5_AVAILABLE = bool(_ACE_STEP_1_5_ENDPOINT)
_ACE_STEP_1_5_IMPORT_ERROR = None if _ACE_STEP_1_5_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ACE-Music/ACE-Step-1.5 adapter"
)


_logger = logging.getLogger("oktimas.ace_step_1_5")


def is_ace_step_1_5_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ACE_STEP_1_5_AVAILABLE


def ace_step_1_5_memory_add(text: str, namespace: str = "ace_step_1_5") -> str:
    """Store a note in the OKTIMAS memory layer under the ACE-Music/ACE-Step-1.5 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ace_step_1_5_memory_search(query: str, namespace: str = "ace_step_1_5", k: int = 3) -> list:
    """Search OKTIMAS memory for ACE-Music/ACE-Step-1.5 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ace_step_1_5_get_info() -> dict:
    """Return ACE-Music/ACE-Step-1.5 integration info for discovery/registry."""
    return {
        "name": "ACE-Music/ACE-Step-1.5",
        "repo": "https://github.com/ACE-Music/ACE-Step-1.5",
        "license": "MIT",
        "kind": "adapter",
        "available": _ACE_STEP_1_5_AVAILABLE,
        "load_error": _ACE_STEP_1_5_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ace_step_1_5_available",
            "ace_step_1_5_memory_add",
            "ace_step_1_5_memory_search",
        ],
    }


__all__ = [
    "is_ace_step_1_5_available",
    "ace_step_1_5_memory_add",
    "ace_step_1_5_memory_search",
    "ace_step_1_5_get_info",
]

if _ACE_STEP_1_5_AVAILABLE:
    _logger.info("ACE-Music/ACE-Step-1.5 adapter configured")
else:
    _logger.debug("ACE-Music/ACE-Step-1.5 adapter not configured")
