"""bt integration for OKTIMAS.

bt (MIT) [588] — optional Python package bridge with OKTIMAS memory.
https://github.com/pmorissette/bt

License: MIT. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_BT_AVAILABLE = False
_BT_IMPORT_ERROR = None
try:
    import bt  # type: ignore
    _BT_AVAILABLE = True
    _BT_IMPORT_ERROR = None
except BaseException as exc:
    _BT_AVAILABLE = False
    _BT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.bt")
_ENV_REQUIRED = ()


def is_bt_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _BT_AVAILABLE


def bt_memory_add(text: str, namespace: str = "bt") -> str:
    """Store a note in the OKTIMAS memory layer under the bt namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bt_memory_search(query: str, namespace: str = "bt", k: int = 3) -> list:
    """Search OKTIMAS memory for bt notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bt_get_info() -> dict:
    """Return bt integration info for discovery/registry."""
    info = {
        "name": "bt",
        "repo": "https://github.com/pmorissette/bt",
        "license": "MIT",
        "package": "bt",
        "available": _BT_AVAILABLE,
        "load_error": _BT_IMPORT_ERROR,
        "capabilities": [
            "is_bt_available",
            "bt_memory_add",
            "bt_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_bt_available",
    "bt_memory_add",
    "bt_memory_search",
    "bt_get_info",
]

if _BT_AVAILABLE:
    _logger.info("bt integration loaded")
else:
    _logger.debug("bt not available - no-op bridge")
