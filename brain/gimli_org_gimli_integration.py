"""gimli-org/gimli integration for OKTIMAS.

gimli-org/gimli (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/gimli-org/gimli

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GIMLI_ORG_GIMLI_URL',)
_GIMLI_ORG_GIMLI_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GIMLI_ORG_GIMLI_ENDPOINT = _val
        break
_GIMLI_ORG_GIMLI_AVAILABLE = bool(_GIMLI_ORG_GIMLI_ENDPOINT)
_GIMLI_ORG_GIMLI_IMPORT_ERROR = None if _GIMLI_ORG_GIMLI_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gimli-org/gimli adapter"
)


_logger = logging.getLogger("oktimas.gimli_org_gimli")


def is_gimli_org_gimli_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GIMLI_ORG_GIMLI_AVAILABLE


def gimli_org_gimli_memory_add(text: str, namespace: str = "gimli_org_gimli") -> str:
    """Store a note in the OKTIMAS memory layer under the gimli-org/gimli namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gimli_org_gimli_memory_search(query: str, namespace: str = "gimli_org_gimli", k: int = 3) -> list:
    """Search OKTIMAS memory for gimli-org/gimli notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gimli_org_gimli_get_info() -> dict:
    """Return gimli-org/gimli integration info for discovery/registry."""
    return {
        "name": "gimli-org/gimli",
        "repo": "https://github.com/gimli-org/gimli",
        "license": "unverified",
        "kind": "adapter",
        "available": _GIMLI_ORG_GIMLI_AVAILABLE,
        "load_error": _GIMLI_ORG_GIMLI_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gimli_org_gimli_available",
            "gimli_org_gimli_memory_add",
            "gimli_org_gimli_memory_search",
        ],
    }


__all__ = [
    "is_gimli_org_gimli_available",
    "gimli_org_gimli_memory_add",
    "gimli_org_gimli_memory_search",
    "gimli_org_gimli_get_info",
]

if _GIMLI_ORG_GIMLI_AVAILABLE:
    _logger.info("gimli-org/gimli adapter configured")
else:
    _logger.debug("gimli-org/gimli adapter not configured")
