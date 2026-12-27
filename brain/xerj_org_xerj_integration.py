"""xerj integration for OKTIMAS.

xerj (license Apache-2.0) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/xerj-org/xerj

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('XERJ_ORG_XERJ_URL',)
_XERJ_ORG_XERJ_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _XERJ_ORG_XERJ_ENDPOINT = _val
        break
_XERJ_ORG_XERJ_AVAILABLE = bool(_XERJ_ORG_XERJ_ENDPOINT)
_XERJ_ORG_XERJ_IMPORT_ERROR = None if _XERJ_ORG_XERJ_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the xerj adapter"
)


_logger = logging.getLogger("oktimas.xerj_org_xerj")


def is_xerj_org_xerj_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _XERJ_ORG_XERJ_AVAILABLE


def xerj_org_xerj_memory_add(text: str, namespace: str = "xerj_org_xerj") -> str:
    """Store a note in the OKTIMAS memory layer under the xerj namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def xerj_org_xerj_memory_search(query: str, namespace: str = "xerj_org_xerj", k: int = 3) -> list:
    """Search OKTIMAS memory for xerj notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def xerj_org_xerj_get_info() -> dict:
    """Return xerj integration info for discovery/registry."""
    return {
        "name": "xerj",
        "repo": "https://github.com/xerj-org/xerj",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _XERJ_ORG_XERJ_AVAILABLE,
        "load_error": _XERJ_ORG_XERJ_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_xerj_org_xerj_available",
            "xerj_org_xerj_memory_add",
            "xerj_org_xerj_memory_search",
        ],
    }


__all__ = [
    "is_xerj_org_xerj_available",
    "xerj_org_xerj_memory_add",
    "xerj_org_xerj_memory_search",
    "xerj_org_xerj_get_info",
]

if _XERJ_ORG_XERJ_AVAILABLE:
    _logger.info("xerj adapter configured")
else:
    _logger.debug("xerj adapter not configured")
