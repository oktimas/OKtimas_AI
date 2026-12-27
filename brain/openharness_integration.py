"""OpenHarness integration for OKTIMAS.

OpenHarness (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hkuds/openharness

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENHARNESS_URL',)
_OPENHARNESS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENHARNESS_ENDPOINT = _val
        break
_OPENHARNESS_AVAILABLE = bool(_OPENHARNESS_ENDPOINT)
_OPENHARNESS_IMPORT_ERROR = None if _OPENHARNESS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenHarness adapter"
)


_logger = logging.getLogger("oktimas.openharness")


def is_openharness_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENHARNESS_AVAILABLE


def openharness_memory_add(text: str, namespace: str = "openharness") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenHarness namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openharness_memory_search(query: str, namespace: str = "openharness", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenHarness notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openharness_get_info() -> dict:
    """Return OpenHarness integration info for discovery/registry."""
    return {
        "name": "OpenHarness",
        "repo": "https://github.com/hkuds/openharness",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENHARNESS_AVAILABLE,
        "load_error": _OPENHARNESS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openharness_available",
            "openharness_memory_add",
            "openharness_memory_search",
        ],
    }


__all__ = [
    "is_openharness_available",
    "openharness_memory_add",
    "openharness_memory_search",
    "openharness_get_info",
]

if _OPENHARNESS_AVAILABLE:
    _logger.info("OpenHarness adapter configured")
else:
    _logger.debug("OpenHarness adapter not configured")
