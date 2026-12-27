"""OpenClaw-FinAgent integration for OKTIMAS.

OpenClaw-FinAgent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/satishchandraphd/openclawfinagent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENCLAW_FINAGENT_URL',)
_OPENCLAW_FINAGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENCLAW_FINAGENT_ENDPOINT = _val
        break
_OPENCLAW_FINAGENT_AVAILABLE = bool(_OPENCLAW_FINAGENT_ENDPOINT)
_OPENCLAW_FINAGENT_IMPORT_ERROR = None if _OPENCLAW_FINAGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenClaw-FinAgent adapter"
)


_logger = logging.getLogger("oktimas.openclaw_finagent")


def is_openclaw_finagent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENCLAW_FINAGENT_AVAILABLE


def openclaw_finagent_memory_add(text: str, namespace: str = "openclaw_finagent") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenClaw-FinAgent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openclaw_finagent_memory_search(query: str, namespace: str = "openclaw_finagent", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenClaw-FinAgent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openclaw_finagent_get_info() -> dict:
    """Return OpenClaw-FinAgent integration info for discovery/registry."""
    return {
        "name": "OpenClaw-FinAgent",
        "repo": "https://github.com/satishchandraphd/openclawfinagent",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENCLAW_FINAGENT_AVAILABLE,
        "load_error": _OPENCLAW_FINAGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openclaw_finagent_available",
            "openclaw_finagent_memory_add",
            "openclaw_finagent_memory_search",
        ],
    }


__all__ = [
    "is_openclaw_finagent_available",
    "openclaw_finagent_memory_add",
    "openclaw_finagent_memory_search",
    "openclaw_finagent_get_info",
]

if _OPENCLAW_FINAGENT_AVAILABLE:
    _logger.info("OpenClaw-FinAgent adapter configured")
else:
    _logger.debug("OpenClaw-FinAgent adapter not configured")
