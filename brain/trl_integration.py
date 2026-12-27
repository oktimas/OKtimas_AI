"""trl integration for OKTIMAS.

trl (unverified) [1511] — optional Python package bridge with OKTIMAS memory.
https://github.com/huggingface/trl

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_TRL_AVAILABLE = False
_TRL_IMPORT_ERROR = None
try:
    import trl  # type: ignore
    _TRL_AVAILABLE = True
    _TRL_IMPORT_ERROR = None
except BaseException as exc:
    _TRL_AVAILABLE = False
    _TRL_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.trl")
_ENV_REQUIRED = ()


def is_trl_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _TRL_AVAILABLE


def trl_memory_add(text: str, namespace: str = "trl") -> str:
    """Store a note in the OKTIMAS memory layer under the trl namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def trl_memory_search(query: str, namespace: str = "trl", k: int = 3) -> list:
    """Search OKTIMAS memory for trl notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def trl_get_info() -> dict:
    """Return trl integration info for discovery/registry."""
    info = {
        "name": "trl",
        "repo": "https://github.com/huggingface/trl",
        "license": "unverified",
        "package": "trl",
        "available": _TRL_AVAILABLE,
        "load_error": _TRL_IMPORT_ERROR,
        "capabilities": [
            "is_trl_available",
            "trl_memory_add",
            "trl_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_trl_available",
    "trl_memory_add",
    "trl_memory_search",
    "trl_get_info",
]

if _TRL_AVAILABLE:
    _logger.info("trl integration loaded")
else:
    _logger.debug("trl not available - no-op bridge")
