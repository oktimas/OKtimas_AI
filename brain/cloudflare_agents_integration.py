"""Cloudflare Agents integration for OKTIMAS.

Cloudflare Agents (unverified) [283] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/cloudflare/agents

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('CLOUDFLARE_AGENTS_URL',)
_CLOUDFLARE_AGENTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _CLOUDFLARE_AGENTS_ENDPOINT = _val
        break
_CLOUDFLARE_AGENTS_AVAILABLE = bool(_CLOUDFLARE_AGENTS_ENDPOINT)
_CLOUDFLARE_AGENTS_IMPORT_ERROR = None if _CLOUDFLARE_AGENTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Cloudflare Agents adapter"
)


_logger = logging.getLogger("oktimas.cloudflare_agents")


def is_cloudflare_agents_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _CLOUDFLARE_AGENTS_AVAILABLE


def cloudflare_agents_memory_add(text: str, namespace: str = "cloudflare_agents") -> str:
    """Store a note in the OKTIMAS memory layer under the Cloudflare Agents namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def cloudflare_agents_memory_search(query: str, namespace: str = "cloudflare_agents", k: int = 3) -> list:
    """Search OKTIMAS memory for Cloudflare Agents notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def cloudflare_agents_get_info() -> dict:
    """Return Cloudflare Agents integration info for discovery/registry."""
    return {
        "name": "Cloudflare Agents",
        "repo": "https://github.com/cloudflare/agents",
        "license": "unverified",
        "kind": "adapter",
        "available": _CLOUDFLARE_AGENTS_AVAILABLE,
        "load_error": _CLOUDFLARE_AGENTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_cloudflare_agents_available",
            "cloudflare_agents_memory_add",
            "cloudflare_agents_memory_search",
        ],
    }


__all__ = [
    "is_cloudflare_agents_available",
    "cloudflare_agents_memory_add",
    "cloudflare_agents_memory_search",
    "cloudflare_agents_get_info",
]

if _CLOUDFLARE_AGENTS_AVAILABLE:
    _logger.info("Cloudflare Agents adapter configured")
else:
    _logger.debug("Cloudflare Agents adapter not configured")
