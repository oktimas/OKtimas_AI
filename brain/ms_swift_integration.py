"""MS-Swift integration for OKTIMAS.

MS-Swift (Apache License 2.0) [420] — optional Python package bridge with OKTIMAS memory.
https://github.com/modelscope/ms-swift

License: Apache License 2.0. Optional dependency — upstream source copied nahi hai;
sirf installed package import hota hai, warna module no-op bridge rehta hai.
"""

from __future__ import annotations

import logging
import os

_MS_SWIFT_AVAILABLE = False
_MS_SWIFT_IMPORT_ERROR = None
try:
    import swift  # type: ignore  # pip package: ms-swift
    _MS_SWIFT_AVAILABLE = True
    _MS_SWIFT_IMPORT_ERROR = None
except BaseException as exc:
    _MS_SWIFT_AVAILABLE = False
    _MS_SWIFT_IMPORT_ERROR = "{0}: {1}".format(type(exc).__name__, exc)


_logger = logging.getLogger("oktimas.ms_swift")
_ENV_REQUIRED = ('MS_SWIFT_URL',)


def is_ms_swift_available() -> bool:
    """Return True when the upstream package import ho chuka hai."""
    return _MS_SWIFT_AVAILABLE


def ms_swift_memory_add(text: str, namespace: str = "ms_swift") -> str:
    """Store a note in the OKTIMAS memory layer under the MS-Swift namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ms_swift_memory_search(query: str, namespace: str = "ms_swift", k: int = 3) -> list:
    """Search OKTIMAS memory for MS-Swift notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ms_swift_get_info() -> dict:
    """Return MS-Swift integration info for discovery/registry."""
    info = {
        "name": "MS-Swift",
        "repo": "https://github.com/modelscope/ms-swift",
        "license": "Apache License 2.0",
        "package": "ms-swift",
        "available": _MS_SWIFT_AVAILABLE,
        "load_error": _MS_SWIFT_IMPORT_ERROR,
        "capabilities": [
            "is_ms_swift_available",
            "ms_swift_memory_add",
            "ms_swift_memory_search",
        ],
    }
    if _ENV_REQUIRED:
        info["env_required"] = list(_ENV_REQUIRED)
        info["env_present"] = {k: bool(os.getenv(k)) for k in _ENV_REQUIRED}
    return info


__all__ = [
    "is_ms_swift_available",
    "ms_swift_memory_add",
    "ms_swift_memory_search",
    "ms_swift_get_info",
]

if _MS_SWIFT_AVAILABLE:
    _logger.info("MS-Swift integration loaded")
else:
    _logger.debug("MS-Swift not available - no-op bridge")
