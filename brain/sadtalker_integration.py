"""OpenTalker/SadTalker integration for OKTIMAS.

OpenTalker/SadTalker (NOASSERTION) [1636] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenTalker/SadTalker

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SADTALKER_URL',)
_SADTALKER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SADTALKER_ENDPOINT = _val
        break
_SADTALKER_AVAILABLE = bool(_SADTALKER_ENDPOINT)
_SADTALKER_IMPORT_ERROR = None if _SADTALKER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenTalker/SadTalker adapter"
)


_logger = logging.getLogger("oktimas.sadtalker")


def is_sadtalker_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SADTALKER_AVAILABLE


def sadtalker_memory_add(text: str, namespace: str = "sadtalker") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenTalker/SadTalker namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sadtalker_memory_search(query: str, namespace: str = "sadtalker", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenTalker/SadTalker notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sadtalker_get_info() -> dict:
    """Return OpenTalker/SadTalker integration info for discovery/registry."""
    return {
        "name": "OpenTalker/SadTalker",
        "repo": "https://github.com/OpenTalker/SadTalker",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _SADTALKER_AVAILABLE,
        "load_error": _SADTALKER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sadtalker_available",
            "sadtalker_memory_add",
            "sadtalker_memory_search",
        ],
    }


__all__ = [
    "is_sadtalker_available",
    "sadtalker_memory_add",
    "sadtalker_memory_search",
    "sadtalker_get_info",
]

if _SADTALKER_AVAILABLE:
    _logger.info("OpenTalker/SadTalker adapter configured")
else:
    _logger.debug("OpenTalker/SadTalker adapter not configured")
