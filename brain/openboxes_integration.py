"""OpenBoxes integration for OKTIMAS.

Supply-chain inventory ERP API.
https://github.com/openboxes/openboxes

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENBOXES_BASE_URL',)
_OPENBOXES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENBOXES_ENDPOINT = _val
        break
_OPENBOXES_AVAILABLE = bool(_OPENBOXES_ENDPOINT)
_OPENBOXES_IMPORT_ERROR = None if _OPENBOXES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenBoxes adapter"
)


_logger = logging.getLogger("oktimas.openboxes")


def is_openboxes_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENBOXES_AVAILABLE


def openboxes_memory_add(text: str, namespace: str = "openboxes") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenBoxes namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openboxes_memory_search(query: str, namespace: str = "openboxes", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenBoxes notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openboxes_get_info() -> dict:
    """Return OpenBoxes integration info for discovery/registry."""
    return {
        "name": "OpenBoxes",
        "repo": "https://github.com/openboxes/openboxes",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _OPENBOXES_AVAILABLE,
        "load_error": _OPENBOXES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openboxes_available",
            "openboxes_memory_add",
            "openboxes_memory_search",
        ],
    }


__all__ = [
    "is_openboxes_available",
    "openboxes_memory_add",
    "openboxes_memory_search",
    "openboxes_get_info",
]

if _OPENBOXES_AVAILABLE:
    _logger.info("OpenBoxes adapter configured")
else:
    _logger.debug("OpenBoxes adapter not configured")
