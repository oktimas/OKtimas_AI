"""AutoResearchClaw integration for OKTIMAS.

AutoResearchClaw (license MIT) - optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/aiming-lab/autoresearchclaw

License: MIT. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AIMING_LAB_AUTORESEARCHCLAW_URL',)
_AIMING_LAB_AUTORESEARCHCLAW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AIMING_LAB_AUTORESEARCHCLAW_ENDPOINT = _val
        break
_AIMING_LAB_AUTORESEARCHCLAW_AVAILABLE = bool(_AIMING_LAB_AUTORESEARCHCLAW_ENDPOINT)
_AIMING_LAB_AUTORESEARCHCLAW_IMPORT_ERROR = None if _AIMING_LAB_AUTORESEARCHCLAW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AutoResearchClaw adapter"
)


_logger = logging.getLogger("oktimas.aiming_lab_autoresearchclaw")


def is_aiming_lab_autoresearchclaw_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AIMING_LAB_AUTORESEARCHCLAW_AVAILABLE


def aiming_lab_autoresearchclaw_memory_add(text: str, namespace: str = "aiming_lab_autoresearchclaw") -> str:
    """Store a note in the OKTIMAS memory layer under the AutoResearchClaw namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def aiming_lab_autoresearchclaw_memory_search(query: str, namespace: str = "aiming_lab_autoresearchclaw", k: int = 3) -> list:
    """Search OKTIMAS memory for AutoResearchClaw notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def aiming_lab_autoresearchclaw_get_info() -> dict:
    """Return AutoResearchClaw integration info for discovery/registry."""
    return {
        "name": "AutoResearchClaw",
        "repo": "https://github.com/aiming-lab/autoresearchclaw",
        "license": "MIT",
        "kind": "adapter",
        "available": _AIMING_LAB_AUTORESEARCHCLAW_AVAILABLE,
        "load_error": _AIMING_LAB_AUTORESEARCHCLAW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_aiming_lab_autoresearchclaw_available",
            "aiming_lab_autoresearchclaw_memory_add",
            "aiming_lab_autoresearchclaw_memory_search",
        ],
    }


__all__ = [
    "is_aiming_lab_autoresearchclaw_available",
    "aiming_lab_autoresearchclaw_memory_add",
    "aiming_lab_autoresearchclaw_memory_search",
    "aiming_lab_autoresearchclaw_get_info",
]

if _AIMING_LAB_AUTORESEARCHCLAW_AVAILABLE:
    _logger.info("AutoResearchClaw adapter configured")
else:
    _logger.debug("AutoResearchClaw adapter not configured")
