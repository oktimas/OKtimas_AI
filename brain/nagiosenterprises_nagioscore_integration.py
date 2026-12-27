"""NagiosEnterprises/nagioscore integration for OKTIMAS.

NagiosEnterprises/nagioscore (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/NagiosEnterprises/nagioscore

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NAGIOSENTERPRISES_NAGIOSCORE_URL',)
_NAGIOSENTERPRISES_NAGIOSCORE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NAGIOSENTERPRISES_NAGIOSCORE_ENDPOINT = _val
        break
_NAGIOSENTERPRISES_NAGIOSCORE_AVAILABLE = bool(_NAGIOSENTERPRISES_NAGIOSCORE_ENDPOINT)
_NAGIOSENTERPRISES_NAGIOSCORE_IMPORT_ERROR = None if _NAGIOSENTERPRISES_NAGIOSCORE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the NagiosEnterprises/nagioscore adapter"
)


_logger = logging.getLogger("oktimas.nagiosenterprises_nagioscore")


def is_nagiosenterprises_nagioscore_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NAGIOSENTERPRISES_NAGIOSCORE_AVAILABLE


def nagiosenterprises_nagioscore_memory_add(text: str, namespace: str = "nagiosenterprises_nagioscore") -> str:
    """Store a note in the OKTIMAS memory layer under the NagiosEnterprises/nagioscore namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def nagiosenterprises_nagioscore_memory_search(query: str, namespace: str = "nagiosenterprises_nagioscore", k: int = 3) -> list:
    """Search OKTIMAS memory for NagiosEnterprises/nagioscore notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def nagiosenterprises_nagioscore_get_info() -> dict:
    """Return NagiosEnterprises/nagioscore integration info for discovery/registry."""
    return {
        "name": "NagiosEnterprises/nagioscore",
        "repo": "https://github.com/NagiosEnterprises/nagioscore",
        "license": "unverified",
        "kind": "adapter",
        "available": _NAGIOSENTERPRISES_NAGIOSCORE_AVAILABLE,
        "load_error": _NAGIOSENTERPRISES_NAGIOSCORE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_nagiosenterprises_nagioscore_available",
            "nagiosenterprises_nagioscore_memory_add",
            "nagiosenterprises_nagioscore_memory_search",
        ],
    }


__all__ = [
    "is_nagiosenterprises_nagioscore_available",
    "nagiosenterprises_nagioscore_memory_add",
    "nagiosenterprises_nagioscore_memory_search",
    "nagiosenterprises_nagioscore_get_info",
]

if _NAGIOSENTERPRISES_NAGIOSCORE_AVAILABLE:
    _logger.info("NagiosEnterprises/nagioscore adapter configured")
else:
    _logger.debug("NagiosEnterprises/nagioscore adapter not configured")
