"""AutoResearchClaw integration for OKTIMAS.

AutoResearchClaw (MIT) [10] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aiming-lab/AutoResearchClaw

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AUTORESEARCHCLAW_I_URL',)
_AUTORESEARCHCLAW_I_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AUTORESEARCHCLAW_I_ENDPOINT = _val
        break
_AUTORESEARCHCLAW_I_AVAILABLE = bool(_AUTORESEARCHCLAW_I_ENDPOINT)
_AUTORESEARCHCLAW_I_IMPORT_ERROR = None if _AUTORESEARCHCLAW_I_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AutoResearchClaw adapter"
)


_logger = logging.getLogger("oktimas.autoresearchclaw_i")


def is_autoresearchclaw_i_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AUTORESEARCHCLAW_I_AVAILABLE


def autoresearchclaw_i_memory_add(text: str, namespace: str = "autoresearchclaw_i") -> str:
    """Store a note in the OKTIMAS memory layer under the AutoResearchClaw namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def autoresearchclaw_i_memory_search(query: str, namespace: str = "autoresearchclaw_i", k: int = 3) -> list:
    """Search OKTIMAS memory for AutoResearchClaw notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def autoresearchclaw_i_get_info() -> dict:
    """Return AutoResearchClaw integration info for discovery/registry."""
    return {
        "name": "AutoResearchClaw",
        "repo": "https://github.com/aiming-lab/AutoResearchClaw",
        "license": "MIT",
        "kind": "adapter",
        "available": _AUTORESEARCHCLAW_I_AVAILABLE,
        "load_error": _AUTORESEARCHCLAW_I_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_autoresearchclaw_i_available",
            "autoresearchclaw_i_memory_add",
            "autoresearchclaw_i_memory_search",
        ],
    }


__all__ = [
    "is_autoresearchclaw_i_available",
    "autoresearchclaw_i_memory_add",
    "autoresearchclaw_i_memory_search",
    "autoresearchclaw_i_get_info",
]

if _AUTORESEARCHCLAW_I_AVAILABLE:
    _logger.info("AutoResearchClaw adapter configured")
else:
    _logger.debug("AutoResearchClaw adapter not configured")
