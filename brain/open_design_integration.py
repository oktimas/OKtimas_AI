"""open-design integration for OKTIMAS.

open-design (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nexu-io/open-design

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_DESIGN_URL',)
_OPEN_DESIGN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_DESIGN_ENDPOINT = _val
        break
_OPEN_DESIGN_AVAILABLE = bool(_OPEN_DESIGN_ENDPOINT)
_OPEN_DESIGN_IMPORT_ERROR = None if _OPEN_DESIGN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the open-design adapter"
)


_logger = logging.getLogger("oktimas.open_design")


def is_open_design_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_DESIGN_AVAILABLE


def open_design_memory_add(text: str, namespace: str = "open_design") -> str:
    """Store a note in the OKTIMAS memory layer under the open-design namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_design_memory_search(query: str, namespace: str = "open_design", k: int = 3) -> list:
    """Search OKTIMAS memory for open-design notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_design_get_info() -> dict:
    """Return open-design integration info for discovery/registry."""
    return {
        "name": "open-design",
        "repo": "https://github.com/nexu-io/open-design",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_DESIGN_AVAILABLE,
        "load_error": _OPEN_DESIGN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_design_available",
            "open_design_memory_add",
            "open_design_memory_search",
        ],
    }


__all__ = [
    "is_open_design_available",
    "open_design_memory_add",
    "open_design_memory_search",
    "open_design_get_info",
]

if _OPEN_DESIGN_AVAILABLE:
    _logger.info("open-design adapter configured")
else:
    _logger.debug("open-design adapter not configured")
