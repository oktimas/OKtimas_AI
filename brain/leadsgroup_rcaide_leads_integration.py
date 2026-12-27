"""leadsgroup/RCAIDE_LEADS integration for OKTIMAS.

leadsgroup/RCAIDE_LEADS (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/leadsgroup/RCAIDE_LEADS

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LEADSGROUP_RCAIDE_LEADS_URL',)
_LEADSGROUP_RCAIDE_LEADS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LEADSGROUP_RCAIDE_LEADS_ENDPOINT = _val
        break
_LEADSGROUP_RCAIDE_LEADS_AVAILABLE = bool(_LEADSGROUP_RCAIDE_LEADS_ENDPOINT)
_LEADSGROUP_RCAIDE_LEADS_IMPORT_ERROR = None if _LEADSGROUP_RCAIDE_LEADS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the leadsgroup/RCAIDE_LEADS adapter"
)


_logger = logging.getLogger("oktimas.leadsgroup_rcaide_leads")


def is_leadsgroup_rcaide_leads_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LEADSGROUP_RCAIDE_LEADS_AVAILABLE


def leadsgroup_rcaide_leads_memory_add(text: str, namespace: str = "leadsgroup_rcaide_leads") -> str:
    """Store a note in the OKTIMAS memory layer under the leadsgroup/RCAIDE_LEADS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def leadsgroup_rcaide_leads_memory_search(query: str, namespace: str = "leadsgroup_rcaide_leads", k: int = 3) -> list:
    """Search OKTIMAS memory for leadsgroup/RCAIDE_LEADS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def leadsgroup_rcaide_leads_get_info() -> dict:
    """Return leadsgroup/RCAIDE_LEADS integration info for discovery/registry."""
    return {
        "name": "leadsgroup/RCAIDE_LEADS",
        "repo": "https://github.com/leadsgroup/RCAIDE_LEADS",
        "license": "unverified",
        "kind": "adapter",
        "available": _LEADSGROUP_RCAIDE_LEADS_AVAILABLE,
        "load_error": _LEADSGROUP_RCAIDE_LEADS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_leadsgroup_rcaide_leads_available",
            "leadsgroup_rcaide_leads_memory_add",
            "leadsgroup_rcaide_leads_memory_search",
        ],
    }


__all__ = [
    "is_leadsgroup_rcaide_leads_available",
    "leadsgroup_rcaide_leads_memory_add",
    "leadsgroup_rcaide_leads_memory_search",
    "leadsgroup_rcaide_leads_get_info",
]

if _LEADSGROUP_RCAIDE_LEADS_AVAILABLE:
    _logger.info("leadsgroup/RCAIDE_LEADS adapter configured")
else:
    _logger.debug("leadsgroup/RCAIDE_LEADS adapter not configured")
