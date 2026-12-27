"""OpenFaaS integration for OKTIMAS.

OpenFaaS (unverified) [361] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/openfaas/faas

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPENFAAS_URL',)
_OPENFAAS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPENFAAS_ENDPOINT = _val
        break
_OPENFAAS_AVAILABLE = bool(_OPENFAAS_ENDPOINT)
_OPENFAAS_IMPORT_ERROR = None if _OPENFAAS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the OpenFaaS adapter"
)


_logger = logging.getLogger("oktimas.openfaas")


def is_openfaas_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPENFAAS_AVAILABLE


def openfaas_memory_add(text: str, namespace: str = "openfaas") -> str:
    """Store a note in the OKTIMAS memory layer under the OpenFaaS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def openfaas_memory_search(query: str, namespace: str = "openfaas", k: int = 3) -> list:
    """Search OKTIMAS memory for OpenFaaS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def openfaas_get_info() -> dict:
    """Return OpenFaaS integration info for discovery/registry."""
    return {
        "name": "OpenFaaS",
        "repo": "https://github.com/openfaas/faas",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPENFAAS_AVAILABLE,
        "load_error": _OPENFAAS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_openfaas_available",
            "openfaas_memory_add",
            "openfaas_memory_search",
        ],
    }


__all__ = [
    "is_openfaas_available",
    "openfaas_memory_add",
    "openfaas_memory_search",
    "openfaas_get_info",
]

if _OPENFAAS_AVAILABLE:
    _logger.info("OpenFaaS adapter configured")
else:
    _logger.debug("OpenFaaS adapter not configured")
