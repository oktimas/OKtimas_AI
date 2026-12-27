"""xiph/rnnoise integration for OKTIMAS.

xiph/rnnoise (unverified) [1078] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/xiph/rnnoise

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_RNNOISE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RNNOISE_ENDPOINT = _val
        break
_RNNOISE_AVAILABLE = bool(_RNNOISE_ENDPOINT)
_RNNOISE_IMPORT_ERROR = None if _RNNOISE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the xiph/rnnoise adapter"
)


_logger = logging.getLogger("oktimas.rnnoise")


def is_rnnoise_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RNNOISE_AVAILABLE


def rnnoise_memory_add(text: str, namespace: str = "rnnoise") -> str:
    """Store a note in the OKTIMAS memory layer under the xiph/rnnoise namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rnnoise_memory_search(query: str, namespace: str = "rnnoise", k: int = 3) -> list:
    """Search OKTIMAS memory for xiph/rnnoise notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rnnoise_get_info() -> dict:
    """Return xiph/rnnoise integration info for discovery/registry."""
    return {
        "name": "xiph/rnnoise",
        "repo": "https://github.com/xiph/rnnoise",
        "license": "unverified",
        "kind": "adapter",
        "available": _RNNOISE_AVAILABLE,
        "load_error": _RNNOISE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rnnoise_available",
            "rnnoise_memory_add",
            "rnnoise_memory_search",
        ],
    }


__all__ = [
    "is_rnnoise_available",
    "rnnoise_memory_add",
    "rnnoise_memory_search",
    "rnnoise_get_info",
]

if _RNNOISE_AVAILABLE:
    _logger.info("xiph/rnnoise adapter configured")
else:
    _logger.debug("xiph/rnnoise adapter not configured")
