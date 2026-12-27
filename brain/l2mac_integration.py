"""l2mac integration for OKTIMAS.

l2mac (MIT) [69] — optional Python package bridge with OKTIMAS memory.
https://github.com/samholt/l2mac

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_L2MAC_AVAILABLE = False
_L2MAC_IMPORT_ERROR = None
try:
    import l2mac  # type: ignore
    _L2MAC_AVAILABLE = True
    _L2MAC_IMPORT_ERROR = None
except BaseException as exc:
    _L2MAC_AVAILABLE = False
    _L2MAC_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.l2mac")
_ENV_REQUIRED = ('L2MAC_URL',)


def is_l2mac_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _L2MAC_AVAILABLE


def l2mac_memory_add(text: str, namespace: str = "l2mac") -> str:
    """Store a note in the OKTIMAS memory layer under the l2mac namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def l2mac_memory_search(query: str, namespace: str = "l2mac", k: int = 3) -> list:
    """Search OKTIMAS memory for l2mac notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def l2mac_get_info() -> dict:
    """Return l2mac integration info for discovery/registry."""
    info = {
        "name": "l2mac",
        "repo": "https://github.com/samholt/l2mac",
        "license": "MIT",
        "package": "l2mac",
        "available": _L2MAC_AVAILABLE,
        "load_error": _L2MAC_IMPORT_ERROR,
        "capabilities": [
            "is_l2mac_available",
            "l2mac_memory_add",
            "l2mac_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_l2mac_available",
    "l2mac_memory_add",
    "l2mac_memory_search",
    "l2mac_get_info",
]

if _L2MAC_AVAILABLE:
    _logger.info("l2mac integration loaded")
else:
    _logger.debug("l2mac not available - no-op bridge")
