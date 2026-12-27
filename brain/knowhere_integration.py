"""knowhere integration for OKTIMAS.

knowhere (Apache-2.0) [87] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Ontos-AI/knowhere

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('KNOWHERE_URL',)
_KNOWHERE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KNOWHERE_ENDPOINT = _val
        break
_KNOWHERE_AVAILABLE = bool(_KNOWHERE_ENDPOINT)
_KNOWHERE_IMPORT_ERROR = None if _KNOWHERE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the knowhere adapter"
)


_logger = logging.getLogger("oktimas.knowhere")


def is_knowhere_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KNOWHERE_AVAILABLE


def knowhere_memory_add(text: str, namespace: str = "knowhere") -> str:
    """Store a note in the OKTIMAS memory layer under the knowhere namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def knowhere_memory_search(query: str, namespace: str = "knowhere", k: int = 3) -> list:
    """Search OKTIMAS memory for knowhere notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def knowhere_get_info() -> dict:
    """Return knowhere integration info for discovery/registry."""
    return {
        "name": "knowhere",
        "repo": "https://github.com/Ontos-AI/knowhere",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _KNOWHERE_AVAILABLE,
        "load_error": _KNOWHERE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_knowhere_available",
            "knowhere_memory_add",
            "knowhere_memory_search",
        ],
    }


__all__ = [
    "is_knowhere_available",
    "knowhere_memory_add",
    "knowhere_memory_search",
    "knowhere_get_info",
]

if _KNOWHERE_AVAILABLE:
    _logger.info("knowhere adapter configured")
else:
    _logger.debug("knowhere adapter not configured")
