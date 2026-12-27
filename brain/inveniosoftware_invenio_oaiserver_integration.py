"""inveniosoftware/invenio-oaiserver integration for OKTIMAS.

inveniosoftware/invenio-oaiserver (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/inveniosoftware/invenio-oaiserver

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('INVENIOSOFTWARE_INVENIO_OAISERVER_URL',)
_INVENIOSOFTWARE_INVENIO_OAISERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INVENIOSOFTWARE_INVENIO_OAISERVER_ENDPOINT = _val
        break
_INVENIOSOFTWARE_INVENIO_OAISERVER_AVAILABLE = bool(_INVENIOSOFTWARE_INVENIO_OAISERVER_ENDPOINT)
_INVENIOSOFTWARE_INVENIO_OAISERVER_IMPORT_ERROR = None if _INVENIOSOFTWARE_INVENIO_OAISERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the inveniosoftware/invenio-oaiserver adapter"
)


_logger = logging.getLogger("oktimas.inveniosoftware_invenio_oaiserver")


def is_inveniosoftware_invenio_oaiserver_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INVENIOSOFTWARE_INVENIO_OAISERVER_AVAILABLE


def inveniosoftware_invenio_oaiserver_memory_add(text: str, namespace: str = "inveniosoftware_invenio_oaiserver") -> str:
    """Store a note in the OKTIMAS memory layer under the inveniosoftware/invenio-oaiserver namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def inveniosoftware_invenio_oaiserver_memory_search(query: str, namespace: str = "inveniosoftware_invenio_oaiserver", k: int = 3) -> list:
    """Search OKTIMAS memory for inveniosoftware/invenio-oaiserver notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def inveniosoftware_invenio_oaiserver_get_info() -> dict:
    """Return inveniosoftware/invenio-oaiserver integration info for discovery/registry."""
    return {
        "name": "inveniosoftware/invenio-oaiserver",
        "repo": "https://github.com/inveniosoftware/invenio-oaiserver",
        "license": "unverified",
        "kind": "adapter",
        "available": _INVENIOSOFTWARE_INVENIO_OAISERVER_AVAILABLE,
        "load_error": _INVENIOSOFTWARE_INVENIO_OAISERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_inveniosoftware_invenio_oaiserver_available",
            "inveniosoftware_invenio_oaiserver_memory_add",
            "inveniosoftware_invenio_oaiserver_memory_search",
        ],
    }


__all__ = [
    "is_inveniosoftware_invenio_oaiserver_available",
    "inveniosoftware_invenio_oaiserver_memory_add",
    "inveniosoftware_invenio_oaiserver_memory_search",
    "inveniosoftware_invenio_oaiserver_get_info",
]

if _INVENIOSOFTWARE_INVENIO_OAISERVER_AVAILABLE:
    _logger.info("inveniosoftware/invenio-oaiserver adapter configured")
else:
    _logger.debug("inveniosoftware/invenio-oaiserver adapter not configured")
