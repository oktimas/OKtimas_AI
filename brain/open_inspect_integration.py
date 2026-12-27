"""Open-Inspect integration for OKTIMAS.

Open-Inspect (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/patlf/open-inspector

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_INSPECT_URL',)
_OPEN_INSPECT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_INSPECT_ENDPOINT = _val
        break
_OPEN_INSPECT_AVAILABLE = bool(_OPEN_INSPECT_ENDPOINT)
_OPEN_INSPECT_IMPORT_ERROR = None if _OPEN_INSPECT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Open-Inspect adapter"
)


_logger = logging.getLogger("oktimas.open_inspect")


def is_open_inspect_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_INSPECT_AVAILABLE


def open_inspect_memory_add(text: str, namespace: str = "open_inspect") -> str:
    """Store a note in the OKTIMAS memory layer under the Open-Inspect namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_inspect_memory_search(query: str, namespace: str = "open_inspect", k: int = 3) -> list:
    """Search OKTIMAS memory for Open-Inspect notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_inspect_get_info() -> dict:
    """Return Open-Inspect integration info for discovery/registry."""
    return {
        "name": "Open-Inspect",
        "repo": "https://github.com/patlf/open-inspector",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_INSPECT_AVAILABLE,
        "load_error": _OPEN_INSPECT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_inspect_available",
            "open_inspect_memory_add",
            "open_inspect_memory_search",
        ],
    }


__all__ = [
    "is_open_inspect_available",
    "open_inspect_memory_add",
    "open_inspect_memory_search",
    "open_inspect_get_info",
]

if _OPEN_INSPECT_AVAILABLE:
    _logger.info("Open-Inspect adapter configured")
else:
    _logger.debug("Open-Inspect adapter not configured")
