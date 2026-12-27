"""runtime integration for OKTIMAS.

runtime (Apache-2.0) [128] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/e2b-dev/runtime

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('RUNTIME_J_URL',)
_RUNTIME_J_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RUNTIME_J_ENDPOINT = _val
        break
_RUNTIME_J_AVAILABLE = bool(_RUNTIME_J_ENDPOINT)
_RUNTIME_J_IMPORT_ERROR = None if _RUNTIME_J_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the runtime adapter"
)


_logger = logging.getLogger("oktimas.runtime_j")


def is_runtime_j_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RUNTIME_J_AVAILABLE


def runtime_j_memory_add(text: str, namespace: str = "runtime_j") -> str:
    """Store a note in the OKTIMAS memory layer under the runtime namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def runtime_j_memory_search(query: str, namespace: str = "runtime_j", k: int = 3) -> list:
    """Search OKTIMAS memory for runtime notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def runtime_j_get_info() -> dict:
    """Return runtime integration info for discovery/registry."""
    return {
        "name": "runtime",
        "repo": "https://github.com/e2b-dev/runtime",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _RUNTIME_J_AVAILABLE,
        "load_error": _RUNTIME_J_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_runtime_j_available",
            "runtime_j_memory_add",
            "runtime_j_memory_search",
        ],
    }


__all__ = [
    "is_runtime_j_available",
    "runtime_j_memory_add",
    "runtime_j_memory_search",
    "runtime_j_get_info",
]

if _RUNTIME_J_AVAILABLE:
    _logger.info("runtime adapter configured")
else:
    _logger.debug("runtime adapter not configured")
