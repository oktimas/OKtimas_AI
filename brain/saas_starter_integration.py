"""nextjs/saas-starter integration for OKTIMAS.

nextjs/saas-starter (MIT) [1661] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nextjs/saas-starter

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SAAS_STARTER_URL',)
_SAAS_STARTER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SAAS_STARTER_ENDPOINT = _val
        break
_SAAS_STARTER_AVAILABLE = bool(_SAAS_STARTER_ENDPOINT)
_SAAS_STARTER_IMPORT_ERROR = None if _SAAS_STARTER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the nextjs/saas-starter adapter"
)


_logger = logging.getLogger("oktimas.saas_starter")


def is_saas_starter_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SAAS_STARTER_AVAILABLE


def saas_starter_memory_add(text: str, namespace: str = "saas_starter") -> str:
    """Store a note in the OKTIMAS memory layer under the nextjs/saas-starter namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def saas_starter_memory_search(query: str, namespace: str = "saas_starter", k: int = 3) -> list:
    """Search OKTIMAS memory for nextjs/saas-starter notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def saas_starter_get_info() -> dict:
    """Return nextjs/saas-starter integration info for discovery/registry."""
    return {
        "name": "nextjs/saas-starter",
        "repo": "https://github.com/nextjs/saas-starter",
        "license": "MIT",
        "kind": "adapter",
        "available": _SAAS_STARTER_AVAILABLE,
        "load_error": _SAAS_STARTER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_saas_starter_available",
            "saas_starter_memory_add",
            "saas_starter_memory_search",
        ],
    }


__all__ = [
    "is_saas_starter_available",
    "saas_starter_memory_add",
    "saas_starter_memory_search",
    "saas_starter_get_info",
]

if _SAAS_STARTER_AVAILABLE:
    _logger.info("nextjs/saas-starter adapter configured")
else:
    _logger.debug("nextjs/saas-starter adapter not configured")
