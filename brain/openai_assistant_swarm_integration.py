"""openai-assistant-swarm integration for OKTIMAS.

openai-assistant-swarm (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Mintplex-Labs/openai-assistant-swarm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENAI_ASSISTANT_SWARM_URL',)
_OPENAI_ASSISTANT_SWARM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENAI_ASSISTANT_SWARM_ENDPOINT = _val
        break
_OPENAI_ASSISTANT_SWARM_AVAILABLE = bool(_OPENAI_ASSISTANT_SWARM_ENDPOINT)
_OPENAI_ASSISTANT_SWARM_IMPORT_ERROR = None if _OPENAI_ASSISTANT_SWARM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the openai-assistant-swarm adapter"
)


_logger = logging.getLogger("oktimas.openai_assistant_swarm")


def is_openai_assistant_swarm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENAI_ASSISTANT_SWARM_AVAILABLE


def openai_assistant_swarm_memory_add(text: str, namespace: str = "openai_assistant_swarm") -> str:
    """Store a note in the OKTIMAS memory layer under the openai-assistant-swarm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openai_assistant_swarm_memory_search(query: str, namespace: str = "openai_assistant_swarm", k: int = 3) -> list:
    """Search OKTIMAS memory for openai-assistant-swarm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openai_assistant_swarm_get_info() -> dict:
    """Return openai-assistant-swarm integration info for discovery/registry."""
    return {
        "name": "openai-assistant-swarm",
        "repo": "https://github.com/Mintplex-Labs/openai-assistant-swarm",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENAI_ASSISTANT_SWARM_AVAILABLE,
        "load_error": _OPENAI_ASSISTANT_SWARM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openai_assistant_swarm_available",
            "openai_assistant_swarm_memory_add",
            "openai_assistant_swarm_memory_search",
        ],
    }


__all__ = [
    "is_openai_assistant_swarm_available",
    "openai_assistant_swarm_memory_add",
    "openai_assistant_swarm_memory_search",
    "openai_assistant_swarm_get_info",
]

if _OPENAI_ASSISTANT_SWARM_AVAILABLE:
    _logger.info("openai-assistant-swarm adapter configured")
else:
    _logger.debug("openai-assistant-swarm adapter not configured")
