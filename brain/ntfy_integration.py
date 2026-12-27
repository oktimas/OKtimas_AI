"""ntfy integration for OKTIMAS.

ntfy (unverified) [727] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/binwiederhier/ntfy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_NTFY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NTFY_ENDPOINT = _val
        break
_NTFY_AVAILABLE = bool(_NTFY_ENDPOINT)
_NTFY_IMPORT_ERROR = None if _NTFY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ntfy adapter"
)


_logger = logging.getLogger("oktimas.ntfy")


def is_ntfy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NTFY_AVAILABLE


def ntfy_memory_add(text: str, namespace: str = "ntfy") -> str:
    """Store a note in the OKTIMAS memory layer under the ntfy namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ntfy_memory_search(query: str, namespace: str = "ntfy", k: int = 3) -> list:
    """Search OKTIMAS memory for ntfy notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ntfy_get_info() -> dict:
    """Return ntfy integration info for discovery/registry."""
    return {
        "name": "ntfy",
        "repo": "https://github.com/binwiederhier/ntfy",
        "license": "unverified",
        "kind": "adapter",
        "available": _NTFY_AVAILABLE,
        "load_error": _NTFY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ntfy_available",
            "ntfy_memory_add",
            "ntfy_memory_search",
        ],
    }


__all__ = [
    "is_ntfy_available",
    "ntfy_memory_add",
    "ntfy_memory_search",
    "ntfy_get_info",
]

if _NTFY_AVAILABLE:
    _logger.info("ntfy adapter configured")
else:
    _logger.debug("ntfy adapter not configured")
