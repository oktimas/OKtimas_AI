"""NLWeb integration for OKTIMAS.

NLWeb (unverified) [228] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/nlweb-ai/NLWeb

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NLWEB_URL',)
_NLWEB_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NLWEB_ENDPOINT = _val
        break
_NLWEB_AVAILABLE = bool(_NLWEB_ENDPOINT)
_NLWEB_IMPORT_ERROR = None if _NLWEB_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NLWeb adapter"
)


_logger = logging.getLogger("oktimas.nlweb")


def is_nlweb_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NLWEB_AVAILABLE


def nlweb_memory_add(text: str, namespace: str = "nlweb") -> str:
    """Store a note in the OKTIMAS memory layer under the NLWeb namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nlweb_memory_search(query: str, namespace: str = "nlweb", k: int = 3) -> list:
    """Search OKTIMAS memory for NLWeb notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nlweb_get_info() -> dict:
    """Return NLWeb integration info for discovery/registry."""
    return {
        "name": "NLWeb",
        "repo": "https://github.com/nlweb-ai/NLWeb",
        "license": "unverified",
        "kind": "adapter",
        "available": _NLWEB_AVAILABLE,
        "load_error": _NLWEB_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nlweb_available",
            "nlweb_memory_add",
            "nlweb_memory_search",
        ],
    }


__all__ = [
    "is_nlweb_available",
    "nlweb_memory_add",
    "nlweb_memory_search",
    "nlweb_get_info",
]

if _NLWEB_AVAILABLE:
    _logger.info("NLWeb adapter configured")
else:
    _logger.debug("NLWeb adapter not configured")
