"""trustedsec/social-engineer-toolkit integration for OKTIMAS.

trustedsec/social-engineer-toolkit (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/trustedsec/social-engineer-toolkit

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TRUSTEDSEC_SOCIAL_ENGINEER_TOOLKIT_URL',)
_TRUSTEDSEC_SOCIAL_ENGINEER_TOOLKIT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TRUSTEDSEC_SOCIAL_ENGINEER_TOOLKIT_ENDPOINT = _val
        break
_TRUSTEDSEC_SOCIAL_ENGINEER_TOOLKIT_AVAILABLE = bool(_TRUSTEDSEC_SOCIAL_ENGINEER_TOOLKIT_ENDPOINT)
_TRUSTEDSEC_SOCIAL_ENGINEER_TOOLKIT_IMPORT_ERROR = None if _TRUSTEDSEC_SOCIAL_ENGINEER_TOOLKIT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the trustedsec/social-engineer-toolkit adapter"
)


_logger = logging.getLogger("oktimas.trustedsec_social_engineer_toolkit")


def is_trustedsec_social_engineer_toolkit_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TRUSTEDSEC_SOCIAL_ENGINEER_TOOLKIT_AVAILABLE


def trustedsec_social_engineer_toolkit_memory_add(text: str, namespace: str = "trustedsec_social_engineer_toolkit") -> str:
    """Store a note in the OKTIMAS memory layer under the trustedsec/social-engineer-toolkit namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def trustedsec_social_engineer_toolkit_memory_search(query: str, namespace: str = "trustedsec_social_engineer_toolkit", k: int = 3) -> list:
    """Search OKTIMAS memory for trustedsec/social-engineer-toolkit notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def trustedsec_social_engineer_toolkit_get_info() -> dict:
    """Return trustedsec/social-engineer-toolkit integration info for discovery/registry."""
    return {
        "name": "trustedsec/social-engineer-toolkit",
        "repo": "https://github.com/trustedsec/social-engineer-toolkit",
        "license": "unverified",
        "kind": "adapter",
        "available": _TRUSTEDSEC_SOCIAL_ENGINEER_TOOLKIT_AVAILABLE,
        "load_error": _TRUSTEDSEC_SOCIAL_ENGINEER_TOOLKIT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_trustedsec_social_engineer_toolkit_available",
            "trustedsec_social_engineer_toolkit_memory_add",
            "trustedsec_social_engineer_toolkit_memory_search",
        ],
    }


__all__ = [
    "is_trustedsec_social_engineer_toolkit_available",
    "trustedsec_social_engineer_toolkit_memory_add",
    "trustedsec_social_engineer_toolkit_memory_search",
    "trustedsec_social_engineer_toolkit_get_info",
]

if _TRUSTEDSEC_SOCIAL_ENGINEER_TOOLKIT_AVAILABLE:
    _logger.info("trustedsec/social-engineer-toolkit adapter configured")
else:
    _logger.debug("trustedsec/social-engineer-toolkit adapter not configured")
