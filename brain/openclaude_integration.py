"""openclaude integration for OKTIMAS.

openclaude (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Twigpine/openclaude

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENCLAUDE_URL',)
_OPENCLAUDE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENCLAUDE_ENDPOINT = _val
        break
_OPENCLAUDE_AVAILABLE = bool(_OPENCLAUDE_ENDPOINT)
_OPENCLAUDE_IMPORT_ERROR = None if _OPENCLAUDE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openclaude adapter"
)


_logger = logging.getLogger("oktimas.openclaude")


def is_openclaude_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENCLAUDE_AVAILABLE


def openclaude_memory_add(text: str, namespace: str = "openclaude") -> str:
    """Store a note in the OKTIMAS memory layer under the openclaude namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openclaude_memory_search(query: str, namespace: str = "openclaude", k: int = 3) -> list:
    """Search OKTIMAS memory for openclaude notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openclaude_get_info() -> dict:
    """Return openclaude integration info for discovery/registry."""
    return {
        "name": "openclaude",
        "repo": "https://github.com/Twigpine/openclaude",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENCLAUDE_AVAILABLE,
        "load_error": _OPENCLAUDE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openclaude_available",
            "openclaude_memory_add",
            "openclaude_memory_search",
        ],
    }


__all__ = [
    "is_openclaude_available",
    "openclaude_memory_add",
    "openclaude_memory_search",
    "openclaude_get_info",
]

if _OPENCLAUDE_AVAILABLE:
    _logger.info("openclaude adapter configured")
else:
    _logger.debug("openclaude adapter not configured")
