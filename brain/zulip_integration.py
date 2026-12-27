"""Zulip integration for OKTIMAS.

Zulip (Apache Software License) [692] — optional Python package bridge with OKTIMAS memory.
https://github.com/zulip/zulip

License: Apache Software License. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_ZULIP_AVAILABLE = False
_ZULIP_IMPORT_ERROR = None
try:
    import zulip  # type: ignore
    _ZULIP_AVAILABLE = True
    _ZULIP_IMPORT_ERROR = None
except BaseException as exc:
    _ZULIP_AVAILABLE = False
    _ZULIP_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.zulip")
_ENV_REQUIRED = ()


def is_zulip_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _ZULIP_AVAILABLE


def zulip_memory_add(text: str, namespace: str = "zulip") -> str:
    """Store a note in the OKTIMAS memory layer under the Zulip namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zulip_memory_search(query: str, namespace: str = "zulip", k: int = 3) -> list:
    """Search OKTIMAS memory for Zulip notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zulip_get_info() -> dict:
    """Return Zulip integration info for discovery/registry."""
    info = {
        "name": "Zulip",
        "repo": "https://github.com/zulip/zulip",
        "license": "Apache Software License",
        "package": "zulip",
        "available": _ZULIP_AVAILABLE,
        "load_error": _ZULIP_IMPORT_ERROR,
        "capabilities": [
            "is_zulip_available",
            "zulip_memory_add",
            "zulip_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_zulip_available",
    "zulip_memory_add",
    "zulip_memory_search",
    "zulip_get_info",
]

if _ZULIP_AVAILABLE:
    _logger.info("Zulip integration loaded")
else:
    _logger.debug("Zulip not available - no-op bridge")
