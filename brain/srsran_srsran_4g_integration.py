"""srsran/srsRAN_4G integration for OKTIMAS.

srsran/srsRAN_4G (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/srsran/srsRAN_4G

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SRSRAN_SRSRAN_4G_URL',)
_SRSRAN_SRSRAN_4G_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SRSRAN_SRSRAN_4G_ENDPOINT = _val
        break
_SRSRAN_SRSRAN_4G_AVAILABLE = bool(_SRSRAN_SRSRAN_4G_ENDPOINT)
_SRSRAN_SRSRAN_4G_IMPORT_ERROR = None if _SRSRAN_SRSRAN_4G_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the srsran/srsRAN_4G adapter"
)


_logger = logging.getLogger("oktimas.srsran_srsran_4g")


def is_srsran_srsran_4g_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SRSRAN_SRSRAN_4G_AVAILABLE


def srsran_srsran_4g_memory_add(text: str, namespace: str = "srsran_srsran_4g") -> str:
    """Store a note in the OKTIMAS memory layer under the srsran/srsRAN_4G namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def srsran_srsran_4g_memory_search(query: str, namespace: str = "srsran_srsran_4g", k: int = 3) -> list:
    """Search OKTIMAS memory for srsran/srsRAN_4G notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def srsran_srsran_4g_get_info() -> dict:
    """Return srsran/srsRAN_4G integration info for discovery/registry."""
    return {
        "name": "srsran/srsRAN_4G",
        "repo": "https://github.com/srsran/srsRAN_4G",
        "license": "unverified",
        "kind": "adapter",
        "available": _SRSRAN_SRSRAN_4G_AVAILABLE,
        "load_error": _SRSRAN_SRSRAN_4G_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_srsran_srsran_4g_available",
            "srsran_srsran_4g_memory_add",
            "srsran_srsran_4g_memory_search",
        ],
    }


__all__ = [
    "is_srsran_srsran_4g_available",
    "srsran_srsran_4g_memory_add",
    "srsran_srsran_4g_memory_search",
    "srsran_srsran_4g_get_info",
]

if _SRSRAN_SRSRAN_4G_AVAILABLE:
    _logger.info("srsran/srsRAN_4G adapter configured")
else:
    _logger.debug("srsran/srsRAN_4G adapter not configured")
