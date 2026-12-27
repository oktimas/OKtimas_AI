"""workgpt integration for OKTIMAS.

workgpt (MIT) [78] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/team-openpm/workgpt

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WORKGPT_URL',)
_WORKGPT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WORKGPT_ENDPOINT = _val
        break
_WORKGPT_AVAILABLE = bool(_WORKGPT_ENDPOINT)
_WORKGPT_IMPORT_ERROR = None if _WORKGPT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the workgpt adapter"
)


_logger = logging.getLogger("oktimas.workgpt")


def is_workgpt_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WORKGPT_AVAILABLE


def workgpt_memory_add(text: str, namespace: str = "workgpt") -> str:
    """Store a note in the OKTIMAS memory layer under the workgpt namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def workgpt_memory_search(query: str, namespace: str = "workgpt", k: int = 3) -> list:
    """Search OKTIMAS memory for workgpt notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def workgpt_get_info() -> dict:
    """Return workgpt integration info for discovery/registry."""
    return {
        "name": "workgpt",
        "repo": "https://github.com/team-openpm/workgpt",
        "license": "MIT",
        "kind": "adapter",
        "available": _WORKGPT_AVAILABLE,
        "load_error": _WORKGPT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_workgpt_available",
            "workgpt_memory_add",
            "workgpt_memory_search",
        ],
    }


__all__ = [
    "is_workgpt_available",
    "workgpt_memory_add",
    "workgpt_memory_search",
    "workgpt_get_info",
]

if _WORKGPT_AVAILABLE:
    _logger.info("workgpt adapter configured")
else:
    _logger.debug("workgpt adapter not configured")
