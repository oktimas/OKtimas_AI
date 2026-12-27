"""gatekeeper integration for OKTIMAS.

gatekeeper (unverified) [1575] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/open-policy-agent/gatekeeper

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GATEKEEPER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GATEKEEPER_ENDPOINT = _val
        break
_GATEKEEPER_AVAILABLE = bool(_GATEKEEPER_ENDPOINT)
_GATEKEEPER_IMPORT_ERROR = None if _GATEKEEPER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gatekeeper adapter"
)


_logger = logging.getLogger("oktimas.gatekeeper")


def is_gatekeeper_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GATEKEEPER_AVAILABLE


def gatekeeper_memory_add(text: str, namespace: str = "gatekeeper") -> str:
    """Store a note in the OKTIMAS memory layer under the gatekeeper namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gatekeeper_memory_search(query: str, namespace: str = "gatekeeper", k: int = 3) -> list:
    """Search OKTIMAS memory for gatekeeper notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gatekeeper_get_info() -> dict:
    """Return gatekeeper integration info for discovery/registry."""
    return {
        "name": "gatekeeper",
        "repo": "https://github.com/open-policy-agent/gatekeeper",
        "license": "unverified",
        "kind": "adapter",
        "available": _GATEKEEPER_AVAILABLE,
        "load_error": _GATEKEEPER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gatekeeper_available",
            "gatekeeper_memory_add",
            "gatekeeper_memory_search",
        ],
    }


__all__ = [
    "is_gatekeeper_available",
    "gatekeeper_memory_add",
    "gatekeeper_memory_search",
    "gatekeeper_get_info",
]

if _GATEKEEPER_AVAILABLE:
    _logger.info("gatekeeper adapter configured")
else:
    _logger.debug("gatekeeper adapter not configured")
