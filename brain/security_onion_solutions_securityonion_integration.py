"""Security-Onion-Solutions/securityonion integration for OKTIMAS.

Security-Onion-Solutions/securityonion (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Security-Onion-Solutions/securityonion

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SECURITY_ONION_SOLUTIONS_SECURITYONION_URL',)
_SECURITY_ONION_SOLUTIONS_SECURITYONION_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SECURITY_ONION_SOLUTIONS_SECURITYONION_ENDPOINT = _val
        break
_SECURITY_ONION_SOLUTIONS_SECURITYONION_AVAILABLE = bool(_SECURITY_ONION_SOLUTIONS_SECURITYONION_ENDPOINT)
_SECURITY_ONION_SOLUTIONS_SECURITYONION_IMPORT_ERROR = None if _SECURITY_ONION_SOLUTIONS_SECURITYONION_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Security-Onion-Solutions/securityonion adapter"
)


_logger = logging.getLogger("oktimas.security_onion_solutions_securityonion")


def is_security_onion_solutions_securityonion_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SECURITY_ONION_SOLUTIONS_SECURITYONION_AVAILABLE


def security_onion_solutions_securityonion_memory_add(text: str, namespace: str = "security_onion_solutions_securityonion") -> str:
    """Store a note in the OKTIMAS memory layer under the Security-Onion-Solutions/securityonion namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def security_onion_solutions_securityonion_memory_search(query: str, namespace: str = "security_onion_solutions_securityonion", k: int = 3) -> list:
    """Search OKTIMAS memory for Security-Onion-Solutions/securityonion notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def security_onion_solutions_securityonion_get_info() -> dict:
    """Return Security-Onion-Solutions/securityonion integration info for discovery/registry."""
    return {
        "name": "Security-Onion-Solutions/securityonion",
        "repo": "https://github.com/Security-Onion-Solutions/securityonion",
        "license": "unverified",
        "kind": "adapter",
        "available": _SECURITY_ONION_SOLUTIONS_SECURITYONION_AVAILABLE,
        "load_error": _SECURITY_ONION_SOLUTIONS_SECURITYONION_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_security_onion_solutions_securityonion_available",
            "security_onion_solutions_securityonion_memory_add",
            "security_onion_solutions_securityonion_memory_search",
        ],
    }


__all__ = [
    "is_security_onion_solutions_securityonion_available",
    "security_onion_solutions_securityonion_memory_add",
    "security_onion_solutions_securityonion_memory_search",
    "security_onion_solutions_securityonion_get_info",
]

if _SECURITY_ONION_SOLUTIONS_SECURITYONION_AVAILABLE:
    _logger.info("Security-Onion-Solutions/securityonion adapter configured")
else:
    _logger.debug("Security-Onion-Solutions/securityonion adapter not configured")
