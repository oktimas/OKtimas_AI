"""OWASP ZAP integration for OKTIMAS.

OWASP ZAP (unverified) [425] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zaproxy/zaproxy

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_ZAPROXY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ZAPROXY_ENDPOINT = _val
        break
_ZAPROXY_AVAILABLE = bool(_ZAPROXY_ENDPOINT)
_ZAPROXY_IMPORT_ERROR = None if _ZAPROXY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OWASP ZAP adapter"
)


_logger = logging.getLogger("oktimas.zaproxy")


def is_zaproxy_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ZAPROXY_AVAILABLE


def zaproxy_memory_add(text: str, namespace: str = "zaproxy") -> str:
    """Store a note in the OKTIMAS memory layer under the OWASP ZAP namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def zaproxy_memory_search(query: str, namespace: str = "zaproxy", k: int = 3) -> list:
    """Search OKTIMAS memory for OWASP ZAP notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def zaproxy_get_info() -> dict:
    """Return OWASP ZAP integration info for discovery/registry."""
    return {
        "name": "OWASP ZAP",
        "repo": "https://github.com/zaproxy/zaproxy",
        "license": "unverified",
        "kind": "adapter",
        "available": _ZAPROXY_AVAILABLE,
        "load_error": _ZAPROXY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_zaproxy_available",
            "zaproxy_memory_add",
            "zaproxy_memory_search",
        ],
    }


__all__ = [
    "is_zaproxy_available",
    "zaproxy_memory_add",
    "zaproxy_memory_search",
    "zaproxy_get_info",
]

if _ZAPROXY_AVAILABLE:
    _logger.info("OWASP ZAP adapter configured")
else:
    _logger.debug("OWASP ZAP adapter not configured")
