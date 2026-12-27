"""Self-Operating Computer integration for OKTIMAS.

Self-Operating Computer (MIT) [B73] — optional Python package bridge with OKTIMAS memory.
https://github.com/OthersideAI/self-operating-computer

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_SELF_OPERATING_COMPUTER_AVAILABLE = False
_SELF_OPERATING_COMPUTER_IMPORT_ERROR = None
try:
    import self_operating_computer  # type: ignore
    _SELF_OPERATING_COMPUTER_AVAILABLE = True
    _SELF_OPERATING_COMPUTER_IMPORT_ERROR = None
except Exception as exc:
    _SELF_OPERATING_COMPUTER_AVAILABLE = False
    _SELF_OPERATING_COMPUTER_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.self_operating_computer")
_ENV_REQUIRED = ()


def is_self_operating_computer_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _SELF_OPERATING_COMPUTER_AVAILABLE


def self_operating_computer_memory_add(text: str, namespace: str = "self_operating_computer") -> str:
    """Store a note in the OKTIMAS memory layer under the Self-Operating Computer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def self_operating_computer_memory_search(query: str, namespace: str = "self_operating_computer", k: int = 3) -> list:
    """Search OKTIMAS memory for Self-Operating Computer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def self_operating_computer_get_info() -> dict:
    """Return Self-Operating Computer integration info for discovery/registry."""
    info = {
        "name": "Self-Operating Computer",
        "repo": "https://github.com/OthersideAI/self-operating-computer",
        "license": "MIT",
        "package": "self-operating-computer",
        "available": _SELF_OPERATING_COMPUTER_AVAILABLE,
        "load_error": _SELF_OPERATING_COMPUTER_IMPORT_ERROR,
        "capabilities": [
            "is_self_operating_computer_available",
            "self_operating_computer_memory_add",
            "self_operating_computer_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_self_operating_computer_available",
    "self_operating_computer_memory_add",
    "self_operating_computer_memory_search",
    "self_operating_computer_get_info",
]

if _SELF_OPERATING_COMPUTER_AVAILABLE:
    _logger.info("Self-Operating Computer integration loaded")
else:
    _logger.debug("Self-Operating Computer not available - no-op bridge")
