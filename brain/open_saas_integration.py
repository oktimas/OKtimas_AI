"""wasp-lang/open-saas integration for OKTIMAS.

wasp-lang/open-saas (MIT) [1662] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wasp-lang/open-saas

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_SAAS_URL',)
_OPEN_SAAS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_SAAS_ENDPOINT = _val
        break
_OPEN_SAAS_AVAILABLE = bool(_OPEN_SAAS_ENDPOINT)
_OPEN_SAAS_IMPORT_ERROR = None if _OPEN_SAAS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the wasp-lang/open-saas adapter"
)


_logger = logging.getLogger("oktimas.open_saas")


def is_open_saas_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_SAAS_AVAILABLE


def open_saas_memory_add(text: str, namespace: str = "open_saas") -> str:
    """Store a note in the OKTIMAS memory layer under the wasp-lang/open-saas namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_saas_memory_search(query: str, namespace: str = "open_saas", k: int = 3) -> list:
    """Search OKTIMAS memory for wasp-lang/open-saas notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_saas_get_info() -> dict:
    """Return wasp-lang/open-saas integration info for discovery/registry."""
    return {
        "name": "wasp-lang/open-saas",
        "repo": "https://github.com/wasp-lang/open-saas",
        "license": "MIT",
        "kind": "adapter",
        "available": _OPEN_SAAS_AVAILABLE,
        "load_error": _OPEN_SAAS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_saas_available",
            "open_saas_memory_add",
            "open_saas_memory_search",
        ],
    }


__all__ = [
    "is_open_saas_available",
    "open_saas_memory_add",
    "open_saas_memory_search",
    "open_saas_get_info",
]

if _OPEN_SAAS_AVAILABLE:
    _logger.info("wasp-lang/open-saas adapter configured")
else:
    _logger.debug("wasp-lang/open-saas adapter not configured")
