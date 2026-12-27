"""Jenkins integration for OKTIMAS.

Jenkins (unverified) [408] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jenkinsci/jenkins

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_JENKINS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JENKINS_ENDPOINT = _val
        break
_JENKINS_AVAILABLE = bool(_JENKINS_ENDPOINT)
_JENKINS_IMPORT_ERROR = None if _JENKINS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Jenkins adapter"
)


_logger = logging.getLogger("oktimas.jenkins")


def is_jenkins_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JENKINS_AVAILABLE


def jenkins_memory_add(text: str, namespace: str = "jenkins") -> str:
    """Store a note in the OKTIMAS memory layer under the Jenkins namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jenkins_memory_search(query: str, namespace: str = "jenkins", k: int = 3) -> list:
    """Search OKTIMAS memory for Jenkins notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jenkins_get_info() -> dict:
    """Return Jenkins integration info for discovery/registry."""
    return {
        "name": "Jenkins",
        "repo": "https://github.com/jenkinsci/jenkins",
        "license": "unverified",
        "kind": "adapter",
        "available": _JENKINS_AVAILABLE,
        "load_error": _JENKINS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jenkins_available",
            "jenkins_memory_add",
            "jenkins_memory_search",
        ],
    }


__all__ = [
    "is_jenkins_available",
    "jenkins_memory_add",
    "jenkins_memory_search",
    "jenkins_get_info",
]

if _JENKINS_AVAILABLE:
    _logger.info("Jenkins adapter configured")
else:
    _logger.debug("Jenkins adapter not configured")
