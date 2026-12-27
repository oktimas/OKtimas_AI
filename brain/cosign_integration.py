"""cosign integration for OKTIMAS.

cosign (unverified) [1507] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sigstore/cosign

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_COSIGN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COSIGN_ENDPOINT = _val
        break
_COSIGN_AVAILABLE = bool(_COSIGN_ENDPOINT)
_COSIGN_IMPORT_ERROR = None if _COSIGN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cosign adapter"
)


_logger = logging.getLogger("oktimas.cosign")


def is_cosign_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COSIGN_AVAILABLE


def cosign_memory_add(text: str, namespace: str = "cosign") -> str:
    """Store a note in the OKTIMAS memory layer under the cosign namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cosign_memory_search(query: str, namespace: str = "cosign", k: int = 3) -> list:
    """Search OKTIMAS memory for cosign notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cosign_get_info() -> dict:
    """Return cosign integration info for discovery/registry."""
    return {
        "name": "cosign",
        "repo": "https://github.com/sigstore/cosign",
        "license": "unverified",
        "kind": "adapter",
        "available": _COSIGN_AVAILABLE,
        "load_error": _COSIGN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cosign_available",
            "cosign_memory_add",
            "cosign_memory_search",
        ],
    }


__all__ = [
    "is_cosign_available",
    "cosign_memory_add",
    "cosign_memory_search",
    "cosign_get_info",
]

if _COSIGN_AVAILABLE:
    _logger.info("cosign adapter configured")
else:
    _logger.debug("cosign adapter not configured")
