"""nodriver integration for OKTIMAS.

nodriver (unverified) [32] — optional Python package bridge with OKTIMAS memory.
https://github.com/ultrafunkamsterdam/nodriver

License: unverified. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_NODRIVER_AVAILABLE = False
_NODRIVER_IMPORT_ERROR = None
try:
    import nodriver  # type: ignore
    _NODRIVER_AVAILABLE = True
    _NODRIVER_IMPORT_ERROR = None
except BaseException as exc:
    _NODRIVER_AVAILABLE = False
    _NODRIVER_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.nodriver")
_ENV_REQUIRED = ('NODRIVER_URL',)


def is_nodriver_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _NODRIVER_AVAILABLE


def nodriver_memory_add(text: str, namespace: str = "nodriver") -> str:
    """Store a note in the OKTIMAS memory layer under the nodriver namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nodriver_memory_search(query: str, namespace: str = "nodriver", k: int = 3) -> list:
    """Search OKTIMAS memory for nodriver notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nodriver_get_info() -> dict:
    """Return nodriver integration info for discovery/registry."""
    info = {
        "name": "nodriver",
        "repo": "https://github.com/ultrafunkamsterdam/nodriver",
        "license": "unverified",
        "package": "nodriver",
        "available": _NODRIVER_AVAILABLE,
        "load_error": _NODRIVER_IMPORT_ERROR,
        "capabilities": [
            "is_nodriver_available",
            "nodriver_memory_add",
            "nodriver_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_nodriver_available",
    "nodriver_memory_add",
    "nodriver_memory_search",
    "nodriver_get_info",
]

if _NODRIVER_AVAILABLE:
    _logger.info("nodriver integration loaded")
else:
    _logger.debug("nodriver not available - no-op bridge")
