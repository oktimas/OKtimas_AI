"""splunk/attack_range integration for OKTIMAS.

splunk/attack_range (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/splunk/attack_range

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SPLUNK_ATTACK_RANGE_URL',)
_SPLUNK_ATTACK_RANGE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SPLUNK_ATTACK_RANGE_ENDPOINT = _val
        break
_SPLUNK_ATTACK_RANGE_AVAILABLE = bool(_SPLUNK_ATTACK_RANGE_ENDPOINT)
_SPLUNK_ATTACK_RANGE_IMPORT_ERROR = None if _SPLUNK_ATTACK_RANGE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the splunk/attack_range adapter"
)


_logger = logging.getLogger("oktimas.splunk_attack_range")


def is_splunk_attack_range_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SPLUNK_ATTACK_RANGE_AVAILABLE


def splunk_attack_range_memory_add(text: str, namespace: str = "splunk_attack_range") -> str:
    """Store a note in the OKTIMAS memory layer under the splunk/attack_range namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def splunk_attack_range_memory_search(query: str, namespace: str = "splunk_attack_range", k: int = 3) -> list:
    """Search OKTIMAS memory for splunk/attack_range notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def splunk_attack_range_get_info() -> dict:
    """Return splunk/attack_range integration info for discovery/registry."""
    return {
        "name": "splunk/attack_range",
        "repo": "https://github.com/splunk/attack_range",
        "license": "unverified",
        "kind": "adapter",
        "available": _SPLUNK_ATTACK_RANGE_AVAILABLE,
        "load_error": _SPLUNK_ATTACK_RANGE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_splunk_attack_range_available",
            "splunk_attack_range_memory_add",
            "splunk_attack_range_memory_search",
        ],
    }


__all__ = [
    "is_splunk_attack_range_available",
    "splunk_attack_range_memory_add",
    "splunk_attack_range_memory_search",
    "splunk_attack_range_get_info",
]

if _SPLUNK_ATTACK_RANGE_AVAILABLE:
    _logger.info("splunk/attack_range adapter configured")
else:
    _logger.debug("splunk/attack_range adapter not configured")
