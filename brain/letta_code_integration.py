"""letta-code integration for OKTIMAS.

letta-code (Apache-2.0) [91] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/letta-ai/letta-code

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('LETTA_CODE_URL',)
_LETTA_CODE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _LETTA_CODE_ENDPOINT = _val
        break
_LETTA_CODE_AVAILABLE = bool(_LETTA_CODE_ENDPOINT)
_LETTA_CODE_IMPORT_ERROR = None if _LETTA_CODE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the letta-code adapter"
)


_logger = logging.getLogger("oktimas.letta_code")


def is_letta_code_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _LETTA_CODE_AVAILABLE


def letta_code_memory_add(text: str, namespace: str = "letta_code") -> str:
    """Store a note in the OKTIMAS memory layer under the letta-code namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def letta_code_memory_search(query: str, namespace: str = "letta_code", k: int = 3) -> list:
    """Search OKTIMAS memory for letta-code notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def letta_code_get_info() -> dict:
    """Return letta-code integration info for discovery/registry."""
    return {
        "name": "letta-code",
        "repo": "https://github.com/letta-ai/letta-code",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _LETTA_CODE_AVAILABLE,
        "load_error": _LETTA_CODE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_letta_code_available",
            "letta_code_memory_add",
            "letta_code_memory_search",
        ],
    }


__all__ = [
    "is_letta_code_available",
    "letta_code_memory_add",
    "letta_code_memory_search",
    "letta_code_get_info",
]

if _LETTA_CODE_AVAILABLE:
    _logger.info("letta-code adapter configured")
else:
    _logger.debug("letta-code adapter not configured")
