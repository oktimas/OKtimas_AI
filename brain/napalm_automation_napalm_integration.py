"""napalm-automation/napalm integration for OKTIMAS.

napalm-automation/napalm (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/napalm-automation/napalm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NAPALM_AUTOMATION_NAPALM_URL',)
_NAPALM_AUTOMATION_NAPALM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NAPALM_AUTOMATION_NAPALM_ENDPOINT = _val
        break
_NAPALM_AUTOMATION_NAPALM_AVAILABLE = bool(_NAPALM_AUTOMATION_NAPALM_ENDPOINT)
_NAPALM_AUTOMATION_NAPALM_IMPORT_ERROR = None if _NAPALM_AUTOMATION_NAPALM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the napalm-automation/napalm adapter"
)


_logger = logging.getLogger("oktimas.napalm_automation_napalm")


def is_napalm_automation_napalm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NAPALM_AUTOMATION_NAPALM_AVAILABLE


def napalm_automation_napalm_memory_add(text: str, namespace: str = "napalm_automation_napalm") -> str:
    """Store a note in the OKTIMAS memory layer under the napalm-automation/napalm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def napalm_automation_napalm_memory_search(query: str, namespace: str = "napalm_automation_napalm", k: int = 3) -> list:
    """Search OKTIMAS memory for napalm-automation/napalm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def napalm_automation_napalm_get_info() -> dict:
    """Return napalm-automation/napalm integration info for discovery/registry."""
    return {
        "name": "napalm-automation/napalm",
        "repo": "https://github.com/napalm-automation/napalm",
        "license": "unverified",
        "kind": "adapter",
        "available": _NAPALM_AUTOMATION_NAPALM_AVAILABLE,
        "load_error": _NAPALM_AUTOMATION_NAPALM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_napalm_automation_napalm_available",
            "napalm_automation_napalm_memory_add",
            "napalm_automation_napalm_memory_search",
        ],
    }


__all__ = [
    "is_napalm_automation_napalm_available",
    "napalm_automation_napalm_memory_add",
    "napalm_automation_napalm_memory_search",
    "napalm_automation_napalm_get_info",
]

if _NAPALM_AUTOMATION_NAPALM_AVAILABLE:
    _logger.info("napalm-automation/napalm adapter configured")
else:
    _logger.debug("napalm-automation/napalm adapter not configured")
