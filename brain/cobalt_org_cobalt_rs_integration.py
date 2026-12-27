"""cobalt-org/cobalt.rs integration for OKTIMAS.

cobalt-org/cobalt.rs (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cobalt-org/cobalt.rs

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('COBALT_ORG_COBALT_RS_URL',)
_COBALT_ORG_COBALT_RS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _COBALT_ORG_COBALT_RS_ENDPOINT = _val
        break
_COBALT_ORG_COBALT_RS_AVAILABLE = bool(_COBALT_ORG_COBALT_RS_ENDPOINT)
_COBALT_ORG_COBALT_RS_IMPORT_ERROR = None if _COBALT_ORG_COBALT_RS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the cobalt-org/cobalt.rs adapter"
)


_logger = logging.getLogger("oktimas.cobalt_org_cobalt_rs")


def is_cobalt_org_cobalt_rs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _COBALT_ORG_COBALT_RS_AVAILABLE


def cobalt_org_cobalt_rs_memory_add(text: str, namespace: str = "cobalt_org_cobalt_rs") -> str:
    """Store a note in the OKTIMAS memory layer under the cobalt-org/cobalt.rs namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cobalt_org_cobalt_rs_memory_search(query: str, namespace: str = "cobalt_org_cobalt_rs", k: int = 3) -> list:
    """Search OKTIMAS memory for cobalt-org/cobalt.rs notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cobalt_org_cobalt_rs_get_info() -> dict:
    """Return cobalt-org/cobalt.rs integration info for discovery/registry."""
    return {
        "name": "cobalt-org/cobalt.rs",
        "repo": "https://github.com/cobalt-org/cobalt.rs",
        "license": "unverified",
        "kind": "adapter",
        "available": _COBALT_ORG_COBALT_RS_AVAILABLE,
        "load_error": _COBALT_ORG_COBALT_RS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cobalt_org_cobalt_rs_available",
            "cobalt_org_cobalt_rs_memory_add",
            "cobalt_org_cobalt_rs_memory_search",
        ],
    }


__all__ = [
    "is_cobalt_org_cobalt_rs_available",
    "cobalt_org_cobalt_rs_memory_add",
    "cobalt_org_cobalt_rs_memory_search",
    "cobalt_org_cobalt_rs_get_info",
]

if _COBALT_ORG_COBALT_RS_AVAILABLE:
    _logger.info("cobalt-org/cobalt.rs adapter configured")
else:
    _logger.debug("cobalt-org/cobalt.rs adapter not configured")
