"""vm2 integration for OKTIMAS.

vm2 (MIT) [88] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/patriksimek/vm2

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VM2_URL',)
_VM2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VM2_ENDPOINT = _val
        break
_VM2_AVAILABLE = bool(_VM2_ENDPOINT)
_VM2_IMPORT_ERROR = None if _VM2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the vm2 adapter"
)


_logger = logging.getLogger("oktimas.vm2")


def is_vm2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VM2_AVAILABLE


def vm2_memory_add(text: str, namespace: str = "vm2") -> str:
    """Store a note in the OKTIMAS memory layer under the vm2 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def vm2_memory_search(query: str, namespace: str = "vm2", k: int = 3) -> list:
    """Search OKTIMAS memory for vm2 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def vm2_get_info() -> dict:
    """Return vm2 integration info for discovery/registry."""
    return {
        "name": "vm2",
        "repo": "https://github.com/patriksimek/vm2",
        "license": "MIT",
        "kind": "adapter",
        "available": _VM2_AVAILABLE,
        "load_error": _VM2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_vm2_available",
            "vm2_memory_add",
            "vm2_memory_search",
        ],
    }


__all__ = [
    "is_vm2_available",
    "vm2_memory_add",
    "vm2_memory_search",
    "vm2_get_info",
]

if _VM2_AVAILABLE:
    _logger.info("vm2 adapter configured")
else:
    _logger.debug("vm2 adapter not configured")
