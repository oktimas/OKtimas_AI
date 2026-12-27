"""kratos integration for OKTIMAS.

kratos (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/go-kratos/kratos

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GO_KRATOS_KRATOS_URL',)
_GO_KRATOS_KRATOS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GO_KRATOS_KRATOS_ENDPOINT = _val
        break
_GO_KRATOS_KRATOS_AVAILABLE = bool(_GO_KRATOS_KRATOS_ENDPOINT)
_GO_KRATOS_KRATOS_IMPORT_ERROR = None if _GO_KRATOS_KRATOS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the kratos adapter"
)


_logger = logging.getLogger("oktimas.go_kratos_kratos")


def is_go_kratos_kratos_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GO_KRATOS_KRATOS_AVAILABLE


def go_kratos_kratos_memory_add(text: str, namespace: str = "go_kratos_kratos") -> str:
    """Store a note in the OKTIMAS memory layer under the kratos namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def go_kratos_kratos_memory_search(query: str, namespace: str = "go_kratos_kratos", k: int = 3) -> list:
    """Search OKTIMAS memory for kratos notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def go_kratos_kratos_get_info() -> dict:
    """Return kratos integration info for discovery/registry."""
    return {
        "name": "kratos",
        "repo": "https://github.com/go-kratos/kratos",
        "license": "MIT",
        "kind": "adapter",
        "available": _GO_KRATOS_KRATOS_AVAILABLE,
        "load_error": _GO_KRATOS_KRATOS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_go_kratos_kratos_available",
            "go_kratos_kratos_memory_add",
            "go_kratos_kratos_memory_search",
        ],
    }


__all__ = [
    "is_go_kratos_kratos_available",
    "go_kratos_kratos_memory_add",
    "go_kratos_kratos_memory_search",
    "go_kratos_kratos_get_info",
]

if _GO_KRATOS_KRATOS_AVAILABLE:
    _logger.info("kratos adapter configured")
else:
    _logger.debug("kratos adapter not configured")
