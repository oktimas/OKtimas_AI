"""Swift integration for OKTIMAS.

Swift (unverified) [528] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/swiftlang/swift

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SWIFT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SWIFT_ENDPOINT = _val
        break
_SWIFT_AVAILABLE = bool(_SWIFT_ENDPOINT)
_SWIFT_IMPORT_ERROR = None if _SWIFT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Swift adapter"
)


_logger = logging.getLogger("oktimas.swift")


def is_swift_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SWIFT_AVAILABLE


def swift_memory_add(text: str, namespace: str = "swift") -> str:
    """Store a note in the OKTIMAS memory layer under the Swift namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def swift_memory_search(query: str, namespace: str = "swift", k: int = 3) -> list:
    """Search OKTIMAS memory for Swift notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def swift_get_info() -> dict:
    """Return Swift integration info for discovery/registry."""
    return {
        "name": "Swift",
        "repo": "https://github.com/swiftlang/swift",
        "license": "unverified",
        "kind": "adapter",
        "available": _SWIFT_AVAILABLE,
        "load_error": _SWIFT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_swift_available",
            "swift_memory_add",
            "swift_memory_search",
        ],
    }


__all__ = [
    "is_swift_available",
    "swift_memory_add",
    "swift_memory_search",
    "swift_get_info",
]

if _SWIFT_AVAILABLE:
    _logger.info("Swift adapter configured")
else:
    _logger.debug("Swift adapter not configured")
