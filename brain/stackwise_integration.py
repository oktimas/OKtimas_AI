"""stackwise integration for OKTIMAS.

stackwise (MIT) [75] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/stackwiseai/stackwise

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STACKWISE_URL',)
_STACKWISE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STACKWISE_ENDPOINT = _val
        break
_STACKWISE_AVAILABLE = bool(_STACKWISE_ENDPOINT)
_STACKWISE_IMPORT_ERROR = None if _STACKWISE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the stackwise adapter"
)


_logger = logging.getLogger("oktimas.stackwise")


def is_stackwise_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STACKWISE_AVAILABLE


def stackwise_memory_add(text: str, namespace: str = "stackwise") -> str:
    """Store a note in the OKTIMAS memory layer under the stackwise namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def stackwise_memory_search(query: str, namespace: str = "stackwise", k: int = 3) -> list:
    """Search OKTIMAS memory for stackwise notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def stackwise_get_info() -> dict:
    """Return stackwise integration info for discovery/registry."""
    return {
        "name": "stackwise",
        "repo": "https://github.com/stackwiseai/stackwise",
        "license": "MIT",
        "kind": "adapter",
        "available": _STACKWISE_AVAILABLE,
        "load_error": _STACKWISE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_stackwise_available",
            "stackwise_memory_add",
            "stackwise_memory_search",
        ],
    }


__all__ = [
    "is_stackwise_available",
    "stackwise_memory_add",
    "stackwise_memory_search",
    "stackwise_get_info",
]

if _STACKWISE_AVAILABLE:
    _logger.info("stackwise adapter configured")
else:
    _logger.debug("stackwise adapter not configured")
