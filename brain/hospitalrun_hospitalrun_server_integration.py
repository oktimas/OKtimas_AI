"""HospitalRun/hospitalrun-server integration for OKTIMAS.

HospitalRun/hospitalrun-server (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/HospitalRun/hospitalrun-server

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('HOSPITALRUN_HOSPITALRUN_SERVER_URL',)
_HOSPITALRUN_HOSPITALRUN_SERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _HOSPITALRUN_HOSPITALRUN_SERVER_ENDPOINT = _val
        break
_HOSPITALRUN_HOSPITALRUN_SERVER_AVAILABLE = bool(_HOSPITALRUN_HOSPITALRUN_SERVER_ENDPOINT)
_HOSPITALRUN_HOSPITALRUN_SERVER_IMPORT_ERROR = None if _HOSPITALRUN_HOSPITALRUN_SERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the HospitalRun/hospitalrun-server adapter"
)


_logger = logging.getLogger("oktimas.hospitalrun_hospitalrun_server")


def is_hospitalrun_hospitalrun_server_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _HOSPITALRUN_HOSPITALRUN_SERVER_AVAILABLE


def hospitalrun_hospitalrun_server_memory_add(text: str, namespace: str = "hospitalrun_hospitalrun_server") -> str:
    """Store a note in the OKTIMAS memory layer under the HospitalRun/hospitalrun-server namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def hospitalrun_hospitalrun_server_memory_search(query: str, namespace: str = "hospitalrun_hospitalrun_server", k: int = 3) -> list:
    """Search OKTIMAS memory for HospitalRun/hospitalrun-server notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def hospitalrun_hospitalrun_server_get_info() -> dict:
    """Return HospitalRun/hospitalrun-server integration info for discovery/registry."""
    return {
        "name": "HospitalRun/hospitalrun-server",
        "repo": "https://github.com/HospitalRun/hospitalrun-server",
        "license": "unverified",
        "kind": "adapter",
        "available": _HOSPITALRUN_HOSPITALRUN_SERVER_AVAILABLE,
        "load_error": _HOSPITALRUN_HOSPITALRUN_SERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_hospitalrun_hospitalrun_server_available",
            "hospitalrun_hospitalrun_server_memory_add",
            "hospitalrun_hospitalrun_server_memory_search",
        ],
    }


__all__ = [
    "is_hospitalrun_hospitalrun_server_available",
    "hospitalrun_hospitalrun_server_memory_add",
    "hospitalrun_hospitalrun_server_memory_search",
    "hospitalrun_hospitalrun_server_get_info",
]

if _HOSPITALRUN_HOSPITALRUN_SERVER_AVAILABLE:
    _logger.info("HospitalRun/hospitalrun-server adapter configured")
else:
    _logger.debug("HospitalRun/hospitalrun-server adapter not configured")
