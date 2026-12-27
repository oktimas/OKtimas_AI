"""Open-R1 integration for OKTIMAS.

Open-R1 (Apache-2.0) [B155] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/huggingface/open-r1

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_R1_DIR',)
_OPEN_R1_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_R1_ENDPOINT = _val
        break
_OPEN_R1_AVAILABLE = bool(_OPEN_R1_ENDPOINT)
_OPEN_R1_IMPORT_ERROR = None if _OPEN_R1_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Open-R1 adapter"
)


_logger = logging.getLogger("oktimas.open_r1")


def is_open_r1_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_R1_AVAILABLE


def open_r1_memory_add(text: str, namespace: str = "open_r1") -> str:
    """Store a note in the OKTIMAS memory layer under the Open-R1 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_r1_memory_search(query: str, namespace: str = "open_r1", k: int = 3) -> list:
    """Search OKTIMAS memory for Open-R1 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_r1_get_info() -> dict:
    """Return Open-R1 integration info for discovery/registry."""
    return {
        "name": "Open-R1",
        "repo": "https://github.com/huggingface/open-r1",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _OPEN_R1_AVAILABLE,
        "load_error": _OPEN_R1_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_r1_available",
            "open_r1_memory_add",
            "open_r1_memory_search",
        ],
    }


__all__ = [
    "is_open_r1_available",
    "open_r1_memory_add",
    "open_r1_memory_search",
    "open_r1_get_info",
]

if _OPEN_R1_AVAILABLE:
    _logger.info("Open-R1 adapter configured")
else:
    _logger.debug("Open-R1 adapter not configured")
