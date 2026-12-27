"""motty integration for OKTIMAS.

motty (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/t8y2/motty

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MOTTY_URL',)
_MOTTY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MOTTY_ENDPOINT = _val
        break
_MOTTY_AVAILABLE = bool(_MOTTY_ENDPOINT)
_MOTTY_IMPORT_ERROR = None if _MOTTY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the motty adapter"
)


_logger = logging.getLogger("oktimas.motty")


def is_motty_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MOTTY_AVAILABLE


def motty_memory_add(text: str, namespace: str = "motty") -> str:
    """Store a note in the OKTIMAS memory layer under the motty namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def motty_memory_search(query: str, namespace: str = "motty", k: int = 3) -> list:
    """Search OKTIMAS memory for motty notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def motty_get_info() -> dict:
    """Return motty integration info for discovery/registry."""
    return {
        "name": "motty",
        "repo": "https://github.com/t8y2/motty",
        "license": "unverified",
        "kind": "adapter",
        "available": _MOTTY_AVAILABLE,
        "load_error": _MOTTY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_motty_available",
            "motty_memory_add",
            "motty_memory_search",
        ],
    }


__all__ = [
    "is_motty_available",
    "motty_memory_add",
    "motty_memory_search",
    "motty_get_info",
]

if _MOTTY_AVAILABLE:
    _logger.info("motty adapter configured")
else:
    _logger.debug("motty adapter not configured")
