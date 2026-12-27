"""airllm integration for OKTIMAS.

airllm (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/lyogavin/airllm

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('AIRLLM_URL',)
_AIRLLM_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _AIRLLM_ENDPOINT = _val
        break
_AIRLLM_AVAILABLE = bool(_AIRLLM_ENDPOINT)
_AIRLLM_IMPORT_ERROR = None if _AIRLLM_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the airllm adapter"
)


_logger = logging.getLogger("oktimas.airllm")


def is_airllm_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _AIRLLM_AVAILABLE


def airllm_memory_add(text: str, namespace: str = "airllm") -> str:
    """Store a note in the OKTIMAS memory layer under the airllm namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def airllm_memory_search(query: str, namespace: str = "airllm", k: int = 3) -> list:
    """Search OKTIMAS memory for airllm notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def airllm_get_info() -> dict:
    """Return airllm integration info for discovery/registry."""
    return {
        "name": "airllm",
        "repo": "https://github.com/lyogavin/airllm",
        "license": "unverified",
        "kind": "adapter",
        "available": _AIRLLM_AVAILABLE,
        "load_error": _AIRLLM_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_airllm_available",
            "airllm_memory_add",
            "airllm_memory_search",
        ],
    }


__all__ = [
    "is_airllm_available",
    "airllm_memory_add",
    "airllm_memory_search",
    "airllm_get_info",
]

if _AIRLLM_AVAILABLE:
    _logger.info("airllm adapter configured")
else:
    _logger.debug("airllm adapter not configured")
