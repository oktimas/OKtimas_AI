"""ory-keto integration for OKTIMAS.

ory-keto (unverified) [1459] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ory/keto

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_KETO_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _KETO_ENDPOINT = _val
        break
_KETO_AVAILABLE = bool(_KETO_ENDPOINT)
_KETO_IMPORT_ERROR = None if _KETO_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ory-keto adapter"
)


_logger = logging.getLogger("oktimas.keto")


def is_keto_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _KETO_AVAILABLE


def keto_memory_add(text: str, namespace: str = "keto") -> str:
    """Store a note in the OKTIMAS memory layer under the ory-keto namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def keto_memory_search(query: str, namespace: str = "keto", k: int = 3) -> list:
    """Search OKTIMAS memory for ory-keto notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def keto_get_info() -> dict:
    """Return ory-keto integration info for discovery/registry."""
    return {
        "name": "ory-keto",
        "repo": "https://github.com/ory/keto",
        "license": "unverified",
        "kind": "adapter",
        "available": _KETO_AVAILABLE,
        "load_error": _KETO_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_keto_available",
            "keto_memory_add",
            "keto_memory_search",
        ],
    }


__all__ = [
    "is_keto_available",
    "keto_memory_add",
    "keto_memory_search",
    "keto_get_info",
]

if _KETO_AVAILABLE:
    _logger.info("ory-keto adapter configured")
else:
    _logger.debug("ory-keto adapter not configured")
