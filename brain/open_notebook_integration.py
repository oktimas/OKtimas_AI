"""Open Notebook integration for OKTIMAS.

Open Notebook (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lfnovo/open-notebook

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_NOTEBOOK_URL',)
_OPEN_NOTEBOOK_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_NOTEBOOK_ENDPOINT = _val
        break
_OPEN_NOTEBOOK_AVAILABLE = bool(_OPEN_NOTEBOOK_ENDPOINT)
_OPEN_NOTEBOOK_IMPORT_ERROR = None if _OPEN_NOTEBOOK_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Open Notebook adapter"
)


_logger = logging.getLogger("oktimas.open_notebook")


def is_open_notebook_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_NOTEBOOK_AVAILABLE


def open_notebook_memory_add(text: str, namespace: str = "open_notebook") -> str:
    """Store a note in the OKTIMAS memory layer under the Open Notebook namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_notebook_memory_search(query: str, namespace: str = "open_notebook", k: int = 3) -> list:
    """Search OKTIMAS memory for Open Notebook notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_notebook_get_info() -> dict:
    """Return Open Notebook integration info for discovery/registry."""
    return {
        "name": "Open Notebook",
        "repo": "https://github.com/lfnovo/open-notebook",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_NOTEBOOK_AVAILABLE,
        "load_error": _OPEN_NOTEBOOK_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_notebook_available",
            "open_notebook_memory_add",
            "open_notebook_memory_search",
        ],
    }


__all__ = [
    "is_open_notebook_available",
    "open_notebook_memory_add",
    "open_notebook_memory_search",
    "open_notebook_get_info",
]

if _OPEN_NOTEBOOK_AVAILABLE:
    _logger.info("Open Notebook adapter configured")
else:
    _logger.debug("Open Notebook adapter not configured")
