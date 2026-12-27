"""TodoEvolve integration for OKTIMAS.

TodoEvolve (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ecthelionliu/todoevolve

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TODOEVOLVE_URL',)
_TODOEVOLVE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TODOEVOLVE_ENDPOINT = _val
        break
_TODOEVOLVE_AVAILABLE = bool(_TODOEVOLVE_ENDPOINT)
_TODOEVOLVE_IMPORT_ERROR = None if _TODOEVOLVE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TodoEvolve adapter"
)


_logger = logging.getLogger("oktimas.todoevolve")


def is_todoevolve_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TODOEVOLVE_AVAILABLE


def todoevolve_memory_add(text: str, namespace: str = "todoevolve") -> str:
    """Store a note in the OKTIMAS memory layer under the TodoEvolve namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def todoevolve_memory_search(query: str, namespace: str = "todoevolve", k: int = 3) -> list:
    """Search OKTIMAS memory for TodoEvolve notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def todoevolve_get_info() -> dict:
    """Return TodoEvolve integration info for discovery/registry."""
    return {
        "name": "TodoEvolve",
        "repo": "https://github.com/ecthelionliu/todoevolve",
        "license": "unverified",
        "kind": "adapter",
        "available": _TODOEVOLVE_AVAILABLE,
        "load_error": _TODOEVOLVE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_todoevolve_available",
            "todoevolve_memory_add",
            "todoevolve_memory_search",
        ],
    }


__all__ = [
    "is_todoevolve_available",
    "todoevolve_memory_add",
    "todoevolve_memory_search",
    "todoevolve_get_info",
]

if _TODOEVOLVE_AVAILABLE:
    _logger.info("TodoEvolve adapter configured")
else:
    _logger.debug("TodoEvolve adapter not configured")
