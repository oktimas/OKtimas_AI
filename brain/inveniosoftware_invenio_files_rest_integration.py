"""inveniosoftware/invenio-files-rest integration for OKTIMAS.

inveniosoftware/invenio-files-rest (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/inveniosoftware/invenio-files-rest

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('INVENIOSOFTWARE_INVENIO_FILES_REST_URL',)
_INVENIOSOFTWARE_INVENIO_FILES_REST_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INVENIOSOFTWARE_INVENIO_FILES_REST_ENDPOINT = _val
        break
_INVENIOSOFTWARE_INVENIO_FILES_REST_AVAILABLE = bool(_INVENIOSOFTWARE_INVENIO_FILES_REST_ENDPOINT)
_INVENIOSOFTWARE_INVENIO_FILES_REST_IMPORT_ERROR = None if _INVENIOSOFTWARE_INVENIO_FILES_REST_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the inveniosoftware/invenio-files-rest adapter"
)


_logger = logging.getLogger("oktimas.inveniosoftware_invenio_files_rest")


def is_inveniosoftware_invenio_files_rest_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INVENIOSOFTWARE_INVENIO_FILES_REST_AVAILABLE


def inveniosoftware_invenio_files_rest_memory_add(text: str, namespace: str = "inveniosoftware_invenio_files_rest") -> str:
    """Store a note in the OKTIMAS memory layer under the inveniosoftware/invenio-files-rest namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def inveniosoftware_invenio_files_rest_memory_search(query: str, namespace: str = "inveniosoftware_invenio_files_rest", k: int = 3) -> list:
    """Search OKTIMAS memory for inveniosoftware/invenio-files-rest notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def inveniosoftware_invenio_files_rest_get_info() -> dict:
    """Return inveniosoftware/invenio-files-rest integration info for discovery/registry."""
    return {
        "name": "inveniosoftware/invenio-files-rest",
        "repo": "https://github.com/inveniosoftware/invenio-files-rest",
        "license": "unverified",
        "kind": "adapter",
        "available": _INVENIOSOFTWARE_INVENIO_FILES_REST_AVAILABLE,
        "load_error": _INVENIOSOFTWARE_INVENIO_FILES_REST_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_inveniosoftware_invenio_files_rest_available",
            "inveniosoftware_invenio_files_rest_memory_add",
            "inveniosoftware_invenio_files_rest_memory_search",
        ],
    }


__all__ = [
    "is_inveniosoftware_invenio_files_rest_available",
    "inveniosoftware_invenio_files_rest_memory_add",
    "inveniosoftware_invenio_files_rest_memory_search",
    "inveniosoftware_invenio_files_rest_get_info",
]

if _INVENIOSOFTWARE_INVENIO_FILES_REST_AVAILABLE:
    _logger.info("inveniosoftware/invenio-files-rest adapter configured")
else:
    _logger.debug("inveniosoftware/invenio-files-rest adapter not configured")
