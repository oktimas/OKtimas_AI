"""app-store-compliance integration for OKTIMAS.

app-store-compliance (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mjmirza/app-store-compliance

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('APP_STORE_COMPLIANCE_URL',)
_APP_STORE_COMPLIANCE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _APP_STORE_COMPLIANCE_ENDPOINT = _val
        break
_APP_STORE_COMPLIANCE_AVAILABLE = bool(_APP_STORE_COMPLIANCE_ENDPOINT)
_APP_STORE_COMPLIANCE_IMPORT_ERROR = None if _APP_STORE_COMPLIANCE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the app-store-compliance adapter"
)


_logger = logging.getLogger("oktimas.app_store_compliance")


def is_app_store_compliance_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _APP_STORE_COMPLIANCE_AVAILABLE


def app_store_compliance_memory_add(text: str, namespace: str = "app_store_compliance") -> str:
    """Store a note in the OKTIMAS memory layer under the app-store-compliance namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def app_store_compliance_memory_search(query: str, namespace: str = "app_store_compliance", k: int = 3) -> list:
    """Search OKTIMAS memory for app-store-compliance notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def app_store_compliance_get_info() -> dict:
    """Return app-store-compliance integration info for discovery/registry."""
    return {
        "name": "app-store-compliance",
        "repo": "https://github.com/mjmirza/app-store-compliance",
        "license": "unverified",
        "kind": "adapter",
        "available": _APP_STORE_COMPLIANCE_AVAILABLE,
        "load_error": _APP_STORE_COMPLIANCE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_app_store_compliance_available",
            "app_store_compliance_memory_add",
            "app_store_compliance_memory_search",
        ],
    }


__all__ = [
    "is_app_store_compliance_available",
    "app_store_compliance_memory_add",
    "app_store_compliance_memory_search",
    "app_store_compliance_get_info",
]

if _APP_STORE_COMPLIANCE_AVAILABLE:
    _logger.info("app-store-compliance adapter configured")
else:
    _logger.debug("app-store-compliance adapter not configured")
