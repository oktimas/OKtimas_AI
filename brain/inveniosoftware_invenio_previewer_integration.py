"""inveniosoftware/invenio-previewer integration for OKTIMAS.

inveniosoftware/invenio-previewer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/inveniosoftware/invenio-previewer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('INVENIOSOFTWARE_INVENIO_PREVIEWER_URL',)
_INVENIOSOFTWARE_INVENIO_PREVIEWER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INVENIOSOFTWARE_INVENIO_PREVIEWER_ENDPOINT = _val
        break
_INVENIOSOFTWARE_INVENIO_PREVIEWER_AVAILABLE = bool(_INVENIOSOFTWARE_INVENIO_PREVIEWER_ENDPOINT)
_INVENIOSOFTWARE_INVENIO_PREVIEWER_IMPORT_ERROR = None if _INVENIOSOFTWARE_INVENIO_PREVIEWER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the inveniosoftware/invenio-previewer adapter"
)


_logger = logging.getLogger("oktimas.inveniosoftware_invenio_previewer")


def is_inveniosoftware_invenio_previewer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INVENIOSOFTWARE_INVENIO_PREVIEWER_AVAILABLE


def inveniosoftware_invenio_previewer_memory_add(text: str, namespace: str = "inveniosoftware_invenio_previewer") -> str:
    """Store a note in the OKTIMAS memory layer under the inveniosoftware/invenio-previewer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def inveniosoftware_invenio_previewer_memory_search(query: str, namespace: str = "inveniosoftware_invenio_previewer", k: int = 3) -> list:
    """Search OKTIMAS memory for inveniosoftware/invenio-previewer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def inveniosoftware_invenio_previewer_get_info() -> dict:
    """Return inveniosoftware/invenio-previewer integration info for discovery/registry."""
    return {
        "name": "inveniosoftware/invenio-previewer",
        "repo": "https://github.com/inveniosoftware/invenio-previewer",
        "license": "unverified",
        "kind": "adapter",
        "available": _INVENIOSOFTWARE_INVENIO_PREVIEWER_AVAILABLE,
        "load_error": _INVENIOSOFTWARE_INVENIO_PREVIEWER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_inveniosoftware_invenio_previewer_available",
            "inveniosoftware_invenio_previewer_memory_add",
            "inveniosoftware_invenio_previewer_memory_search",
        ],
    }


__all__ = [
    "is_inveniosoftware_invenio_previewer_available",
    "inveniosoftware_invenio_previewer_memory_add",
    "inveniosoftware_invenio_previewer_memory_search",
    "inveniosoftware_invenio_previewer_get_info",
]

if _INVENIOSOFTWARE_INVENIO_PREVIEWER_AVAILABLE:
    _logger.info("inveniosoftware/invenio-previewer adapter configured")
else:
    _logger.debug("inveniosoftware/invenio-previewer adapter not configured")
