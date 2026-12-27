"""inveniosoftware/invenio-rdm-records integration for OKTIMAS.

inveniosoftware/invenio-rdm-records (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/inveniosoftware/invenio-rdm-records

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('INVENIOSOFTWARE_INVENIO_RDM_RECORDS_URL',)
_INVENIOSOFTWARE_INVENIO_RDM_RECORDS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _INVENIOSOFTWARE_INVENIO_RDM_RECORDS_ENDPOINT = _val
        break
_INVENIOSOFTWARE_INVENIO_RDM_RECORDS_AVAILABLE = bool(_INVENIOSOFTWARE_INVENIO_RDM_RECORDS_ENDPOINT)
_INVENIOSOFTWARE_INVENIO_RDM_RECORDS_IMPORT_ERROR = None if _INVENIOSOFTWARE_INVENIO_RDM_RECORDS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the inveniosoftware/invenio-rdm-records adapter"
)


_logger = logging.getLogger("oktimas.inveniosoftware_invenio_rdm_records")


def is_inveniosoftware_invenio_rdm_records_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _INVENIOSOFTWARE_INVENIO_RDM_RECORDS_AVAILABLE


def inveniosoftware_invenio_rdm_records_memory_add(text: str, namespace: str = "inveniosoftware_invenio_rdm_records") -> str:
    """Store a note in the OKTIMAS memory layer under the inveniosoftware/invenio-rdm-records namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def inveniosoftware_invenio_rdm_records_memory_search(query: str, namespace: str = "inveniosoftware_invenio_rdm_records", k: int = 3) -> list:
    """Search OKTIMAS memory for inveniosoftware/invenio-rdm-records notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def inveniosoftware_invenio_rdm_records_get_info() -> dict:
    """Return inveniosoftware/invenio-rdm-records integration info for discovery/registry."""
    return {
        "name": "inveniosoftware/invenio-rdm-records",
        "repo": "https://github.com/inveniosoftware/invenio-rdm-records",
        "license": "unverified",
        "kind": "adapter",
        "available": _INVENIOSOFTWARE_INVENIO_RDM_RECORDS_AVAILABLE,
        "load_error": _INVENIOSOFTWARE_INVENIO_RDM_RECORDS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_inveniosoftware_invenio_rdm_records_available",
            "inveniosoftware_invenio_rdm_records_memory_add",
            "inveniosoftware_invenio_rdm_records_memory_search",
        ],
    }


__all__ = [
    "is_inveniosoftware_invenio_rdm_records_available",
    "inveniosoftware_invenio_rdm_records_memory_add",
    "inveniosoftware_invenio_rdm_records_memory_search",
    "inveniosoftware_invenio_rdm_records_get_info",
]

if _INVENIOSOFTWARE_INVENIO_RDM_RECORDS_AVAILABLE:
    _logger.info("inveniosoftware/invenio-rdm-records adapter configured")
else:
    _logger.debug("inveniosoftware/invenio-rdm-records adapter not configured")
