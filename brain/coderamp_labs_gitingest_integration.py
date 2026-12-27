"""gitingest integration for OKTIMAS.

gitingest (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/coderamp-labs/gitingest

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CODERAMP_LABS_GITINGEST_URL',)
_CODERAMP_LABS_GITINGEST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CODERAMP_LABS_GITINGEST_ENDPOINT = _val
        break
_CODERAMP_LABS_GITINGEST_AVAILABLE = bool(_CODERAMP_LABS_GITINGEST_ENDPOINT)
_CODERAMP_LABS_GITINGEST_IMPORT_ERROR = None if _CODERAMP_LABS_GITINGEST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gitingest adapter"
)


_logger = logging.getLogger("oktimas.coderamp_labs_gitingest")


def is_coderamp_labs_gitingest_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CODERAMP_LABS_GITINGEST_AVAILABLE


def coderamp_labs_gitingest_memory_add(text: str, namespace: str = "coderamp_labs_gitingest") -> str:
    """Store a note in the OKTIMAS memory layer under the gitingest namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def coderamp_labs_gitingest_memory_search(query: str, namespace: str = "coderamp_labs_gitingest", k: int = 3) -> list:
    """Search OKTIMAS memory for gitingest notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def coderamp_labs_gitingest_get_info() -> dict:
    """Return gitingest integration info for discovery/registry."""
    return {
        "name": "gitingest",
        "repo": "https://github.com/coderamp-labs/gitingest",
        "license": "MIT",
        "kind": "adapter",
        "available": _CODERAMP_LABS_GITINGEST_AVAILABLE,
        "load_error": _CODERAMP_LABS_GITINGEST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_coderamp_labs_gitingest_available",
            "coderamp_labs_gitingest_memory_add",
            "coderamp_labs_gitingest_memory_search",
        ],
    }


__all__ = [
    "is_coderamp_labs_gitingest_available",
    "coderamp_labs_gitingest_memory_add",
    "coderamp_labs_gitingest_memory_search",
    "coderamp_labs_gitingest_get_info",
]

if _CODERAMP_LABS_GITINGEST_AVAILABLE:
    _logger.info("gitingest adapter configured")
else:
    _logger.debug("gitingest adapter not configured")
