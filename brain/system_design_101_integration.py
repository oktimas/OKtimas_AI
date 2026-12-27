"""system-design-101 integration for OKTIMAS.

system-design-101 (unverified) [1394] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ByteByteGoHq/system-design-101

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SYSTEM_DESIGN_101_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SYSTEM_DESIGN_101_ENDPOINT = _val
        break
_SYSTEM_DESIGN_101_AVAILABLE = bool(_SYSTEM_DESIGN_101_ENDPOINT)
_SYSTEM_DESIGN_101_IMPORT_ERROR = None if _SYSTEM_DESIGN_101_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the system-design-101 adapter"
)


_logger = logging.getLogger("oktimas.system_design_101")


def is_system_design_101_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SYSTEM_DESIGN_101_AVAILABLE


def system_design_101_memory_add(text: str, namespace: str = "system_design_101") -> str:
    """Store a note in the OKTIMAS memory layer under the system-design-101 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def system_design_101_memory_search(query: str, namespace: str = "system_design_101", k: int = 3) -> list:
    """Search OKTIMAS memory for system-design-101 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def system_design_101_get_info() -> dict:
    """Return system-design-101 integration info for discovery/registry."""
    return {
        "name": "system-design-101",
        "repo": "https://github.com/ByteByteGoHq/system-design-101",
        "license": "unverified",
        "kind": "adapter",
        "available": _SYSTEM_DESIGN_101_AVAILABLE,
        "load_error": _SYSTEM_DESIGN_101_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_system_design_101_available",
            "system_design_101_memory_add",
            "system_design_101_memory_search",
        ],
    }


__all__ = [
    "is_system_design_101_available",
    "system_design_101_memory_add",
    "system_design_101_memory_search",
    "system_design_101_get_info",
]

if _SYSTEM_DESIGN_101_AVAILABLE:
    _logger.info("system-design-101 adapter configured")
else:
    _logger.debug("system-design-101 adapter not configured")
