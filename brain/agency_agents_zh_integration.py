"""agency-agents-zh integration for OKTIMAS.

agency-agents-zh (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jnmetacode/agency-agents-zh

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AGENCY_AGENTS_ZH_URL',)
_AGENCY_AGENTS_ZH_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AGENCY_AGENTS_ZH_ENDPOINT = _val
        break
_AGENCY_AGENTS_ZH_AVAILABLE = bool(_AGENCY_AGENTS_ZH_ENDPOINT)
_AGENCY_AGENTS_ZH_IMPORT_ERROR = None if _AGENCY_AGENTS_ZH_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the agency-agents-zh adapter"
)


_logger = logging.getLogger("oktimas.agency_agents_zh")


def is_agency_agents_zh_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AGENCY_AGENTS_ZH_AVAILABLE


def agency_agents_zh_memory_add(text: str, namespace: str = "agency_agents_zh") -> str:
    """Store a note in the OKTIMAS memory layer under the agency-agents-zh namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def agency_agents_zh_memory_search(query: str, namespace: str = "agency_agents_zh", k: int = 3) -> list:
    """Search OKTIMAS memory for agency-agents-zh notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def agency_agents_zh_get_info() -> dict:
    """Return agency-agents-zh integration info for discovery/registry."""
    return {
        "name": "agency-agents-zh",
        "repo": "https://github.com/jnmetacode/agency-agents-zh",
        "license": "unverified",
        "kind": "adapter",
        "available": _AGENCY_AGENTS_ZH_AVAILABLE,
        "load_error": _AGENCY_AGENTS_ZH_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_agency_agents_zh_available",
            "agency_agents_zh_memory_add",
            "agency_agents_zh_memory_search",
        ],
    }


__all__ = [
    "is_agency_agents_zh_available",
    "agency_agents_zh_memory_add",
    "agency_agents_zh_memory_search",
    "agency_agents_zh_get_info",
]

if _AGENCY_AGENTS_ZH_AVAILABLE:
    _logger.info("agency-agents-zh adapter configured")
else:
    _logger.debug("agency-agents-zh adapter not configured")
