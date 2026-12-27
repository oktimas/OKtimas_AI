"""Phoenix integration for OKTIMAS.

Phoenix (unverified) [530] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/phoenixframework/phoenix

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_PHOENIX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PHOENIX_ENDPOINT = _val
        break
_PHOENIX_AVAILABLE = bool(_PHOENIX_ENDPOINT)
_PHOENIX_IMPORT_ERROR = None if _PHOENIX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Phoenix adapter"
)


_logger = logging.getLogger("oktimas.phoenix")


def is_phoenix_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PHOENIX_AVAILABLE


def phoenix_memory_add(text: str, namespace: str = "phoenix") -> str:
    """Store a note in the OKTIMAS memory layer under the Phoenix namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def phoenix_memory_search(query: str, namespace: str = "phoenix", k: int = 3) -> list:
    """Search OKTIMAS memory for Phoenix notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def phoenix_get_info() -> dict:
    """Return Phoenix integration info for discovery/registry."""
    return {
        "name": "Phoenix",
        "repo": "https://github.com/phoenixframework/phoenix",
        "license": "unverified",
        "kind": "adapter",
        "available": _PHOENIX_AVAILABLE,
        "load_error": _PHOENIX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_phoenix_available",
            "phoenix_memory_add",
            "phoenix_memory_search",
        ],
    }


__all__ = [
    "is_phoenix_available",
    "phoenix_memory_add",
    "phoenix_memory_search",
    "phoenix_get_info",
]

if _PHOENIX_AVAILABLE:
    _logger.info("Phoenix adapter configured")
else:
    _logger.debug("Phoenix adapter not configured")
