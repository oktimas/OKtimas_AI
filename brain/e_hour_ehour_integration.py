"""e-hour/ehour integration for OKTIMAS.

e-hour/ehour (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/e-hour/ehour

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('E_HOUR_EHOUR_URL',)
_E_HOUR_EHOUR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _E_HOUR_EHOUR_ENDPOINT = _val
        break
_E_HOUR_EHOUR_AVAILABLE = bool(_E_HOUR_EHOUR_ENDPOINT)
_E_HOUR_EHOUR_IMPORT_ERROR = None if _E_HOUR_EHOUR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the e-hour/ehour adapter"
)


_logger = logging.getLogger("oktimas.e_hour_ehour")


def is_e_hour_ehour_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _E_HOUR_EHOUR_AVAILABLE


def e_hour_ehour_memory_add(text: str, namespace: str = "e_hour_ehour") -> str:
    """Store a note in the OKTIMAS memory layer under the e-hour/ehour namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def e_hour_ehour_memory_search(query: str, namespace: str = "e_hour_ehour", k: int = 3) -> list:
    """Search OKTIMAS memory for e-hour/ehour notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def e_hour_ehour_get_info() -> dict:
    """Return e-hour/ehour integration info for discovery/registry."""
    return {
        "name": "e-hour/ehour",
        "repo": "https://github.com/e-hour/ehour",
        "license": "unverified",
        "kind": "adapter",
        "available": _E_HOUR_EHOUR_AVAILABLE,
        "load_error": _E_HOUR_EHOUR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_e_hour_ehour_available",
            "e_hour_ehour_memory_add",
            "e_hour_ehour_memory_search",
        ],
    }


__all__ = [
    "is_e_hour_ehour_available",
    "e_hour_ehour_memory_add",
    "e_hour_ehour_memory_search",
    "e_hour_ehour_get_info",
]

if _E_HOUR_EHOUR_AVAILABLE:
    _logger.info("e-hour/ehour adapter configured")
else:
    _logger.debug("e-hour/ehour adapter not configured")
