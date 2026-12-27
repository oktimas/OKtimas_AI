"""notebooklm-py integration for OKTIMAS.

notebooklm-py (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/teng-lin/notebooklm-py

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NOTEBOOKLM_PY_URL',)
_NOTEBOOKLM_PY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NOTEBOOKLM_PY_ENDPOINT = _val
        break
_NOTEBOOKLM_PY_AVAILABLE = bool(_NOTEBOOKLM_PY_ENDPOINT)
_NOTEBOOKLM_PY_IMPORT_ERROR = None if _NOTEBOOKLM_PY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the notebooklm-py adapter"
)


_logger = logging.getLogger("oktimas.notebooklm_py")


def is_notebooklm_py_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NOTEBOOKLM_PY_AVAILABLE


def notebooklm_py_memory_add(text: str, namespace: str = "notebooklm_py") -> str:
    """Store a note in the OKTIMAS memory layer under the notebooklm-py namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def notebooklm_py_memory_search(query: str, namespace: str = "notebooklm_py", k: int = 3) -> list:
    """Search OKTIMAS memory for notebooklm-py notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def notebooklm_py_get_info() -> dict:
    """Return notebooklm-py integration info for discovery/registry."""
    return {
        "name": "notebooklm-py",
        "repo": "https://github.com/teng-lin/notebooklm-py",
        "license": "unverified",
        "kind": "adapter",
        "available": _NOTEBOOKLM_PY_AVAILABLE,
        "load_error": _NOTEBOOKLM_PY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_notebooklm_py_available",
            "notebooklm_py_memory_add",
            "notebooklm_py_memory_search",
        ],
    }


__all__ = [
    "is_notebooklm_py_available",
    "notebooklm_py_memory_add",
    "notebooklm_py_memory_search",
    "notebooklm_py_get_info",
]

if _NOTEBOOKLM_PY_AVAILABLE:
    _logger.info("notebooklm-py adapter configured")
else:
    _logger.debug("notebooklm-py adapter not configured")
