"""WildlifeInsights/wi-platform integration for OKTIMAS.

WildlifeInsights/wi-platform (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/wildlifeinsights/wi-platform

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('WILDLIFEINSIGHTS_WI_PLATFORM_URL',)
_WILDLIFEINSIGHTS_WI_PLATFORM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _WILDLIFEINSIGHTS_WI_PLATFORM_ENDPOINT = _val
        break
_WILDLIFEINSIGHTS_WI_PLATFORM_AVAILABLE = bool(_WILDLIFEINSIGHTS_WI_PLATFORM_ENDPOINT)
_WILDLIFEINSIGHTS_WI_PLATFORM_IMPORT_ERROR = None if _WILDLIFEINSIGHTS_WI_PLATFORM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the WildlifeInsights/wi-platform adapter"
)


_logger = logging.getLogger("oktimas.wildlifeinsights_wi_platform")


def is_wildlifeinsights_wi_platform_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _WILDLIFEINSIGHTS_WI_PLATFORM_AVAILABLE


def wildlifeinsights_wi_platform_memory_add(text: str, namespace: str = "wildlifeinsights_wi_platform") -> str:
    """Store a note in the OKTIMAS memory layer under the WildlifeInsights/wi-platform namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def wildlifeinsights_wi_platform_memory_search(query: str, namespace: str = "wildlifeinsights_wi_platform", k: int = 3) -> list:
    """Search OKTIMAS memory for WildlifeInsights/wi-platform notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def wildlifeinsights_wi_platform_get_info() -> dict:
    """Return WildlifeInsights/wi-platform integration info for discovery/registry."""
    return {
        "name": "WildlifeInsights/wi-platform",
        "repo": "https://github.com/wildlifeinsights/wi-platform",
        "license": "unverified",
        "kind": "adapter",
        "available": _WILDLIFEINSIGHTS_WI_PLATFORM_AVAILABLE,
        "load_error": _WILDLIFEINSIGHTS_WI_PLATFORM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_wildlifeinsights_wi_platform_available",
            "wildlifeinsights_wi_platform_memory_add",
            "wildlifeinsights_wi_platform_memory_search",
        ],
    }


__all__ = [
    "is_wildlifeinsights_wi_platform_available",
    "wildlifeinsights_wi_platform_memory_add",
    "wildlifeinsights_wi_platform_memory_search",
    "wildlifeinsights_wi_platform_get_info",
]

if _WILDLIFEINSIGHTS_WI_PLATFORM_AVAILABLE:
    _logger.info("WildlifeInsights/wi-platform adapter configured")
else:
    _logger.debug("WildlifeInsights/wi-platform adapter not configured")
