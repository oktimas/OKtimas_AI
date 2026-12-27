"""EnableSecurity/sipvicious integration for OKTIMAS.

EnableSecurity/sipvicious (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/EnableSecurity/sipvicious

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ENABLESECURITY_SIPVICIOUS_URL',)
_ENABLESECURITY_SIPVICIOUS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ENABLESECURITY_SIPVICIOUS_ENDPOINT = _val
        break
_ENABLESECURITY_SIPVICIOUS_AVAILABLE = bool(_ENABLESECURITY_SIPVICIOUS_ENDPOINT)
_ENABLESECURITY_SIPVICIOUS_IMPORT_ERROR = None if _ENABLESECURITY_SIPVICIOUS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the EnableSecurity/sipvicious adapter"
)


_logger = logging.getLogger("oktimas.enablesecurity_sipvicious")


def is_enablesecurity_sipvicious_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ENABLESECURITY_SIPVICIOUS_AVAILABLE


def enablesecurity_sipvicious_memory_add(text: str, namespace: str = "enablesecurity_sipvicious") -> str:
    """Store a note in the OKTIMAS memory layer under the EnableSecurity/sipvicious namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def enablesecurity_sipvicious_memory_search(query: str, namespace: str = "enablesecurity_sipvicious", k: int = 3) -> list:
    """Search OKTIMAS memory for EnableSecurity/sipvicious notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def enablesecurity_sipvicious_get_info() -> dict:
    """Return EnableSecurity/sipvicious integration info for discovery/registry."""
    return {
        "name": "EnableSecurity/sipvicious",
        "repo": "https://github.com/EnableSecurity/sipvicious",
        "license": "unverified",
        "kind": "adapter",
        "available": _ENABLESECURITY_SIPVICIOUS_AVAILABLE,
        "load_error": _ENABLESECURITY_SIPVICIOUS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_enablesecurity_sipvicious_available",
            "enablesecurity_sipvicious_memory_add",
            "enablesecurity_sipvicious_memory_search",
        ],
    }


__all__ = [
    "is_enablesecurity_sipvicious_available",
    "enablesecurity_sipvicious_memory_add",
    "enablesecurity_sipvicious_memory_search",
    "enablesecurity_sipvicious_get_info",
]

if _ENABLESECURITY_SIPVICIOUS_AVAILABLE:
    _logger.info("EnableSecurity/sipvicious adapter configured")
else:
    _logger.debug("EnableSecurity/sipvicious adapter not configured")
