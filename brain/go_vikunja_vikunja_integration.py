"""go-vikunja/vikunja integration for OKTIMAS.

go-vikunja/vikunja (license unverified) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/go-vikunja/vikunja

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GO_VIKUNJA_VIKUNJA_URL',)
_GO_VIKUNJA_VIKUNJA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GO_VIKUNJA_VIKUNJA_ENDPOINT = _val
        break
_GO_VIKUNJA_VIKUNJA_AVAILABLE = bool(_GO_VIKUNJA_VIKUNJA_ENDPOINT)
_GO_VIKUNJA_VIKUNJA_IMPORT_ERROR = None if _GO_VIKUNJA_VIKUNJA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the go-vikunja/vikunja adapter"
)


_logger = logging.getLogger("oktimas.go_vikunja_vikunja")


def is_go_vikunja_vikunja_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GO_VIKUNJA_VIKUNJA_AVAILABLE


def go_vikunja_vikunja_memory_add(text: str, namespace: str = "go_vikunja_vikunja") -> str:
    """Store a note in the OKTIMAS memory layer under the go-vikunja/vikunja namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def go_vikunja_vikunja_memory_search(query: str, namespace: str = "go_vikunja_vikunja", k: int = 3) -> list:
    """Search OKTIMAS memory for go-vikunja/vikunja notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def go_vikunja_vikunja_get_info() -> dict:
    """Return go-vikunja/vikunja integration info for discovery/registry."""
    return {
        "name": "go-vikunja/vikunja",
        "repo": "https://github.com/go-vikunja/vikunja",
        "license": "unverified",
        "kind": "adapter",
        "available": _GO_VIKUNJA_VIKUNJA_AVAILABLE,
        "load_error": _GO_VIKUNJA_VIKUNJA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_go_vikunja_vikunja_available",
            "go_vikunja_vikunja_memory_add",
            "go_vikunja_vikunja_memory_search",
        ],
    }


__all__ = [
    "is_go_vikunja_vikunja_available",
    "go_vikunja_vikunja_memory_add",
    "go_vikunja_vikunja_memory_search",
    "go_vikunja_vikunja_get_info",
]

if _GO_VIKUNJA_VIKUNJA_AVAILABLE:
    _logger.info("go-vikunja/vikunja adapter configured")
else:
    _logger.debug("go-vikunja/vikunja adapter not configured")
