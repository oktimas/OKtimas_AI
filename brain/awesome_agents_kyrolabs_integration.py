"""awesome-agents (kyrolabs) integration for OKTIMAS.

awesome-agents (kyrolabs) (unverified) [630] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/kyrolabs/awesome-agents

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AWESOME_AGENTS_KYROLABS_URL',)
_AWESOME_AGENTS_KYROLABS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AWESOME_AGENTS_KYROLABS_ENDPOINT = _val
        break
_AWESOME_AGENTS_KYROLABS_AVAILABLE = bool(_AWESOME_AGENTS_KYROLABS_ENDPOINT)
_AWESOME_AGENTS_KYROLABS_IMPORT_ERROR = None if _AWESOME_AGENTS_KYROLABS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the awesome-agents (kyrolabs) adapter"
)


_logger = logging.getLogger("oktimas.awesome_agents_kyrolabs")


def is_awesome_agents_kyrolabs_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AWESOME_AGENTS_KYROLABS_AVAILABLE


def awesome_agents_kyrolabs_memory_add(text: str, namespace: str = "awesome_agents_kyrolabs") -> str:
    """Store a note in the OKTIMAS memory layer under the awesome-agents (kyrolabs) namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_agents_kyrolabs_memory_search(query: str, namespace: str = "awesome_agents_kyrolabs", k: int = 3) -> list:
    """Search OKTIMAS memory for awesome-agents (kyrolabs) notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def awesome_agents_kyrolabs_get_info() -> dict:
    """Return awesome-agents (kyrolabs) integration info for discovery/registry."""
    return {
        "name": "awesome-agents (kyrolabs)",
        "repo": "https://github.com/kyrolabs/awesome-agents",
        "license": "unverified",
        "kind": "adapter",
        "available": _AWESOME_AGENTS_KYROLABS_AVAILABLE,
        "load_error": _AWESOME_AGENTS_KYROLABS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_awesome_agents_kyrolabs_available",
            "awesome_agents_kyrolabs_memory_add",
            "awesome_agents_kyrolabs_memory_search",
        ],
    }


__all__ = [
    "is_awesome_agents_kyrolabs_available",
    "awesome_agents_kyrolabs_memory_add",
    "awesome_agents_kyrolabs_memory_search",
    "awesome_agents_kyrolabs_get_info",
]

if _AWESOME_AGENTS_KYROLABS_AVAILABLE:
    _logger.info("awesome-agents (kyrolabs) adapter configured")
else:
    _logger.debug("awesome-agents (kyrolabs) adapter not configured")
