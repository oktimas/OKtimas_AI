"""leaked-system-prompts integration for OKTIMAS.

leaked-system-prompts (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jujumilk3/leaked-system-prompts

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LEAKED_SYSTEM_PROMPTS_URL',)
_LEAKED_SYSTEM_PROMPTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LEAKED_SYSTEM_PROMPTS_ENDPOINT = _val
        break
_LEAKED_SYSTEM_PROMPTS_AVAILABLE = bool(_LEAKED_SYSTEM_PROMPTS_ENDPOINT)
_LEAKED_SYSTEM_PROMPTS_IMPORT_ERROR = None if _LEAKED_SYSTEM_PROMPTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the leaked-system-prompts adapter"
)


_logger = logging.getLogger("oktimas.leaked_system_prompts")


def is_leaked_system_prompts_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LEAKED_SYSTEM_PROMPTS_AVAILABLE


def leaked_system_prompts_memory_add(text: str, namespace: str = "leaked_system_prompts") -> str:
    """Store a note in the OKTIMAS memory layer under the leaked-system-prompts namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def leaked_system_prompts_memory_search(query: str, namespace: str = "leaked_system_prompts", k: int = 3) -> list:
    """Search OKTIMAS memory for leaked-system-prompts notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def leaked_system_prompts_get_info() -> dict:
    """Return leaked-system-prompts integration info for discovery/registry."""
    return {
        "name": "leaked-system-prompts",
        "repo": "https://github.com/jujumilk3/leaked-system-prompts",
        "license": "unverified",
        "kind": "adapter",
        "available": _LEAKED_SYSTEM_PROMPTS_AVAILABLE,
        "load_error": _LEAKED_SYSTEM_PROMPTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_leaked_system_prompts_available",
            "leaked_system_prompts_memory_add",
            "leaked_system_prompts_memory_search",
        ],
    }


__all__ = [
    "is_leaked_system_prompts_available",
    "leaked_system_prompts_memory_add",
    "leaked_system_prompts_memory_search",
    "leaked_system_prompts_get_info",
]

if _LEAKED_SYSTEM_PROMPTS_AVAILABLE:
    _logger.info("leaked-system-prompts adapter configured")
else:
    _logger.debug("leaked-system-prompts adapter not configured")
