"""pstack-claude integration for OKTIMAS.

pstack-claude (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/michael-denyer/pstack-claude

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PSTACK_CLAUDE_URL',)
_PSTACK_CLAUDE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PSTACK_CLAUDE_ENDPOINT = _val
        break
_PSTACK_CLAUDE_AVAILABLE = bool(_PSTACK_CLAUDE_ENDPOINT)
_PSTACK_CLAUDE_IMPORT_ERROR = None if _PSTACK_CLAUDE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the pstack-claude adapter"
)


_logger = logging.getLogger("oktimas.pstack_claude")


def is_pstack_claude_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PSTACK_CLAUDE_AVAILABLE


def pstack_claude_memory_add(text: str, namespace: str = "pstack_claude") -> str:
    """Store a note in the OKTIMAS memory layer under the pstack-claude namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def pstack_claude_memory_search(query: str, namespace: str = "pstack_claude", k: int = 3) -> list:
    """Search OKTIMAS memory for pstack-claude notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def pstack_claude_get_info() -> dict:
    """Return pstack-claude integration info for discovery/registry."""
    return {
        "name": "pstack-claude",
        "repo": "https://github.com/michael-denyer/pstack-claude",
        "license": "unverified",
        "kind": "adapter",
        "available": _PSTACK_CLAUDE_AVAILABLE,
        "load_error": _PSTACK_CLAUDE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_pstack_claude_available",
            "pstack_claude_memory_add",
            "pstack_claude_memory_search",
        ],
    }


__all__ = [
    "is_pstack_claude_available",
    "pstack_claude_memory_add",
    "pstack_claude_memory_search",
    "pstack_claude_get_info",
]

if _PSTACK_CLAUDE_AVAILABLE:
    _logger.info("pstack-claude adapter configured")
else:
    _logger.debug("pstack-claude adapter not configured")
