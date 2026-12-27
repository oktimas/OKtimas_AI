"""ps-fuzz integration for OKTIMAS.

ps-fuzz (unverified) [479] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/prompt-security/ps-fuzz

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PS_FUZZ_URL',)
_PS_FUZZ_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PS_FUZZ_ENDPOINT = _val
        break
_PS_FUZZ_AVAILABLE = bool(_PS_FUZZ_ENDPOINT)
_PS_FUZZ_IMPORT_ERROR = None if _PS_FUZZ_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the ps-fuzz adapter"
)


_logger = logging.getLogger("oktimas.ps_fuzz")


def is_ps_fuzz_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PS_FUZZ_AVAILABLE


def ps_fuzz_memory_add(text: str, namespace: str = "ps_fuzz") -> str:
    """Store a note in the OKTIMAS memory layer under the ps-fuzz namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def ps_fuzz_memory_search(query: str, namespace: str = "ps_fuzz", k: int = 3) -> list:
    """Search OKTIMAS memory for ps-fuzz notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def ps_fuzz_get_info() -> dict:
    """Return ps-fuzz integration info for discovery/registry."""
    return {
        "name": "ps-fuzz",
        "repo": "https://github.com/prompt-security/ps-fuzz",
        "license": "unverified",
        "kind": "adapter",
        "available": _PS_FUZZ_AVAILABLE,
        "load_error": _PS_FUZZ_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_ps_fuzz_available",
            "ps_fuzz_memory_add",
            "ps_fuzz_memory_search",
        ],
    }


__all__ = [
    "is_ps_fuzz_available",
    "ps_fuzz_memory_add",
    "ps_fuzz_memory_search",
    "ps_fuzz_get_info",
]

if _PS_FUZZ_AVAILABLE:
    _logger.info("ps-fuzz adapter configured")
else:
    _logger.debug("ps-fuzz adapter not configured")
