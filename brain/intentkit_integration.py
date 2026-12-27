"""intentkit integration for OKTIMAS.

intentkit (MIT) [67] — optional Python package bridge with OKTIMAS memory.
https://github.com/crestalnetwork/intentkit

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_INTENTKIT_AVAILABLE = False
_INTENTKIT_IMPORT_ERROR = None
try:
    import intentkit  # type: ignore
    _INTENTKIT_AVAILABLE = True
    _INTENTKIT_IMPORT_ERROR = None
except BaseException as exc:
    _INTENTKIT_AVAILABLE = False
    _INTENTKIT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.intentkit")
_ENV_REQUIRED = ('INTENTKIT_URL',)


def is_intentkit_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _INTENTKIT_AVAILABLE


def intentkit_memory_add(text: str, namespace: str = "intentkit") -> str:
    """Store a note in the OKTIMAS memory layer under the intentkit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def intentkit_memory_search(query: str, namespace: str = "intentkit", k: int = 3) -> list:
    """Search OKTIMAS memory for intentkit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def intentkit_get_info() -> dict:
    """Return intentkit integration info for discovery/registry."""
    info = {
        "name": "intentkit",
        "repo": "https://github.com/crestalnetwork/intentkit",
        "license": "MIT",
        "package": "intentkit",
        "available": _INTENTKIT_AVAILABLE,
        "load_error": _INTENTKIT_IMPORT_ERROR,
        "capabilities": [
            "is_intentkit_available",
            "intentkit_memory_add",
            "intentkit_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_intentkit_available",
    "intentkit_memory_add",
    "intentkit_memory_search",
    "intentkit_get_info",
]

if _INTENTKIT_AVAILABLE:
    _logger.info("intentkit integration loaded")
else:
    _logger.debug("intentkit not available - no-op bridge")
