"""PalisadoesFoundation/talawa-api integration for OKTIMAS.

PalisadoesFoundation/talawa-api (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/PalisadoesFoundation/talawa-api

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('PALISADOESFOUNDATION_TALAWA_API_URL',)
_PALISADOESFOUNDATION_TALAWA_API_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _PALISADOESFOUNDATION_TALAWA_API_ENDPOINT = _val
        break
_PALISADOESFOUNDATION_TALAWA_API_AVAILABLE = bool(_PALISADOESFOUNDATION_TALAWA_API_ENDPOINT)
_PALISADOESFOUNDATION_TALAWA_API_IMPORT_ERROR = None if _PALISADOESFOUNDATION_TALAWA_API_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the PalisadoesFoundation/talawa-api adapter"
)


_logger = logging.getLogger("oktimas.palisadoesfoundation_talawa_api")


def is_palisadoesfoundation_talawa_api_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _PALISADOESFOUNDATION_TALAWA_API_AVAILABLE


def palisadoesfoundation_talawa_api_memory_add(text: str, namespace: str = "palisadoesfoundation_talawa_api") -> str:
    """Store a note in the OKTIMAS memory layer under the PalisadoesFoundation/talawa-api namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def palisadoesfoundation_talawa_api_memory_search(query: str, namespace: str = "palisadoesfoundation_talawa_api", k: int = 3) -> list:
    """Search OKTIMAS memory for PalisadoesFoundation/talawa-api notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def palisadoesfoundation_talawa_api_get_info() -> dict:
    """Return PalisadoesFoundation/talawa-api integration info for discovery/registry."""
    return {
        "name": "PalisadoesFoundation/talawa-api",
        "repo": "https://github.com/PalisadoesFoundation/talawa-api",
        "license": "unverified",
        "kind": "adapter",
        "available": _PALISADOESFOUNDATION_TALAWA_API_AVAILABLE,
        "load_error": _PALISADOESFOUNDATION_TALAWA_API_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_palisadoesfoundation_talawa_api_available",
            "palisadoesfoundation_talawa_api_memory_add",
            "palisadoesfoundation_talawa_api_memory_search",
        ],
    }


__all__ = [
    "is_palisadoesfoundation_talawa_api_available",
    "palisadoesfoundation_talawa_api_memory_add",
    "palisadoesfoundation_talawa_api_memory_search",
    "palisadoesfoundation_talawa_api_get_info",
]

if _PALISADOESFOUNDATION_TALAWA_API_AVAILABLE:
    _logger.info("PalisadoesFoundation/talawa-api adapter configured")
else:
    _logger.debug("PalisadoesFoundation/talawa-api adapter not configured")
