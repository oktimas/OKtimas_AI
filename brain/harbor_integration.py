"""Harbor integration for OKTIMAS.

Harbor (unverified) [389] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/goharbor/harbor

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HARBOR_URL',)
_HARBOR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HARBOR_ENDPOINT = _val
        break
_HARBOR_AVAILABLE = bool(_HARBOR_ENDPOINT)
_HARBOR_IMPORT_ERROR = None if _HARBOR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Harbor adapter"
)


_logger = logging.getLogger("oktimas.harbor")


def is_harbor_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HARBOR_AVAILABLE


def harbor_memory_add(text: str, namespace: str = "harbor") -> str:
    """Store a note in the OKTIMAS memory layer under the Harbor namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def harbor_memory_search(query: str, namespace: str = "harbor", k: int = 3) -> list:
    """Search OKTIMAS memory for Harbor notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def harbor_get_info() -> dict:
    """Return Harbor integration info for discovery/registry."""
    return {
        "name": "Harbor",
        "repo": "https://github.com/goharbor/harbor",
        "license": "unverified",
        "kind": "adapter",
        "available": _HARBOR_AVAILABLE,
        "load_error": _HARBOR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_harbor_available",
            "harbor_memory_add",
            "harbor_memory_search",
        ],
    }


__all__ = [
    "is_harbor_available",
    "harbor_memory_add",
    "harbor_memory_search",
    "harbor_get_info",
]

if _HARBOR_AVAILABLE:
    _logger.info("Harbor adapter configured")
else:
    _logger.debug("Harbor adapter not configured")
