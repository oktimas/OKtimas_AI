"""Go integration for OKTIMAS.

Go (unverified) [515] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/golang/go

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GO_ENDPOINT = _val
        break
_GO_AVAILABLE = bool(_GO_ENDPOINT)
_GO_IMPORT_ERROR = None if _GO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Go adapter"
)


_logger = logging.getLogger("oktimas.go")


def is_go_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GO_AVAILABLE


def go_memory_add(text: str, namespace: str = "go") -> str:
    """Store a note in the OKTIMAS memory layer under the Go namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def go_memory_search(query: str, namespace: str = "go", k: int = 3) -> list:
    """Search OKTIMAS memory for Go notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def go_get_info() -> dict:
    """Return Go integration info for discovery/registry."""
    return {
        "name": "Go",
        "repo": "https://github.com/golang/go",
        "license": "unverified",
        "kind": "adapter",
        "available": _GO_AVAILABLE,
        "load_error": _GO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_go_available",
            "go_memory_add",
            "go_memory_search",
        ],
    }


__all__ = [
    "is_go_available",
    "go_memory_add",
    "go_memory_search",
    "go_get_info",
]

if _GO_AVAILABLE:
    _logger.info("Go adapter configured")
else:
    _logger.debug("Go adapter not configured")
