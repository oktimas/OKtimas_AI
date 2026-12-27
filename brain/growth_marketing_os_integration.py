"""growth-marketing-os integration for OKTIMAS.

growth-marketing-os (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/growthack88/growth-marketing-os

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GROWTH_MARKETING_OS_URL',)
_GROWTH_MARKETING_OS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GROWTH_MARKETING_OS_ENDPOINT = _val
        break
_GROWTH_MARKETING_OS_AVAILABLE = bool(_GROWTH_MARKETING_OS_ENDPOINT)
_GROWTH_MARKETING_OS_IMPORT_ERROR = None if _GROWTH_MARKETING_OS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the growth-marketing-os adapter"
)


_logger = logging.getLogger("oktimas.growth_marketing_os")


def is_growth_marketing_os_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GROWTH_MARKETING_OS_AVAILABLE


def growth_marketing_os_memory_add(text: str, namespace: str = "growth_marketing_os") -> str:
    """Store a note in the OKTIMAS memory layer under the growth-marketing-os namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def growth_marketing_os_memory_search(query: str, namespace: str = "growth_marketing_os", k: int = 3) -> list:
    """Search OKTIMAS memory for growth-marketing-os notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def growth_marketing_os_get_info() -> dict:
    """Return growth-marketing-os integration info for discovery/registry."""
    return {
        "name": "growth-marketing-os",
        "repo": "https://github.com/growthack88/growth-marketing-os",
        "license": "unverified",
        "kind": "adapter",
        "available": _GROWTH_MARKETING_OS_AVAILABLE,
        "load_error": _GROWTH_MARKETING_OS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_growth_marketing_os_available",
            "growth_marketing_os_memory_add",
            "growth_marketing_os_memory_search",
        ],
    }


__all__ = [
    "is_growth_marketing_os_available",
    "growth_marketing_os_memory_add",
    "growth_marketing_os_memory_search",
    "growth_marketing_os_get_info",
]

if _GROWTH_MARKETING_OS_AVAILABLE:
    _logger.info("growth-marketing-os adapter configured")
else:
    _logger.debug("growth-marketing-os adapter not configured")
