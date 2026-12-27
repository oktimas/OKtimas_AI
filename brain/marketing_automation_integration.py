"""topics/marketing-automation integration for OKTIMAS.

topics/marketing-automation (unverified) [1233] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/topics/marketing-automation

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_MARKETING_AUTOMATION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MARKETING_AUTOMATION_ENDPOINT = _val
        break
_MARKETING_AUTOMATION_AVAILABLE = bool(_MARKETING_AUTOMATION_ENDPOINT)
_MARKETING_AUTOMATION_IMPORT_ERROR = None if _MARKETING_AUTOMATION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the topics/marketing-automation adapter"
)


_logger = logging.getLogger("oktimas.marketing_automation")


def is_marketing_automation_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MARKETING_AUTOMATION_AVAILABLE


def marketing_automation_memory_add(text: str, namespace: str = "marketing_automation") -> str:
    """Store a note in the OKTIMAS memory layer under the topics/marketing-automation namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def marketing_automation_memory_search(query: str, namespace: str = "marketing_automation", k: int = 3) -> list:
    """Search OKTIMAS memory for topics/marketing-automation notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def marketing_automation_get_info() -> dict:
    """Return topics/marketing-automation integration info for discovery/registry."""
    return {
        "name": "topics/marketing-automation",
        "repo": "https://github.com/topics/marketing-automation",
        "license": "unverified",
        "kind": "adapter",
        "available": _MARKETING_AUTOMATION_AVAILABLE,
        "load_error": _MARKETING_AUTOMATION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_marketing_automation_available",
            "marketing_automation_memory_add",
            "marketing_automation_memory_search",
        ],
    }


__all__ = [
    "is_marketing_automation_available",
    "marketing_automation_memory_add",
    "marketing_automation_memory_search",
    "marketing_automation_get_info",
]

if _MARKETING_AUTOMATION_AVAILABLE:
    _logger.info("topics/marketing-automation adapter configured")
else:
    _logger.debug("topics/marketing-automation adapter not configured")
