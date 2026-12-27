"""ovn-org/ovn integration for OKTIMAS.

ovn-org/ovn (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ovn-org/ovn

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OVN_ORG_OVN_URL',)
_OVN_ORG_OVN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OVN_ORG_OVN_ENDPOINT = _val
        break
_OVN_ORG_OVN_AVAILABLE = bool(_OVN_ORG_OVN_ENDPOINT)
_OVN_ORG_OVN_IMPORT_ERROR = None if _OVN_ORG_OVN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ovn-org/ovn adapter"
)


_logger = logging.getLogger("oktimas.ovn_org_ovn")


def is_ovn_org_ovn_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OVN_ORG_OVN_AVAILABLE


def ovn_org_ovn_memory_add(text: str, namespace: str = "ovn_org_ovn") -> str:
    """Store a note in the OKTIMAS memory layer under the ovn-org/ovn namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ovn_org_ovn_memory_search(query: str, namespace: str = "ovn_org_ovn", k: int = 3) -> list:
    """Search OKTIMAS memory for ovn-org/ovn notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ovn_org_ovn_get_info() -> dict:
    """Return ovn-org/ovn integration info for discovery/registry."""
    return {
        "name": "ovn-org/ovn",
        "repo": "https://github.com/ovn-org/ovn",
        "license": "unverified",
        "kind": "adapter",
        "available": _OVN_ORG_OVN_AVAILABLE,
        "load_error": _OVN_ORG_OVN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ovn_org_ovn_available",
            "ovn_org_ovn_memory_add",
            "ovn_org_ovn_memory_search",
        ],
    }


__all__ = [
    "is_ovn_org_ovn_available",
    "ovn_org_ovn_memory_add",
    "ovn_org_ovn_memory_search",
    "ovn_org_ovn_get_info",
]

if _OVN_ORG_OVN_AVAILABLE:
    _logger.info("ovn-org/ovn adapter configured")
else:
    _logger.debug("ovn-org/ovn adapter not configured")
