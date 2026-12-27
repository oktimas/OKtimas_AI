"""gpt pilot integration for OKTIMAS.

gpt pilot (NOASSERTION) [66] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Pythagora-io/gpt-pilot

License: NOASSERTION. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GPT_PILOT_URL',)
_GPT_PILOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GPT_PILOT_ENDPOINT = _val
        break
_GPT_PILOT_AVAILABLE = bool(_GPT_PILOT_ENDPOINT)
_GPT_PILOT_IMPORT_ERROR = None if _GPT_PILOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the gpt pilot adapter"
)


_logger = logging.getLogger("oktimas.gpt_pilot")


def is_gpt_pilot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GPT_PILOT_AVAILABLE


def gpt_pilot_memory_add(text: str, namespace: str = "gpt_pilot") -> str:
    """Store a note in the OKTIMAS memory layer under the gpt pilot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def gpt_pilot_memory_search(query: str, namespace: str = "gpt_pilot", k: int = 3) -> list:
    """Search OKTIMAS memory for gpt pilot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def gpt_pilot_get_info() -> dict:
    """Return gpt pilot integration info for discovery/registry."""
    return {
        "name": "gpt pilot",
        "repo": "https://github.com/Pythagora-io/gpt-pilot",
        "license": "NOASSERTION",
        "kind": "adapter",
        "available": _GPT_PILOT_AVAILABLE,
        "load_error": _GPT_PILOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_gpt_pilot_available",
            "gpt_pilot_memory_add",
            "gpt_pilot_memory_search",
        ],
    }


__all__ = [
    "is_gpt_pilot_available",
    "gpt_pilot_memory_add",
    "gpt_pilot_memory_search",
    "gpt_pilot_get_info",
]

if _GPT_PILOT_AVAILABLE:
    _logger.info("gpt pilot adapter configured")
else:
    _logger.debug("gpt pilot adapter not configured")
