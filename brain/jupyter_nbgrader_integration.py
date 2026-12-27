"""nbgrader integration for OKTIMAS.

nbgrader (license BSD-3-Clause) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jupyter/nbgrader

License: BSD-3-Clause. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JUPYTER_NBGRADER_URL',)
_JUPYTER_NBGRADER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JUPYTER_NBGRADER_ENDPOINT = _val
        break
_JUPYTER_NBGRADER_AVAILABLE = bool(_JUPYTER_NBGRADER_ENDPOINT)
_JUPYTER_NBGRADER_IMPORT_ERROR = None if _JUPYTER_NBGRADER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nbgrader adapter"
)


_logger = logging.getLogger("oktimas.jupyter_nbgrader")


def is_jupyter_nbgrader_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JUPYTER_NBGRADER_AVAILABLE


def jupyter_nbgrader_memory_add(text: str, namespace: str = "jupyter_nbgrader") -> str:
    """Store a note in the OKTIMAS memory layer under the nbgrader namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jupyter_nbgrader_memory_search(query: str, namespace: str = "jupyter_nbgrader", k: int = 3) -> list:
    """Search OKTIMAS memory for nbgrader notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jupyter_nbgrader_get_info() -> dict:
    """Return nbgrader integration info for discovery/registry."""
    return {
        "name": "nbgrader",
        "repo": "https://github.com/jupyter/nbgrader",
        "license": "BSD-3-Clause",
        "kind": "adapter",
        "available": _JUPYTER_NBGRADER_AVAILABLE,
        "load_error": _JUPYTER_NBGRADER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jupyter_nbgrader_available",
            "jupyter_nbgrader_memory_add",
            "jupyter_nbgrader_memory_search",
        ],
    }


__all__ = [
    "is_jupyter_nbgrader_available",
    "jupyter_nbgrader_memory_add",
    "jupyter_nbgrader_memory_search",
    "jupyter_nbgrader_get_info",
]

if _JUPYTER_NBGRADER_AVAILABLE:
    _logger.info("nbgrader adapter configured")
else:
    _logger.debug("nbgrader adapter not configured")
