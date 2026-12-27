"""networktocode/ntc-templates integration for OKTIMAS.

networktocode/ntc-templates (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/networktocode/ntc-templates

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('NETWORKTOCODE_NTC_TEMPLATES_URL',)
_NETWORKTOCODE_NTC_TEMPLATES_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _NETWORKTOCODE_NTC_TEMPLATES_ENDPOINT = _val
        break
_NETWORKTOCODE_NTC_TEMPLATES_AVAILABLE = bool(_NETWORKTOCODE_NTC_TEMPLATES_ENDPOINT)
_NETWORKTOCODE_NTC_TEMPLATES_IMPORT_ERROR = None if _NETWORKTOCODE_NTC_TEMPLATES_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the networktocode/ntc-templates adapter"
)


_logger = logging.getLogger("oktimas.networktocode_ntc_templates")


def is_networktocode_ntc_templates_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _NETWORKTOCODE_NTC_TEMPLATES_AVAILABLE


def networktocode_ntc_templates_memory_add(text: str, namespace: str = "networktocode_ntc_templates") -> str:
    """Store a note in the OKTIMAS memory layer under the networktocode/ntc-templates namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def networktocode_ntc_templates_memory_search(query: str, namespace: str = "networktocode_ntc_templates", k: int = 3) -> list:
    """Search OKTIMAS memory for networktocode/ntc-templates notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def networktocode_ntc_templates_get_info() -> dict:
    """Return networktocode/ntc-templates integration info for discovery/registry."""
    return {
        "name": "networktocode/ntc-templates",
        "repo": "https://github.com/networktocode/ntc-templates",
        "license": "unverified",
        "kind": "adapter",
        "available": _NETWORKTOCODE_NTC_TEMPLATES_AVAILABLE,
        "load_error": _NETWORKTOCODE_NTC_TEMPLATES_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_networktocode_ntc_templates_available",
            "networktocode_ntc_templates_memory_add",
            "networktocode_ntc_templates_memory_search",
        ],
    }


__all__ = [
    "is_networktocode_ntc_templates_available",
    "networktocode_ntc_templates_memory_add",
    "networktocode_ntc_templates_memory_search",
    "networktocode_ntc_templates_get_info",
]

if _NETWORKTOCODE_NTC_TEMPLATES_AVAILABLE:
    _logger.info("networktocode/ntc-templates adapter configured")
else:
    _logger.debug("networktocode/ntc-templates adapter not configured")
