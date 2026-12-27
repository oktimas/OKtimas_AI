"""snap-research/locomo integration for OKTIMAS.

snap-research/locomo (NOASSERTION) [1670] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/snap-research/locomo

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LOCOMO_URL',)
_LOCOMO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LOCOMO_ENDPOINT = _val
        break
_LOCOMO_AVAILABLE = bool(_LOCOMO_ENDPOINT)
_LOCOMO_IMPORT_ERROR = None if _LOCOMO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the snap-research/locomo adapter"
)


_logger = logging.getLogger("oktimas.locomo")


def is_locomo_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LOCOMO_AVAILABLE


def locomo_memory_add(text: str, namespace: str = "locomo") -> str:
    """Store a note in the OKTIMAS memory layer under the snap-research/locomo namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def locomo_memory_search(query: str, namespace: str = "locomo", k: int = 3) -> list:
    """Search OKTIMAS memory for snap-research/locomo notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def locomo_get_info() -> dict:
    """Return snap-research/locomo integration info for discovery/registry."""
    return {
        "name": "snap-research/locomo",
        "repo": "https://github.com/snap-research/locomo",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _LOCOMO_AVAILABLE,
        "load_error": _LOCOMO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_locomo_available",
            "locomo_memory_add",
            "locomo_memory_search",
        ],
    }


__all__ = [
    "is_locomo_available",
    "locomo_memory_add",
    "locomo_memory_search",
    "locomo_get_info",
]

if _LOCOMO_AVAILABLE:
    _logger.info("snap-research/locomo adapter configured")
else:
    _logger.debug("snap-research/locomo adapter not configured")
