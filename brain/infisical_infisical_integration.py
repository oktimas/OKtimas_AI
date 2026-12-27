"""infisical integration for OKTIMAS.

infisical (license NOASSERTION) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/infisical/infisical

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('INFISICAL_INFISICAL_URL',)
_INFISICAL_INFISICAL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INFISICAL_INFISICAL_ENDPOINT = _val
        break
_INFISICAL_INFISICAL_AVAILABLE = bool(_INFISICAL_INFISICAL_ENDPOINT)
_INFISICAL_INFISICAL_IMPORT_ERROR = None if _INFISICAL_INFISICAL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the infisical adapter"
)


_logger = logging.getLogger("oktimas.infisical_infisical")


def is_infisical_infisical_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INFISICAL_INFISICAL_AVAILABLE


def infisical_infisical_memory_add(text: str, namespace: str = "infisical_infisical") -> str:
    """Store a note in the OKTIMAS memory layer under the infisical namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def infisical_infisical_memory_search(query: str, namespace: str = "infisical_infisical", k: int = 3) -> list:
    """Search OKTIMAS memory for infisical notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def infisical_infisical_get_info() -> dict:
    """Return infisical integration info for discovery/registry."""
    return {
        "name": "infisical",
        "repo": "https://github.com/infisical/infisical",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _INFISICAL_INFISICAL_AVAILABLE,
        "load_error": _INFISICAL_INFISICAL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_infisical_infisical_available",
            "infisical_infisical_memory_add",
            "infisical_infisical_memory_search",
        ],
    }


__all__ = [
    "is_infisical_infisical_available",
    "infisical_infisical_memory_add",
    "infisical_infisical_memory_search",
    "infisical_infisical_get_info",
]

if _INFISICAL_INFISICAL_AVAILABLE:
    _logger.info("infisical adapter configured")
else:
    _logger.debug("infisical adapter not configured")
