"""cryptpad/cryptpad integration for OKTIMAS.

cryptpad/cryptpad (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cryptpad/cryptpad

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CRYPTPAD_CRYPTPAD_URL',)
_CRYPTPAD_CRYPTPAD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CRYPTPAD_CRYPTPAD_ENDPOINT = _val
        break
_CRYPTPAD_CRYPTPAD_AVAILABLE = bool(_CRYPTPAD_CRYPTPAD_ENDPOINT)
_CRYPTPAD_CRYPTPAD_IMPORT_ERROR = None if _CRYPTPAD_CRYPTPAD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cryptpad/cryptpad adapter"
)


_logger = logging.getLogger("oktimas.cryptpad_cryptpad")


def is_cryptpad_cryptpad_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CRYPTPAD_CRYPTPAD_AVAILABLE


def cryptpad_cryptpad_memory_add(text: str, namespace: str = "cryptpad_cryptpad") -> str:
    """Store a note in the OKTIMAS memory layer under the cryptpad/cryptpad namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cryptpad_cryptpad_memory_search(query: str, namespace: str = "cryptpad_cryptpad", k: int = 3) -> list:
    """Search OKTIMAS memory for cryptpad/cryptpad notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cryptpad_cryptpad_get_info() -> dict:
    """Return cryptpad/cryptpad integration info for discovery/registry."""
    return {
        "name": "cryptpad/cryptpad",
        "repo": "https://github.com/cryptpad/cryptpad",
        "license": "unverified",
        "kind": "adapter",
        "available": _CRYPTPAD_CRYPTPAD_AVAILABLE,
        "load_error": _CRYPTPAD_CRYPTPAD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cryptpad_cryptpad_available",
            "cryptpad_cryptpad_memory_add",
            "cryptpad_cryptpad_memory_search",
        ],
    }


__all__ = [
    "is_cryptpad_cryptpad_available",
    "cryptpad_cryptpad_memory_add",
    "cryptpad_cryptpad_memory_search",
    "cryptpad_cryptpad_get_info",
]

if _CRYPTPAD_CRYPTPAD_AVAILABLE:
    _logger.info("cryptpad/cryptpad adapter configured")
else:
    _logger.debug("cryptpad/cryptpad adapter not configured")
