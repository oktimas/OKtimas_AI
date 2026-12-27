"""civicrm/org.civicrm.volunteer integration for OKTIMAS.

civicrm/org.civicrm.volunteer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/civicrm/org.civicrm.volunteer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CIVICRM_ORG_CIVICRM_VOLUNTEER_URL',)
_CIVICRM_ORG_CIVICRM_VOLUNTEER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CIVICRM_ORG_CIVICRM_VOLUNTEER_ENDPOINT = _val
        break
_CIVICRM_ORG_CIVICRM_VOLUNTEER_AVAILABLE = bool(_CIVICRM_ORG_CIVICRM_VOLUNTEER_ENDPOINT)
_CIVICRM_ORG_CIVICRM_VOLUNTEER_IMPORT_ERROR = None if _CIVICRM_ORG_CIVICRM_VOLUNTEER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the civicrm/org.civicrm.volunteer adapter"
)


_logger = logging.getLogger("oktimas.civicrm_org_civicrm_volunteer")


def is_civicrm_org_civicrm_volunteer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CIVICRM_ORG_CIVICRM_VOLUNTEER_AVAILABLE


def civicrm_org_civicrm_volunteer_memory_add(text: str, namespace: str = "civicrm_org_civicrm_volunteer") -> str:
    """Store a note in the OKTIMAS memory layer under the civicrm/org.civicrm.volunteer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def civicrm_org_civicrm_volunteer_memory_search(query: str, namespace: str = "civicrm_org_civicrm_volunteer", k: int = 3) -> list:
    """Search OKTIMAS memory for civicrm/org.civicrm.volunteer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def civicrm_org_civicrm_volunteer_get_info() -> dict:
    """Return civicrm/org.civicrm.volunteer integration info for discovery/registry."""
    return {
        "name": "civicrm/org.civicrm.volunteer",
        "repo": "https://github.com/civicrm/org.civicrm.volunteer",
        "license": "unverified",
        "kind": "adapter",
        "available": _CIVICRM_ORG_CIVICRM_VOLUNTEER_AVAILABLE,
        "load_error": _CIVICRM_ORG_CIVICRM_VOLUNTEER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_civicrm_org_civicrm_volunteer_available",
            "civicrm_org_civicrm_volunteer_memory_add",
            "civicrm_org_civicrm_volunteer_memory_search",
        ],
    }


__all__ = [
    "is_civicrm_org_civicrm_volunteer_available",
    "civicrm_org_civicrm_volunteer_memory_add",
    "civicrm_org_civicrm_volunteer_memory_search",
    "civicrm_org_civicrm_volunteer_get_info",
]

if _CIVICRM_ORG_CIVICRM_VOLUNTEER_AVAILABLE:
    _logger.info("civicrm/org.civicrm.volunteer adapter configured")
else:
    _logger.debug("civicrm/org.civicrm.volunteer adapter not configured")
