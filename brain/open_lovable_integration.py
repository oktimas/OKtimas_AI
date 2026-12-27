"""Open Lovable integration for OKTIMAS.

Open Lovable (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mendableai/open-lovable

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_LOVABLE_URL',)
_OPEN_LOVABLE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_LOVABLE_ENDPOINT = _val
        break
_OPEN_LOVABLE_AVAILABLE = bool(_OPEN_LOVABLE_ENDPOINT)
_OPEN_LOVABLE_IMPORT_ERROR = None if _OPEN_LOVABLE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Open Lovable adapter"
)


_logger = logging.getLogger("oktimas.open_lovable")


def is_open_lovable_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_LOVABLE_AVAILABLE


def open_lovable_memory_add(text: str, namespace: str = "open_lovable") -> str:
    """Store a note in the OKTIMAS memory layer under the Open Lovable namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_lovable_memory_search(query: str, namespace: str = "open_lovable", k: int = 3) -> list:
    """Search OKTIMAS memory for Open Lovable notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_lovable_get_info() -> dict:
    """Return Open Lovable integration info for discovery/registry."""
    return {
        "name": "Open Lovable",
        "repo": "https://github.com/mendableai/open-lovable",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_LOVABLE_AVAILABLE,
        "load_error": _OPEN_LOVABLE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_lovable_available",
            "open_lovable_memory_add",
            "open_lovable_memory_search",
        ],
    }


__all__ = [
    "is_open_lovable_available",
    "open_lovable_memory_add",
    "open_lovable_memory_search",
    "open_lovable_get_info",
]

if _OPEN_LOVABLE_AVAILABLE:
    _logger.info("Open Lovable adapter configured")
else:
    _logger.debug("Open Lovable adapter not configured")
