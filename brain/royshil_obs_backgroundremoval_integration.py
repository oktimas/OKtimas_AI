"""royshil/obs-backgroundremoval integration for OKTIMAS.

royshil/obs-backgroundremoval (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/royshil/obs-backgroundremoval

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ROYSHIL_OBS_BACKGROUNDREMOVAL_URL',)
_ROYSHIL_OBS_BACKGROUNDREMOVAL_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ROYSHIL_OBS_BACKGROUNDREMOVAL_ENDPOINT = _val
        break
_ROYSHIL_OBS_BACKGROUNDREMOVAL_AVAILABLE = bool(_ROYSHIL_OBS_BACKGROUNDREMOVAL_ENDPOINT)
_ROYSHIL_OBS_BACKGROUNDREMOVAL_IMPORT_ERROR = None if _ROYSHIL_OBS_BACKGROUNDREMOVAL_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the royshil/obs-backgroundremoval adapter"
)


_logger = logging.getLogger("oktimas.royshil_obs_backgroundremoval")


def is_royshil_obs_backgroundremoval_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ROYSHIL_OBS_BACKGROUNDREMOVAL_AVAILABLE


def royshil_obs_backgroundremoval_memory_add(text: str, namespace: str = "royshil_obs_backgroundremoval") -> str:
    """Store a note in the OKTIMAS memory layer under the royshil/obs-backgroundremoval namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def royshil_obs_backgroundremoval_memory_search(query: str, namespace: str = "royshil_obs_backgroundremoval", k: int = 3) -> list:
    """Search OKTIMAS memory for royshil/obs-backgroundremoval notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def royshil_obs_backgroundremoval_get_info() -> dict:
    """Return royshil/obs-backgroundremoval integration info for discovery/registry."""
    return {
        "name": "royshil/obs-backgroundremoval",
        "repo": "https://github.com/royshil/obs-backgroundremoval",
        "license": "unverified",
        "kind": "adapter",
        "available": _ROYSHIL_OBS_BACKGROUNDREMOVAL_AVAILABLE,
        "load_error": _ROYSHIL_OBS_BACKGROUNDREMOVAL_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_royshil_obs_backgroundremoval_available",
            "royshil_obs_backgroundremoval_memory_add",
            "royshil_obs_backgroundremoval_memory_search",
        ],
    }


__all__ = [
    "is_royshil_obs_backgroundremoval_available",
    "royshil_obs_backgroundremoval_memory_add",
    "royshil_obs_backgroundremoval_memory_search",
    "royshil_obs_backgroundremoval_get_info",
]

if _ROYSHIL_OBS_BACKGROUNDREMOVAL_AVAILABLE:
    _logger.info("royshil/obs-backgroundremoval adapter configured")
else:
    _logger.debug("royshil/obs-backgroundremoval adapter not configured")
