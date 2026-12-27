"""hol-guard integration for OKTIMAS.

hol-guard (Apache-2.0) [144] — optional Python package bridge with OKTIMAS memory.
https://github.com/hashgraph-online/hol-guard

License: Apache-2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_HOL_GUARD_AVAILABLE = False
_HOL_GUARD_IMPORT_ERROR = None
try:
    import hol_guard  # type: ignore
    _HOL_GUARD_AVAILABLE = True
    _HOL_GUARD_IMPORT_ERROR = None
except BaseException as exc:
    _HOL_GUARD_AVAILABLE = False
    _HOL_GUARD_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.hol_guard")
_ENV_REQUIRED = ('HOL_GUARD_URL',)


def is_hol_guard_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _HOL_GUARD_AVAILABLE


def hol_guard_memory_add(text: str, namespace: str = "hol_guard") -> str:
    """Store a note in the OKTIMAS memory layer under the hol-guard namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hol_guard_memory_search(query: str, namespace: str = "hol_guard", k: int = 3) -> list:
    """Search OKTIMAS memory for hol-guard notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hol_guard_get_info() -> dict:
    """Return hol-guard integration info for discovery/registry."""
    info = {
        "name": "hol-guard",
        "repo": "https://github.com/hashgraph-online/hol-guard",
        "license": "Apache-2.0",
        "package": "hol-guard",
        "available": _HOL_GUARD_AVAILABLE,
        "load_error": _HOL_GUARD_IMPORT_ERROR,
        "capabilities": [
            "is_hol_guard_available",
            "hol_guard_memory_add",
            "hol_guard_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_hol_guard_available",
    "hol_guard_memory_add",
    "hol_guard_memory_search",
    "hol_guard_get_info",
]

if _HOL_GUARD_AVAILABLE:
    _logger.info("hol-guard integration loaded")
else:
    _logger.debug("hol-guard not available - no-op bridge")
