"""OpenExecutive integration for OKTIMAS.

OpenExecutive (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/foreactlabs/openexecutive

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('FOREACTLABS_OPENEXECUTIVE_URL',)
_FOREACTLABS_OPENEXECUTIVE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _FOREACTLABS_OPENEXECUTIVE_ENDPOINT = _val
        break
_FOREACTLABS_OPENEXECUTIVE_AVAILABLE = bool(_FOREACTLABS_OPENEXECUTIVE_ENDPOINT)
_FOREACTLABS_OPENEXECUTIVE_IMPORT_ERROR = None if _FOREACTLABS_OPENEXECUTIVE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenExecutive adapter"
)


_logger = logging.getLogger("oktimas.foreactlabs_openexecutive")


def is_foreactlabs_openexecutive_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _FOREACTLABS_OPENEXECUTIVE_AVAILABLE


def foreactlabs_openexecutive_memory_add(text: str, namespace: str = "foreactlabs_openexecutive") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenExecutive namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def foreactlabs_openexecutive_memory_search(query: str, namespace: str = "foreactlabs_openexecutive", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenExecutive notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def foreactlabs_openexecutive_get_info() -> dict:
    """Return OpenExecutive integration info for discovery/registry."""
    return {
        "name": "OpenExecutive",
        "repo": "https://github.com/foreactlabs/openexecutive",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _FOREACTLABS_OPENEXECUTIVE_AVAILABLE,
        "load_error": _FOREACTLABS_OPENEXECUTIVE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_foreactlabs_openexecutive_available",
            "foreactlabs_openexecutive_memory_add",
            "foreactlabs_openexecutive_memory_search",
        ],
    }


__all__ = [
    "is_foreactlabs_openexecutive_available",
    "foreactlabs_openexecutive_memory_add",
    "foreactlabs_openexecutive_memory_search",
    "foreactlabs_openexecutive_get_info",
]

if _FOREACTLABS_OPENEXECUTIVE_AVAILABLE:
    _logger.info("OpenExecutive adapter configured")
else:
    _logger.debug("OpenExecutive adapter not configured")
