"""choderalab/openmmtools integration for OKTIMAS.

choderalab/openmmtools (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/choderalab/openmmtools

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CHODERALAB_OPENMMTOOLS_URL',)
_CHODERALAB_OPENMMTOOLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CHODERALAB_OPENMMTOOLS_ENDPOINT = _val
        break
_CHODERALAB_OPENMMTOOLS_AVAILABLE = bool(_CHODERALAB_OPENMMTOOLS_ENDPOINT)
_CHODERALAB_OPENMMTOOLS_IMPORT_ERROR = None if _CHODERALAB_OPENMMTOOLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the choderalab/openmmtools adapter"
)


_logger = logging.getLogger("oktimas.choderalab_openmmtools")


def is_choderalab_openmmtools_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CHODERALAB_OPENMMTOOLS_AVAILABLE


def choderalab_openmmtools_memory_add(text: str, namespace: str = "choderalab_openmmtools") -> str:
    """Store a note in the OKTIMAS memory layer under the choderalab/openmmtools namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def choderalab_openmmtools_memory_search(query: str, namespace: str = "choderalab_openmmtools", k: int = 3) -> list:
    """Search OKTIMAS memory for choderalab/openmmtools notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def choderalab_openmmtools_get_info() -> dict:
    """Return choderalab/openmmtools integration info for discovery/registry."""
    return {
        "name": "choderalab/openmmtools",
        "repo": "https://github.com/choderalab/openmmtools",
        "license": "unverified",
        "kind": "adapter",
        "available": _CHODERALAB_OPENMMTOOLS_AVAILABLE,
        "load_error": _CHODERALAB_OPENMMTOOLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_choderalab_openmmtools_available",
            "choderalab_openmmtools_memory_add",
            "choderalab_openmmtools_memory_search",
        ],
    }


__all__ = [
    "is_choderalab_openmmtools_available",
    "choderalab_openmmtools_memory_add",
    "choderalab_openmmtools_memory_search",
    "choderalab_openmmtools_get_info",
]

if _CHODERALAB_OPENMMTOOLS_AVAILABLE:
    _logger.info("choderalab/openmmtools adapter configured")
else:
    _logger.debug("choderalab/openmmtools adapter not configured")
