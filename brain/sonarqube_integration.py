"""SonarQube integration for OKTIMAS.

SonarQube (unverified) [428] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/SonarSource/sonarqube

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SONARQUBE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SONARQUBE_ENDPOINT = _val
        break
_SONARQUBE_AVAILABLE = bool(_SONARQUBE_ENDPOINT)
_SONARQUBE_IMPORT_ERROR = None if _SONARQUBE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the SonarQube adapter"
)


_logger = logging.getLogger("oktimas.sonarqube")


def is_sonarqube_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SONARQUBE_AVAILABLE


def sonarqube_memory_add(text: str, namespace: str = "sonarqube") -> str:
    """Store a note in the OKTIMAS memory layer under the SonarQube namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def sonarqube_memory_search(query: str, namespace: str = "sonarqube", k: int = 3) -> list:
    """Search OKTIMAS memory for SonarQube notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def sonarqube_get_info() -> dict:
    """Return SonarQube integration info for discovery/registry."""
    return {
        "name": "SonarQube",
        "repo": "https://github.com/SonarSource/sonarqube",
        "license": "unverified",
        "kind": "adapter",
        "available": _SONARQUBE_AVAILABLE,
        "load_error": _SONARQUBE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_sonarqube_available",
            "sonarqube_memory_add",
            "sonarqube_memory_search",
        ],
    }


__all__ = [
    "is_sonarqube_available",
    "sonarqube_memory_add",
    "sonarqube_memory_search",
    "sonarqube_get_info",
]

if _SONARQUBE_AVAILABLE:
    _logger.info("SonarQube adapter configured")
else:
    _logger.debug("SonarQube adapter not configured")
