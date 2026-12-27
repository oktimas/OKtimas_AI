"""OpenGVLab/InternVL integration for OKTIMAS.

OpenGVLab/InternVL (unverified) [1095] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/OpenGVLab/InternVL

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_INTERNVL_2_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INTERNVL_2_ENDPOINT = _val
        break
_INTERNVL_2_AVAILABLE = bool(_INTERNVL_2_ENDPOINT)
_INTERNVL_2_IMPORT_ERROR = None if _INTERNVL_2_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenGVLab/InternVL adapter"
)


_logger = logging.getLogger("oktimas.internvl_2")


def is_internvl_2_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INTERNVL_2_AVAILABLE


def internvl_2_memory_add(text: str, namespace: str = "internvl_2") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenGVLab/InternVL namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def internvl_2_memory_search(query: str, namespace: str = "internvl_2", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenGVLab/InternVL notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def internvl_2_get_info() -> dict:
    """Return OpenGVLab/InternVL integration info for discovery/registry."""
    return {
        "name": "OpenGVLab/InternVL",
        "repo": "https://github.com/OpenGVLab/InternVL",
        "license": "unverified",
        "kind": "adapter",
        "available": _INTERNVL_2_AVAILABLE,
        "load_error": _INTERNVL_2_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_internvl_2_available",
            "internvl_2_memory_add",
            "internvl_2_memory_search",
        ],
    }


__all__ = [
    "is_internvl_2_available",
    "internvl_2_memory_add",
    "internvl_2_memory_search",
    "internvl_2_get_info",
]

if _INTERNVL_2_AVAILABLE:
    _logger.info("OpenGVLab/InternVL adapter configured")
else:
    _logger.debug("OpenGVLab/InternVL adapter not configured")
