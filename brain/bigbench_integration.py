"""BIG-bench integration for OKTIMAS.

BIG-bench (Apache-2.0) [B189] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/google/BIG-bench

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('BIGBENCH_DIR',)
_BIGBENCH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _BIGBENCH_ENDPOINT = _val
        break
_BIGBENCH_AVAILABLE = bool(_BIGBENCH_ENDPOINT)
_BIGBENCH_IMPORT_ERROR = None if _BIGBENCH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the BIG-bench adapter"
)


_logger = logging.getLogger("oktimas.bigbench")


def is_bigbench_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _BIGBENCH_AVAILABLE


def bigbench_memory_add(text: str, namespace: str = "bigbench") -> str:
    """Store a note in the OKTIMAS memory layer under the BIG-bench namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def bigbench_memory_search(query: str, namespace: str = "bigbench", k: int = 3) -> list:
    """Search OKTIMAS memory for BIG-bench notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def bigbench_get_info() -> dict:
    """Return BIG-bench integration info for discovery/registry."""
    return {
        "name": "BIG-bench",
        "repo": "https://github.com/google/BIG-bench",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _BIGBENCH_AVAILABLE,
        "load_error": _BIGBENCH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_bigbench_available",
            "bigbench_memory_add",
            "bigbench_memory_search",
        ],
    }


__all__ = [
    "is_bigbench_available",
    "bigbench_memory_add",
    "bigbench_memory_search",
    "bigbench_get_info",
]

if _BIGBENCH_AVAILABLE:
    _logger.info("BIG-bench adapter configured")
else:
    _logger.debug("BIG-bench adapter not configured")
