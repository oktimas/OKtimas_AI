"""agentkits-marketing integration for OKTIMAS.

agentkits-marketing (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aitytech/agentkits-marketing

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENTKITS_MARKETING_URL',)
_AGENTKITS_MARKETING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENTKITS_MARKETING_ENDPOINT = _val
        break
_AGENTKITS_MARKETING_AVAILABLE = bool(_AGENTKITS_MARKETING_ENDPOINT)
_AGENTKITS_MARKETING_IMPORT_ERROR = None if _AGENTKITS_MARKETING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agentkits-marketing adapter"
)


_logger = logging.getLogger("oktimas.agentkits_marketing")


def is_agentkits_marketing_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENTKITS_MARKETING_AVAILABLE


def agentkits_marketing_memory_add(text: str, namespace: str = "agentkits_marketing") -> str:
    """Store a note in the OKTIMAS memory layer under the agentkits-marketing namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agentkits_marketing_memory_search(query: str, namespace: str = "agentkits_marketing", k: int = 3) -> list:
    """Search OKTIMAS memory for agentkits-marketing notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agentkits_marketing_get_info() -> dict:
    """Return agentkits-marketing integration info for discovery/registry."""
    return {
        "name": "agentkits-marketing",
        "repo": "https://github.com/aitytech/agentkits-marketing",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENTKITS_MARKETING_AVAILABLE,
        "load_error": _AGENTKITS_MARKETING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agentkits_marketing_available",
            "agentkits_marketing_memory_add",
            "agentkits_marketing_memory_search",
        ],
    }


__all__ = [
    "is_agentkits_marketing_available",
    "agentkits_marketing_memory_add",
    "agentkits_marketing_memory_search",
    "agentkits_marketing_get_info",
]

if _AGENTKITS_MARKETING_AVAILABLE:
    _logger.info("agentkits-marketing adapter configured")
else:
    _logger.debug("agentkits-marketing adapter not configured")
