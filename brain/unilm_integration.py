"""unilm integration for OKTIMAS.

unilm (unverified) [662] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/microsoft/unilm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_UNILM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _UNILM_ENDPOINT = _val
        break
_UNILM_AVAILABLE = bool(_UNILM_ENDPOINT)
_UNILM_IMPORT_ERROR = None if _UNILM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the unilm adapter"
)


_logger = logging.getLogger("oktimas.unilm")


def is_unilm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _UNILM_AVAILABLE


def unilm_memory_add(text: str, namespace: str = "unilm") -> str:
    """Store a note in the OKTIMAS memory layer under the unilm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def unilm_memory_search(query: str, namespace: str = "unilm", k: int = 3) -> list:
    """Search OKTIMAS memory for unilm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def unilm_get_info() -> dict:
    """Return unilm integration info for discovery/registry."""
    return {
        "name": "unilm",
        "repo": "https://github.com/microsoft/unilm",
        "license": "unverified",
        "kind": "adapter",
        "available": _UNILM_AVAILABLE,
        "load_error": _UNILM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_unilm_available",
            "unilm_memory_add",
            "unilm_memory_search",
        ],
    }


__all__ = [
    "is_unilm_available",
    "unilm_memory_add",
    "unilm_memory_search",
    "unilm_get_info",
]

if _UNILM_AVAILABLE:
    _logger.info("unilm adapter configured")
else:
    _logger.debug("unilm adapter not configured")
