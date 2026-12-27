"""verl integration for OKTIMAS.

verl (Apache-2.0) [B157] — optional Python package bridge with OKTIMAS memory.
https://github.com/volcengine/verl

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_VERL_AVAILABLE = False
_VERL_IMPORT_ERROR = None
try:
    import verl  # type: ignore
    _VERL_AVAILABLE = True
    _VERL_IMPORT_ERROR = None
except Exception as exc:
    _VERL_AVAILABLE = False
    _VERL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.verl")
_ENV_REQUIRED = ()


def is_verl_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _VERL_AVAILABLE


def verl_memory_add(text: str, namespace: str = "verl") -> str:
    """Store a note in the OKTIMAS memory layer under the verl namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def verl_memory_search(query: str, namespace: str = "verl", k: int = 3) -> list:
    """Search OKTIMAS memory for verl notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def verl_get_info() -> dict:
    """Return verl integration info for discovery/registry."""
    info = {
        "name": "verl",
        "repo": "https://github.com/volcengine/verl",
        "license": "Apache-2.0",
        "package": "verl",
        "available": _VERL_AVAILABLE,
        "load_error": _VERL_IMPORT_ERROR,
        "capabilities": [
            "is_verl_available",
            "verl_memory_add",
            "verl_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_verl_available",
    "verl_memory_add",
    "verl_memory_search",
    "verl_get_info",
]

if _VERL_AVAILABLE:
    _logger.info("verl integration loaded")
else:
    _logger.debug("verl not available - no-op bridge")
