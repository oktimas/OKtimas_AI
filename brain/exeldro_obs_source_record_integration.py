"""exeldro/obs-source-record integration for OKTIMAS.

exeldro/obs-source-record (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/exeldro/obs-source-record

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('EXELDRO_OBS_SOURCE_RECORD_URL',)
_EXELDRO_OBS_SOURCE_RECORD_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _EXELDRO_OBS_SOURCE_RECORD_ENDPOINT = _val
        break
_EXELDRO_OBS_SOURCE_RECORD_AVAILABLE = bool(_EXELDRO_OBS_SOURCE_RECORD_ENDPOINT)
_EXELDRO_OBS_SOURCE_RECORD_IMPORT_ERROR = None if _EXELDRO_OBS_SOURCE_RECORD_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the exeldro/obs-source-record adapter"
)


_logger = logging.getLogger("oktimas.exeldro_obs_source_record")


def is_exeldro_obs_source_record_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _EXELDRO_OBS_SOURCE_RECORD_AVAILABLE


def exeldro_obs_source_record_memory_add(text: str, namespace: str = "exeldro_obs_source_record") -> str:
    """Store a note in the OKTIMAS memory layer under the exeldro/obs-source-record namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def exeldro_obs_source_record_memory_search(query: str, namespace: str = "exeldro_obs_source_record", k: int = 3) -> list:
    """Search OKTIMAS memory for exeldro/obs-source-record notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def exeldro_obs_source_record_get_info() -> dict:
    """Return exeldro/obs-source-record integration info for discovery/registry."""
    return {
        "name": "exeldro/obs-source-record",
        "repo": "https://github.com/exeldro/obs-source-record",
        "license": "unverified",
        "kind": "adapter",
        "available": _EXELDRO_OBS_SOURCE_RECORD_AVAILABLE,
        "load_error": _EXELDRO_OBS_SOURCE_RECORD_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_exeldro_obs_source_record_available",
            "exeldro_obs_source_record_memory_add",
            "exeldro_obs_source_record_memory_search",
        ],
    }


__all__ = [
    "is_exeldro_obs_source_record_available",
    "exeldro_obs_source_record_memory_add",
    "exeldro_obs_source_record_memory_search",
    "exeldro_obs_source_record_get_info",
]

if _EXELDRO_OBS_SOURCE_RECORD_AVAILABLE:
    _logger.info("exeldro/obs-source-record adapter configured")
else:
    _logger.debug("exeldro/obs-source-record adapter not configured")
