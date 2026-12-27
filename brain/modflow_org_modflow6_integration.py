"""MODFLOW-ORG/modflow6 integration for OKTIMAS.

MODFLOW-ORG/modflow6 (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/MODFLOW-ORG/modflow6

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MODFLOW_ORG_MODFLOW6_URL',)
_MODFLOW_ORG_MODFLOW6_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MODFLOW_ORG_MODFLOW6_ENDPOINT = _val
        break
_MODFLOW_ORG_MODFLOW6_AVAILABLE = bool(_MODFLOW_ORG_MODFLOW6_ENDPOINT)
_MODFLOW_ORG_MODFLOW6_IMPORT_ERROR = None if _MODFLOW_ORG_MODFLOW6_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the MODFLOW-ORG/modflow6 adapter"
)


_logger = logging.getLogger("oktimas.modflow_org_modflow6")


def is_modflow_org_modflow6_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MODFLOW_ORG_MODFLOW6_AVAILABLE


def modflow_org_modflow6_memory_add(text: str, namespace: str = "modflow_org_modflow6") -> str:
    """Store a note in the OKTIMAS memory layer under the MODFLOW-ORG/modflow6 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def modflow_org_modflow6_memory_search(query: str, namespace: str = "modflow_org_modflow6", k: int = 3) -> list:
    """Search OKTIMAS memory for MODFLOW-ORG/modflow6 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def modflow_org_modflow6_get_info() -> dict:
    """Return MODFLOW-ORG/modflow6 integration info for discovery/registry."""
    return {
        "name": "MODFLOW-ORG/modflow6",
        "repo": "https://github.com/MODFLOW-ORG/modflow6",
        "license": "unverified",
        "kind": "adapter",
        "available": _MODFLOW_ORG_MODFLOW6_AVAILABLE,
        "load_error": _MODFLOW_ORG_MODFLOW6_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_modflow_org_modflow6_available",
            "modflow_org_modflow6_memory_add",
            "modflow_org_modflow6_memory_search",
        ],
    }


__all__ = [
    "is_modflow_org_modflow6_available",
    "modflow_org_modflow6_memory_add",
    "modflow_org_modflow6_memory_search",
    "modflow_org_modflow6_get_info",
]

if _MODFLOW_ORG_MODFLOW6_AVAILABLE:
    _logger.info("MODFLOW-ORG/modflow6 adapter configured")
else:
    _logger.debug("MODFLOW-ORG/modflow6 adapter not configured")
