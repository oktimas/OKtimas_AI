"""nextcloud/contacts integration for OKTIMAS.

nextcloud/contacts (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nextcloud/contacts

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NEXTCLOUD_CONTACTS_URL',)
_NEXTCLOUD_CONTACTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NEXTCLOUD_CONTACTS_ENDPOINT = _val
        break
_NEXTCLOUD_CONTACTS_AVAILABLE = bool(_NEXTCLOUD_CONTACTS_ENDPOINT)
_NEXTCLOUD_CONTACTS_IMPORT_ERROR = None if _NEXTCLOUD_CONTACTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nextcloud/contacts adapter"
)


_logger = logging.getLogger("oktimas.nextcloud_contacts")


def is_nextcloud_contacts_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NEXTCLOUD_CONTACTS_AVAILABLE


def nextcloud_contacts_memory_add(text: str, namespace: str = "nextcloud_contacts") -> str:
    """Store a note in the OKTIMAS memory layer under the nextcloud/contacts namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nextcloud_contacts_memory_search(query: str, namespace: str = "nextcloud_contacts", k: int = 3) -> list:
    """Search OKTIMAS memory for nextcloud/contacts notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nextcloud_contacts_get_info() -> dict:
    """Return nextcloud/contacts integration info for discovery/registry."""
    return {
        "name": "nextcloud/contacts",
        "repo": "https://github.com/nextcloud/contacts",
        "license": "unverified",
        "kind": "adapter",
        "available": _NEXTCLOUD_CONTACTS_AVAILABLE,
        "load_error": _NEXTCLOUD_CONTACTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nextcloud_contacts_available",
            "nextcloud_contacts_memory_add",
            "nextcloud_contacts_memory_search",
        ],
    }


__all__ = [
    "is_nextcloud_contacts_available",
    "nextcloud_contacts_memory_add",
    "nextcloud_contacts_memory_search",
    "nextcloud_contacts_get_info",
]

if _NEXTCLOUD_CONTACTS_AVAILABLE:
    _logger.info("nextcloud/contacts adapter configured")
else:
    _logger.debug("nextcloud/contacts adapter not configured")
