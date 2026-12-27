"""go-micro integration for OKTIMAS.

go-micro (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/micro/go-micro

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GO_MICRO_URL',)
_GO_MICRO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GO_MICRO_ENDPOINT = _val
        break
_GO_MICRO_AVAILABLE = bool(_GO_MICRO_ENDPOINT)
_GO_MICRO_IMPORT_ERROR = None if _GO_MICRO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the go-micro adapter"
)


_logger = logging.getLogger("oktimas.go_micro")


def is_go_micro_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GO_MICRO_AVAILABLE


def go_micro_memory_add(text: str, namespace: str = "go_micro") -> str:
    """Store a note in the OKTIMAS memory layer under the go-micro namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def go_micro_memory_search(query: str, namespace: str = "go_micro", k: int = 3) -> list:
    """Search OKTIMAS memory for go-micro notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def go_micro_get_info() -> dict:
    """Return go-micro integration info for discovery/registry."""
    return {
        "name": "go-micro",
        "repo": "https://github.com/micro/go-micro",
        "license": "unverified",
        "kind": "adapter",
        "available": _GO_MICRO_AVAILABLE,
        "load_error": _GO_MICRO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_go_micro_available",
            "go_micro_memory_add",
            "go_micro_memory_search",
        ],
    }


__all__ = [
    "is_go_micro_available",
    "go_micro_memory_add",
    "go_micro_memory_search",
    "go_micro_get_info",
]

if _GO_MICRO_AVAILABLE:
    _logger.info("go-micro adapter configured")
else:
    _logger.debug("go-micro adapter not configured")
