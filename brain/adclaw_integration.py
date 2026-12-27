"""AdClaw integration for OKTIMAS.

AdClaw (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/citedy/adclaw

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ADCLAW_URL',)
_ADCLAW_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ADCLAW_ENDPOINT = _val
        break
_ADCLAW_AVAILABLE = bool(_ADCLAW_ENDPOINT)
_ADCLAW_IMPORT_ERROR = None if _ADCLAW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the AdClaw adapter"
)


_logger = logging.getLogger("oktimas.adclaw")


def is_adclaw_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ADCLAW_AVAILABLE


def adclaw_memory_add(text: str, namespace: str = "adclaw") -> str:
    """Store a note in the OKTIMAS memory layer under the AdClaw namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def adclaw_memory_search(query: str, namespace: str = "adclaw", k: int = 3) -> list:
    """Search OKTIMAS memory for AdClaw notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def adclaw_get_info() -> dict:
    """Return AdClaw integration info for discovery/registry."""
    return {
        "name": "AdClaw",
        "repo": "https://github.com/citedy/adclaw",
        "license": "unverified",
        "kind": "adapter",
        "available": _ADCLAW_AVAILABLE,
        "load_error": _ADCLAW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_adclaw_available",
            "adclaw_memory_add",
            "adclaw_memory_search",
        ],
    }


__all__ = [
    "is_adclaw_available",
    "adclaw_memory_add",
    "adclaw_memory_search",
    "adclaw_get_info",
]

if _ADCLAW_AVAILABLE:
    _logger.info("AdClaw adapter configured")
else:
    _logger.debug("AdClaw adapter not configured")
