"""TheAgentCompany integration for OKTIMAS.

TheAgentCompany (Apache-2.0) [B209] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/TheAgentCompany/TheAgentCompany

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('THEAGENTCOMPANY_DIR',)
_THEAGENTCOMPANY_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _THEAGENTCOMPANY_ENDPOINT = _val
        break
_THEAGENTCOMPANY_AVAILABLE = bool(_THEAGENTCOMPANY_ENDPOINT)
_THEAGENTCOMPANY_IMPORT_ERROR = None if _THEAGENTCOMPANY_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TheAgentCompany adapter"
)


_logger = logging.getLogger("oktimas.theagentcompany")


def is_theagentcompany_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _THEAGENTCOMPANY_AVAILABLE


def theagentcompany_memory_add(text: str, namespace: str = "theagentcompany") -> str:
    """Store a note in the OKTIMAS memory layer under the TheAgentCompany namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def theagentcompany_memory_search(query: str, namespace: str = "theagentcompany", k: int = 3) -> list:
    """Search OKTIMAS memory for TheAgentCompany notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def theagentcompany_get_info() -> dict:
    """Return TheAgentCompany integration info for discovery/registry."""
    return {
        "name": "TheAgentCompany",
        "repo": "https://github.com/TheAgentCompany/TheAgentCompany",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _THEAGENTCOMPANY_AVAILABLE,
        "load_error": _THEAGENTCOMPANY_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_theagentcompany_available",
            "theagentcompany_memory_add",
            "theagentcompany_memory_search",
        ],
    }


__all__ = [
    "is_theagentcompany_available",
    "theagentcompany_memory_add",
    "theagentcompany_memory_search",
    "theagentcompany_get_info",
]

if _THEAGENTCOMPANY_AVAILABLE:
    _logger.info("TheAgentCompany adapter configured")
else:
    _logger.debug("TheAgentCompany adapter not configured")
