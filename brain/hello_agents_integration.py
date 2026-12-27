"""hello-agents integration for OKTIMAS.

hello-agents (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/datawhalechina/hello-agents

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HELLO_AGENTS_URL',)
_HELLO_AGENTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HELLO_AGENTS_ENDPOINT = _val
        break
_HELLO_AGENTS_AVAILABLE = bool(_HELLO_AGENTS_ENDPOINT)
_HELLO_AGENTS_IMPORT_ERROR = None if _HELLO_AGENTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the hello-agents adapter"
)


_logger = logging.getLogger("oktimas.hello_agents")


def is_hello_agents_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HELLO_AGENTS_AVAILABLE


def hello_agents_memory_add(text: str, namespace: str = "hello_agents") -> str:
    """Store a note in the OKTIMAS memory layer under the hello-agents namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hello_agents_memory_search(query: str, namespace: str = "hello_agents", k: int = 3) -> list:
    """Search OKTIMAS memory for hello-agents notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hello_agents_get_info() -> dict:
    """Return hello-agents integration info for discovery/registry."""
    return {
        "name": "hello-agents",
        "repo": "https://github.com/datawhalechina/hello-agents",
        "license": "unverified",
        "kind": "adapter",
        "available": _HELLO_AGENTS_AVAILABLE,
        "load_error": _HELLO_AGENTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hello_agents_available",
            "hello_agents_memory_add",
            "hello_agents_memory_search",
        ],
    }


__all__ = [
    "is_hello_agents_available",
    "hello_agents_memory_add",
    "hello_agents_memory_search",
    "hello_agents_get_info",
]

if _HELLO_AGENTS_AVAILABLE:
    _logger.info("hello-agents adapter configured")
else:
    _logger.debug("hello-agents adapter not configured")
