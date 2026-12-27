"""holmesgpt integration for OKTIMAS.

holmesgpt (Apache-2.0) [89] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/HolmesGPT/holmesgpt

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HOLMESGPT_URL',)
_HOLMESGPT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HOLMESGPT_ENDPOINT = _val
        break
_HOLMESGPT_AVAILABLE = bool(_HOLMESGPT_ENDPOINT)
_HOLMESGPT_IMPORT_ERROR = None if _HOLMESGPT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the holmesgpt adapter"
)


_logger = logging.getLogger("oktimas.holmesgpt")


def is_holmesgpt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HOLMESGPT_AVAILABLE


def holmesgpt_memory_add(text: str, namespace: str = "holmesgpt") -> str:
    """Store a note in the OKTIMAS memory layer under the holmesgpt namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def holmesgpt_memory_search(query: str, namespace: str = "holmesgpt", k: int = 3) -> list:
    """Search OKTIMAS memory for holmesgpt notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def holmesgpt_get_info() -> dict:
    """Return holmesgpt integration info for discovery/registry."""
    return {
        "name": "holmesgpt",
        "repo": "https://github.com/HolmesGPT/holmesgpt",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _HOLMESGPT_AVAILABLE,
        "load_error": _HOLMESGPT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_holmesgpt_available",
            "holmesgpt_memory_add",
            "holmesgpt_memory_search",
        ],
    }


__all__ = [
    "is_holmesgpt_available",
    "holmesgpt_memory_add",
    "holmesgpt_memory_search",
    "holmesgpt_get_info",
]

if _HOLMESGPT_AVAILABLE:
    _logger.info("holmesgpt adapter configured")
else:
    _logger.debug("holmesgpt adapter not configured")
