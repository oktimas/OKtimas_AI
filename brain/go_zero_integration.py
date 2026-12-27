"""go-zero integration for OKTIMAS.

go-zero (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zeromicro/go-zero

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GO_ZERO_URL',)
_GO_ZERO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GO_ZERO_ENDPOINT = _val
        break
_GO_ZERO_AVAILABLE = bool(_GO_ZERO_ENDPOINT)
_GO_ZERO_IMPORT_ERROR = None if _GO_ZERO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the go-zero adapter"
)


_logger = logging.getLogger("oktimas.go_zero")


def is_go_zero_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GO_ZERO_AVAILABLE


def go_zero_memory_add(text: str, namespace: str = "go_zero") -> str:
    """Store a note in the OKTIMAS memory layer under the go-zero namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def go_zero_memory_search(query: str, namespace: str = "go_zero", k: int = 3) -> list:
    """Search OKTIMAS memory for go-zero notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def go_zero_get_info() -> dict:
    """Return go-zero integration info for discovery/registry."""
    return {
        "name": "go-zero",
        "repo": "https://github.com/zeromicro/go-zero",
        "license": "unverified",
        "kind": "adapter",
        "available": _GO_ZERO_AVAILABLE,
        "load_error": _GO_ZERO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_go_zero_available",
            "go_zero_memory_add",
            "go_zero_memory_search",
        ],
    }


__all__ = [
    "is_go_zero_available",
    "go_zero_memory_add",
    "go_zero_memory_search",
    "go_zero_get_info",
]

if _GO_ZERO_AVAILABLE:
    _logger.info("go-zero adapter configured")
else:
    _logger.debug("go-zero adapter not configured")
