"""runtime integration for OKTIMAS.

runtime (Apache-2.0) [53] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/capsulerun/runtime

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RUNTIME_I_URL',)
_RUNTIME_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RUNTIME_I_ENDPOINT = _val
        break
_RUNTIME_I_AVAILABLE = bool(_RUNTIME_I_ENDPOINT)
_RUNTIME_I_IMPORT_ERROR = None if _RUNTIME_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the runtime adapter"
)


_logger = logging.getLogger("oktimas.runtime_i")


def is_runtime_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RUNTIME_I_AVAILABLE


def runtime_i_memory_add(text: str, namespace: str = "runtime_i") -> str:
    """Store a note in the OKTIMAS memory layer under the runtime namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def runtime_i_memory_search(query: str, namespace: str = "runtime_i", k: int = 3) -> list:
    """Search OKTIMAS memory for runtime notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def runtime_i_get_info() -> dict:
    """Return runtime integration info for discovery/registry."""
    return {
        "name": "runtime",
        "repo": "https://github.com/capsulerun/runtime",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _RUNTIME_I_AVAILABLE,
        "load_error": _RUNTIME_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_runtime_i_available",
            "runtime_i_memory_add",
            "runtime_i_memory_search",
        ],
    }


__all__ = [
    "is_runtime_i_available",
    "runtime_i_memory_add",
    "runtime_i_memory_search",
    "runtime_i_get_info",
]

if _RUNTIME_I_AVAILABLE:
    _logger.info("runtime adapter configured")
else:
    _logger.debug("runtime adapter not configured")
