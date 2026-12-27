"""signoz integration for OKTIMAS.

signoz (license NOASSERTION) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/signoz/signoz

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SIGNOZ_SIGNOZ_URL',)
_SIGNOZ_SIGNOZ_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SIGNOZ_SIGNOZ_ENDPOINT = _val
        break
_SIGNOZ_SIGNOZ_AVAILABLE = bool(_SIGNOZ_SIGNOZ_ENDPOINT)
_SIGNOZ_SIGNOZ_IMPORT_ERROR = None if _SIGNOZ_SIGNOZ_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the signoz adapter"
)


_logger = logging.getLogger("oktimas.signoz_signoz")


def is_signoz_signoz_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SIGNOZ_SIGNOZ_AVAILABLE


def signoz_signoz_memory_add(text: str, namespace: str = "signoz_signoz") -> str:
    """Store a note in the OKTIMAS memory layer under the signoz namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def signoz_signoz_memory_search(query: str, namespace: str = "signoz_signoz", k: int = 3) -> list:
    """Search OKTIMAS memory for signoz notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def signoz_signoz_get_info() -> dict:
    """Return signoz integration info for discovery/registry."""
    return {
        "name": "signoz",
        "repo": "https://github.com/signoz/signoz",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _SIGNOZ_SIGNOZ_AVAILABLE,
        "load_error": _SIGNOZ_SIGNOZ_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_signoz_signoz_available",
            "signoz_signoz_memory_add",
            "signoz_signoz_memory_search",
        ],
    }


__all__ = [
    "is_signoz_signoz_available",
    "signoz_signoz_memory_add",
    "signoz_signoz_memory_search",
    "signoz_signoz_get_info",
]

if _SIGNOZ_SIGNOZ_AVAILABLE:
    _logger.info("signoz adapter configured")
else:
    _logger.debug("signoz adapter not configured")
