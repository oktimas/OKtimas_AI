"""opencitations/opencitations integration for OKTIMAS.

opencitations/opencitations (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/opencitations/opencitations

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENCITATIONS_OPENCITATIONS_URL',)
_OPENCITATIONS_OPENCITATIONS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENCITATIONS_OPENCITATIONS_ENDPOINT = _val
        break
_OPENCITATIONS_OPENCITATIONS_AVAILABLE = bool(_OPENCITATIONS_OPENCITATIONS_ENDPOINT)
_OPENCITATIONS_OPENCITATIONS_IMPORT_ERROR = None if _OPENCITATIONS_OPENCITATIONS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the opencitations/opencitations adapter"
)


_logger = logging.getLogger("oktimas.opencitations_opencitations")


def is_opencitations_opencitations_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENCITATIONS_OPENCITATIONS_AVAILABLE


def opencitations_opencitations_memory_add(text: str, namespace: str = "opencitations_opencitations") -> str:
    """Store a note in the OKTIMAS memory layer under the opencitations/opencitations namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def opencitations_opencitations_memory_search(query: str, namespace: str = "opencitations_opencitations", k: int = 3) -> list:
    """Search OKTIMAS memory for opencitations/opencitations notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def opencitations_opencitations_get_info() -> dict:
    """Return opencitations/opencitations integration info for discovery/registry."""
    return {
        "name": "opencitations/opencitations",
        "repo": "https://github.com/opencitations/opencitations",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENCITATIONS_OPENCITATIONS_AVAILABLE,
        "load_error": _OPENCITATIONS_OPENCITATIONS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_opencitations_opencitations_available",
            "opencitations_opencitations_memory_add",
            "opencitations_opencitations_memory_search",
        ],
    }


__all__ = [
    "is_opencitations_opencitations_available",
    "opencitations_opencitations_memory_add",
    "opencitations_opencitations_memory_search",
    "opencitations_opencitations_get_info",
]

if _OPENCITATIONS_OPENCITATIONS_AVAILABLE:
    _logger.info("opencitations/opencitations adapter configured")
else:
    _logger.debug("opencitations/opencitations adapter not configured")
