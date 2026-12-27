"""mdbartos/pysheds integration for OKTIMAS.

mdbartos/pysheds (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mdbartos/pysheds

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MDBARTOS_PYSHEDS_URL',)
_MDBARTOS_PYSHEDS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MDBARTOS_PYSHEDS_ENDPOINT = _val
        break
_MDBARTOS_PYSHEDS_AVAILABLE = bool(_MDBARTOS_PYSHEDS_ENDPOINT)
_MDBARTOS_PYSHEDS_IMPORT_ERROR = None if _MDBARTOS_PYSHEDS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mdbartos/pysheds adapter"
)


_logger = logging.getLogger("oktimas.mdbartos_pysheds")


def is_mdbartos_pysheds_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MDBARTOS_PYSHEDS_AVAILABLE


def mdbartos_pysheds_memory_add(text: str, namespace: str = "mdbartos_pysheds") -> str:
    """Store a note in the OKTIMAS memory layer under the mdbartos/pysheds namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mdbartos_pysheds_memory_search(query: str, namespace: str = "mdbartos_pysheds", k: int = 3) -> list:
    """Search OKTIMAS memory for mdbartos/pysheds notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mdbartos_pysheds_get_info() -> dict:
    """Return mdbartos/pysheds integration info for discovery/registry."""
    return {
        "name": "mdbartos/pysheds",
        "repo": "https://github.com/mdbartos/pysheds",
        "license": "unverified",
        "kind": "adapter",
        "available": _MDBARTOS_PYSHEDS_AVAILABLE,
        "load_error": _MDBARTOS_PYSHEDS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mdbartos_pysheds_available",
            "mdbartos_pysheds_memory_add",
            "mdbartos_pysheds_memory_search",
        ],
    }


__all__ = [
    "is_mdbartos_pysheds_available",
    "mdbartos_pysheds_memory_add",
    "mdbartos_pysheds_memory_search",
    "mdbartos_pysheds_get_info",
]

if _MDBARTOS_PYSHEDS_AVAILABLE:
    _logger.info("mdbartos/pysheds adapter configured")
else:
    _logger.debug("mdbartos/pysheds adapter not configured")
