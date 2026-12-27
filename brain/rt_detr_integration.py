"""RT-DETR integration for OKTIMAS.

RT-DETR (unverified) [897] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lyuwenyu/RT-DETR

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_RT_DETR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _RT_DETR_ENDPOINT = _val
        break
_RT_DETR_AVAILABLE = bool(_RT_DETR_ENDPOINT)
_RT_DETR_IMPORT_ERROR = None if _RT_DETR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the RT-DETR adapter"
)


_logger = logging.getLogger("oktimas.rt_detr")


def is_rt_detr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _RT_DETR_AVAILABLE


def rt_detr_memory_add(text: str, namespace: str = "rt_detr") -> str:
    """Store a note in the OKTIMAS memory layer under the RT-DETR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def rt_detr_memory_search(query: str, namespace: str = "rt_detr", k: int = 3) -> list:
    """Search OKTIMAS memory for RT-DETR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def rt_detr_get_info() -> dict:
    """Return RT-DETR integration info for discovery/registry."""
    return {
        "name": "RT-DETR",
        "repo": "https://github.com/lyuwenyu/RT-DETR",
        "license": "unverified",
        "kind": "adapter",
        "available": _RT_DETR_AVAILABLE,
        "load_error": _RT_DETR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_rt_detr_available",
            "rt_detr_memory_add",
            "rt_detr_memory_search",
        ],
    }


__all__ = [
    "is_rt_detr_available",
    "rt_detr_memory_add",
    "rt_detr_memory_search",
    "rt_detr_get_info",
]

if _RT_DETR_AVAILABLE:
    _logger.info("RT-DETR adapter configured")
else:
    _logger.debug("RT-DETR adapter not configured")
