"""OpenCATS integration for OKTIMAS.

OpenCATS (unverified) [769] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/opencats/OpenCATS

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_OPENCATS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENCATS_ENDPOINT = _val
        break
_OPENCATS_AVAILABLE = bool(_OPENCATS_ENDPOINT)
_OPENCATS_IMPORT_ERROR = None if _OPENCATS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenCATS adapter"
)


_logger = logging.getLogger("oktimas.opencats")


def is_opencats_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENCATS_AVAILABLE


def opencats_memory_add(text: str, namespace: str = "opencats") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenCATS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opencats_memory_search(query: str, namespace: str = "opencats", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenCATS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opencats_get_info() -> dict:
    """Return OpenCATS integration info for discovery/registry."""
    return {
        "name": "OpenCATS",
        "repo": "https://github.com/opencats/OpenCATS",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENCATS_AVAILABLE,
        "load_error": _OPENCATS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opencats_available",
            "opencats_memory_add",
            "opencats_memory_search",
        ],
    }


__all__ = [
    "is_opencats_available",
    "opencats_memory_add",
    "opencats_memory_search",
    "opencats_get_info",
]

if _OPENCATS_AVAILABLE:
    _logger.info("OpenCATS adapter configured")
else:
    _logger.debug("OpenCATS adapter not configured")
