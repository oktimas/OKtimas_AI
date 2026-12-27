"""OpenJev integration for OKTIMAS.

OpenJev (Apache-2.0) [37] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/alanhuangyoo/OpenJev

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENJEV_I_URL',)
_OPENJEV_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENJEV_I_ENDPOINT = _val
        break
_OPENJEV_I_AVAILABLE = bool(_OPENJEV_I_ENDPOINT)
_OPENJEV_I_IMPORT_ERROR = None if _OPENJEV_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenJev adapter"
)


_logger = logging.getLogger("oktimas.openjev_i")


def is_openjev_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENJEV_I_AVAILABLE


def openjev_i_memory_add(text: str, namespace: str = "openjev_i") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenJev namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openjev_i_memory_search(query: str, namespace: str = "openjev_i", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenJev notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openjev_i_get_info() -> dict:
    """Return OpenJev integration info for discovery/registry."""
    return {
        "name": "OpenJev",
        "repo": "https://github.com/alanhuangyoo/OpenJev",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _OPENJEV_I_AVAILABLE,
        "load_error": _OPENJEV_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openjev_i_available",
            "openjev_i_memory_add",
            "openjev_i_memory_search",
        ],
    }


__all__ = [
    "is_openjev_i_available",
    "openjev_i_memory_add",
    "openjev_i_memory_search",
    "openjev_i_get_info",
]

if _OPENJEV_I_AVAILABLE:
    _logger.info("OpenJev adapter configured")
else:
    _logger.debug("OpenJev adapter not configured")
