"""ncnn integration for OKTIMAS.

ncnn (BSD-3-Clause) [B168] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Tencent/ncnn

License: BSD-3-Clause. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NCNN_DIR',)
_NCNN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NCNN_ENDPOINT = _val
        break
_NCNN_AVAILABLE = bool(_NCNN_ENDPOINT)
_NCNN_IMPORT_ERROR = None if _NCNN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ncnn adapter"
)


_logger = logging.getLogger("oktimas.ncnn")


def is_ncnn_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NCNN_AVAILABLE


def ncnn_memory_add(text: str, namespace: str = "ncnn") -> str:
    """Store a note in the OKTIMAS memory layer under the ncnn namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ncnn_memory_search(query: str, namespace: str = "ncnn", k: int = 3) -> list:
    """Search OKTIMAS memory for ncnn notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ncnn_get_info() -> dict:
    """Return ncnn integration info for discovery/registry."""
    return {
        "name": "ncnn",
        "repo": "https://github.com/Tencent/ncnn",
        "license": "BSD-3-Clause",
        "kind": "adapter",
        "available": _NCNN_AVAILABLE,
        "load_error": _NCNN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ncnn_available",
            "ncnn_memory_add",
            "ncnn_memory_search",
        ],
    }


__all__ = [
    "is_ncnn_available",
    "ncnn_memory_add",
    "ncnn_memory_search",
    "ncnn_get_info",
]

if _NCNN_AVAILABLE:
    _logger.info("ncnn adapter configured")
else:
    _logger.debug("ncnn adapter not configured")
