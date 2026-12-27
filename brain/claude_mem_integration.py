"""claude-mem integration for OKTIMAS.

claude-mem (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/thedotmack/claude-mem

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLAUDE_MEM_URL',)
_CLAUDE_MEM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLAUDE_MEM_ENDPOINT = _val
        break
_CLAUDE_MEM_AVAILABLE = bool(_CLAUDE_MEM_ENDPOINT)
_CLAUDE_MEM_IMPORT_ERROR = None if _CLAUDE_MEM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the claude-mem adapter"
)


_logger = logging.getLogger("oktimas.claude_mem")


def is_claude_mem_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLAUDE_MEM_AVAILABLE


def claude_mem_memory_add(text: str, namespace: str = "claude_mem") -> str:
    """Store a note in the OKTIMAS memory layer under the claude-mem namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def claude_mem_memory_search(query: str, namespace: str = "claude_mem", k: int = 3) -> list:
    """Search OKTIMAS memory for claude-mem notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def claude_mem_get_info() -> dict:
    """Return claude-mem integration info for discovery/registry."""
    return {
        "name": "claude-mem",
        "repo": "https://github.com/thedotmack/claude-mem",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLAUDE_MEM_AVAILABLE,
        "load_error": _CLAUDE_MEM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_claude_mem_available",
            "claude_mem_memory_add",
            "claude_mem_memory_search",
        ],
    }


__all__ = [
    "is_claude_mem_available",
    "claude_mem_memory_add",
    "claude_mem_memory_search",
    "claude_mem_get_info",
]

if _CLAUDE_MEM_AVAILABLE:
    _logger.info("claude-mem adapter configured")
else:
    _logger.debug("claude-mem adapter not configured")
