"""OpenBB integration for OKTIMAS.

OpenBB (license NOASSERTION) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openbq-org/openbb

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENBQ_ORG_OPENBB_URL',)
_OPENBQ_ORG_OPENBB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENBQ_ORG_OPENBB_ENDPOINT = _val
        break
_OPENBQ_ORG_OPENBB_AVAILABLE = bool(_OPENBQ_ORG_OPENBB_ENDPOINT)
_OPENBQ_ORG_OPENBB_IMPORT_ERROR = None if _OPENBQ_ORG_OPENBB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenBB adapter"
)


_logger = logging.getLogger("oktimas.openbq_org_openbb")


def is_openbq_org_openbb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENBQ_ORG_OPENBB_AVAILABLE


def openbq_org_openbb_memory_add(text: str, namespace: str = "openbq_org_openbb") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenBB namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openbq_org_openbb_memory_search(query: str, namespace: str = "openbq_org_openbb", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenBB notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openbq_org_openbb_get_info() -> dict:
    """Return OpenBB integration info for discovery/registry."""
    return {
        "name": "OpenBB",
        "repo": "https://github.com/openbq-org/openbb",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _OPENBQ_ORG_OPENBB_AVAILABLE,
        "load_error": _OPENBQ_ORG_OPENBB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openbq_org_openbb_available",
            "openbq_org_openbb_memory_add",
            "openbq_org_openbb_memory_search",
        ],
    }


__all__ = [
    "is_openbq_org_openbb_available",
    "openbq_org_openbb_memory_add",
    "openbq_org_openbb_memory_search",
    "openbq_org_openbb_get_info",
]

if _OPENBQ_ORG_OPENBB_AVAILABLE:
    _logger.info("OpenBB adapter configured")
else:
    _logger.debug("OpenBB adapter not configured")
