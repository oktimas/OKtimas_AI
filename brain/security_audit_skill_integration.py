"""security-audit-skill integration for OKTIMAS.

security-audit-skill (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cloudflare/security-audit-skill

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SECURITY_AUDIT_SKILL_URL',)
_SECURITY_AUDIT_SKILL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SECURITY_AUDIT_SKILL_ENDPOINT = _val
        break
_SECURITY_AUDIT_SKILL_AVAILABLE = bool(_SECURITY_AUDIT_SKILL_ENDPOINT)
_SECURITY_AUDIT_SKILL_IMPORT_ERROR = None if _SECURITY_AUDIT_SKILL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the security-audit-skill adapter"
)


_logger = logging.getLogger("oktimas.security_audit_skill")


def is_security_audit_skill_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SECURITY_AUDIT_SKILL_AVAILABLE


def security_audit_skill_memory_add(text: str, namespace: str = "security_audit_skill") -> str:
    """Store a note in the OKTIMAS memory layer under the security-audit-skill namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def security_audit_skill_memory_search(query: str, namespace: str = "security_audit_skill", k: int = 3) -> list:
    """Search OKTIMAS memory for security-audit-skill notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def security_audit_skill_get_info() -> dict:
    """Return security-audit-skill integration info for discovery/registry."""
    return {
        "name": "security-audit-skill",
        "repo": "https://github.com/cloudflare/security-audit-skill",
        "license": "unverified",
        "kind": "adapter",
        "available": _SECURITY_AUDIT_SKILL_AVAILABLE,
        "load_error": _SECURITY_AUDIT_SKILL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_security_audit_skill_available",
            "security_audit_skill_memory_add",
            "security_audit_skill_memory_search",
        ],
    }


__all__ = [
    "is_security_audit_skill_available",
    "security_audit_skill_memory_add",
    "security_audit_skill_memory_search",
    "security_audit_skill_get_info",
]

if _SECURITY_AUDIT_SKILL_AVAILABLE:
    _logger.info("security-audit-skill adapter configured")
else:
    _logger.debug("security-audit-skill adapter not configured")
