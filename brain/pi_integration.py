"""pi integration for OKTIMAS.

pi (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/earendil-works/pi

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PI_URL',)
_PI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PI_ENDPOINT = _val
        break
_PI_AVAILABLE = bool(_PI_ENDPOINT)
_PI_IMPORT_ERROR = None if _PI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pi adapter"
)


_logger = logging.getLogger("oktimas.pi")


def is_pi_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PI_AVAILABLE


def pi_memory_add(text: str, namespace: str = "pi") -> str:
    """Store a note in the OKTIMAS memory layer under the pi namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pi_memory_search(query: str, namespace: str = "pi", k: int = 3) -> list:
    """Search OKTIMAS memory for pi notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pi_get_info() -> dict:
    """Return pi integration info for discovery/registry."""
    return {
        "name": "pi",
        "repo": "https://github.com/earendil-works/pi",
        "license": "unverified",
        "kind": "adapter",
        "available": _PI_AVAILABLE,
        "load_error": _PI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pi_available",
            "pi_memory_add",
            "pi_memory_search",
        ],
    }


__all__ = [
    "is_pi_available",
    "pi_memory_add",
    "pi_memory_search",
    "pi_get_info",
]

if _PI_AVAILABLE:
    _logger.info("pi adapter configured")
else:
    _logger.debug("pi adapter not configured")
