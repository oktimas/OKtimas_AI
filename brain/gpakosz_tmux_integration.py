""".tmux integration for OKTIMAS.

.tmux (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gpakosz/.tmux

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GPAKOSZ_TMUX_URL',)
_GPAKOSZ_TMUX_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GPAKOSZ_TMUX_ENDPOINT = _val
        break
_GPAKOSZ_TMUX_AVAILABLE = bool(_GPAKOSZ_TMUX_ENDPOINT)
_GPAKOSZ_TMUX_IMPORT_ERROR = None if _GPAKOSZ_TMUX_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the .tmux adapter"
)


_logger = logging.getLogger("oktimas.gpakosz_tmux")


def is_gpakosz_tmux_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GPAKOSZ_TMUX_AVAILABLE


def gpakosz_tmux_memory_add(text: str, namespace: str = "gpakosz_tmux") -> str:
    """Store a note in the OKTIMAS memory layer under the .tmux namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gpakosz_tmux_memory_search(query: str, namespace: str = "gpakosz_tmux", k: int = 3) -> list:
    """Search OKTIMAS memory for .tmux notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gpakosz_tmux_get_info() -> dict:
    """Return .tmux integration info for discovery/registry."""
    return {
        "name": ".tmux",
        "repo": "https://github.com/gpakosz/.tmux",
        "license": "MIT",
        "kind": "adapter",
        "available": _GPAKOSZ_TMUX_AVAILABLE,
        "load_error": _GPAKOSZ_TMUX_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gpakosz_tmux_available",
            "gpakosz_tmux_memory_add",
            "gpakosz_tmux_memory_search",
        ],
    }


__all__ = [
    "is_gpakosz_tmux_available",
    "gpakosz_tmux_memory_add",
    "gpakosz_tmux_memory_search",
    "gpakosz_tmux_get_info",
]

if _GPAKOSZ_TMUX_AVAILABLE:
    _logger.info(".tmux adapter configured")
else:
    _logger.debug(".tmux adapter not configured")
