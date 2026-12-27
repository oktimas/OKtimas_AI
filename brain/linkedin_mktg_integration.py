"""LinkedIn Mktg integration for OKTIMAS.

LinkedIn Mktg (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/1036007003-wq/linkedin-marketing-mcp

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LINKEDIN_MKTG_URL',)
_LINKEDIN_MKTG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LINKEDIN_MKTG_ENDPOINT = _val
        break
_LINKEDIN_MKTG_AVAILABLE = bool(_LINKEDIN_MKTG_ENDPOINT)
_LINKEDIN_MKTG_IMPORT_ERROR = None if _LINKEDIN_MKTG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the LinkedIn Mktg adapter"
)


_logger = logging.getLogger("oktimas.linkedin_mktg")


def is_linkedin_mktg_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LINKEDIN_MKTG_AVAILABLE


def linkedin_mktg_memory_add(text: str, namespace: str = "linkedin_mktg") -> str:
    """Store a note in the OKTIMAS memory layer under the LinkedIn Mktg namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def linkedin_mktg_memory_search(query: str, namespace: str = "linkedin_mktg", k: int = 3) -> list:
    """Search OKTIMAS memory for LinkedIn Mktg notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def linkedin_mktg_get_info() -> dict:
    """Return LinkedIn Mktg integration info for discovery/registry."""
    return {
        "name": "LinkedIn Mktg",
        "repo": "https://github.com/1036007003-wq/linkedin-marketing-mcp",
        "license": "unverified",
        "kind": "adapter",
        "available": _LINKEDIN_MKTG_AVAILABLE,
        "load_error": _LINKEDIN_MKTG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_linkedin_mktg_available",
            "linkedin_mktg_memory_add",
            "linkedin_mktg_memory_search",
        ],
    }


__all__ = [
    "is_linkedin_mktg_available",
    "linkedin_mktg_memory_add",
    "linkedin_mktg_memory_search",
    "linkedin_mktg_get_info",
]

if _LINKEDIN_MKTG_AVAILABLE:
    _logger.info("LinkedIn Mktg adapter configured")
else:
    _logger.debug("LinkedIn Mktg adapter not configured")
