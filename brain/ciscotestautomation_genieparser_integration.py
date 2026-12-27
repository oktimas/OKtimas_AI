"""CiscoTestAutomation/genieparser integration for OKTIMAS.

CiscoTestAutomation/genieparser (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/CiscoTestAutomation/genieparser

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CISCOTESTAUTOMATION_GENIEPARSER_URL',)
_CISCOTESTAUTOMATION_GENIEPARSER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CISCOTESTAUTOMATION_GENIEPARSER_ENDPOINT = _val
        break
_CISCOTESTAUTOMATION_GENIEPARSER_AVAILABLE = bool(_CISCOTESTAUTOMATION_GENIEPARSER_ENDPOINT)
_CISCOTESTAUTOMATION_GENIEPARSER_IMPORT_ERROR = None if _CISCOTESTAUTOMATION_GENIEPARSER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the CiscoTestAutomation/genieparser adapter"
)


_logger = logging.getLogger("oktimas.ciscotestautomation_genieparser")


def is_ciscotestautomation_genieparser_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CISCOTESTAUTOMATION_GENIEPARSER_AVAILABLE


def ciscotestautomation_genieparser_memory_add(text: str, namespace: str = "ciscotestautomation_genieparser") -> str:
    """Store a note in the OKTIMAS memory layer under the CiscoTestAutomation/genieparser namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ciscotestautomation_genieparser_memory_search(query: str, namespace: str = "ciscotestautomation_genieparser", k: int = 3) -> list:
    """Search OKTIMAS memory for CiscoTestAutomation/genieparser notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ciscotestautomation_genieparser_get_info() -> dict:
    """Return CiscoTestAutomation/genieparser integration info for discovery/registry."""
    return {
        "name": "CiscoTestAutomation/genieparser",
        "repo": "https://github.com/CiscoTestAutomation/genieparser",
        "license": "unverified",
        "kind": "adapter",
        "available": _CISCOTESTAUTOMATION_GENIEPARSER_AVAILABLE,
        "load_error": _CISCOTESTAUTOMATION_GENIEPARSER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ciscotestautomation_genieparser_available",
            "ciscotestautomation_genieparser_memory_add",
            "ciscotestautomation_genieparser_memory_search",
        ],
    }


__all__ = [
    "is_ciscotestautomation_genieparser_available",
    "ciscotestautomation_genieparser_memory_add",
    "ciscotestautomation_genieparser_memory_search",
    "ciscotestautomation_genieparser_get_info",
]

if _CISCOTESTAUTOMATION_GENIEPARSER_AVAILABLE:
    _logger.info("CiscoTestAutomation/genieparser adapter configured")
else:
    _logger.debug("CiscoTestAutomation/genieparser adapter not configured")
