"""arrowhead-f/core-java-spring integration for OKTIMAS.

arrowhead-f/core-java-spring (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/arrowhead-f/core-java-spring

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('ARROWHEAD_F_CORE_JAVA_SPRING_URL',)
_ARROWHEAD_F_CORE_JAVA_SPRING_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _ARROWHEAD_F_CORE_JAVA_SPRING_ENDPOINT = _val
        break
_ARROWHEAD_F_CORE_JAVA_SPRING_AVAILABLE = bool(_ARROWHEAD_F_CORE_JAVA_SPRING_ENDPOINT)
_ARROWHEAD_F_CORE_JAVA_SPRING_IMPORT_ERROR = None if _ARROWHEAD_F_CORE_JAVA_SPRING_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the arrowhead-f/core-java-spring adapter"
)


_logger = logging.getLogger("oktimas.arrowhead_f_core_java_spring")


def is_arrowhead_f_core_java_spring_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _ARROWHEAD_F_CORE_JAVA_SPRING_AVAILABLE


def arrowhead_f_core_java_spring_memory_add(text: str, namespace: str = "arrowhead_f_core_java_spring") -> str:
    """Store a note in the OKTIMAS memory layer under the arrowhead-f/core-java-spring namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def arrowhead_f_core_java_spring_memory_search(query: str, namespace: str = "arrowhead_f_core_java_spring", k: int = 3) -> list:
    """Search OKTIMAS memory for arrowhead-f/core-java-spring notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def arrowhead_f_core_java_spring_get_info() -> dict:
    """Return arrowhead-f/core-java-spring integration info for discovery/registry."""
    return {
        "name": "arrowhead-f/core-java-spring",
        "repo": "https://github.com/arrowhead-f/core-java-spring",
        "license": "unverified",
        "kind": "adapter",
        "available": _ARROWHEAD_F_CORE_JAVA_SPRING_AVAILABLE,
        "load_error": _ARROWHEAD_F_CORE_JAVA_SPRING_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_arrowhead_f_core_java_spring_available",
            "arrowhead_f_core_java_spring_memory_add",
            "arrowhead_f_core_java_spring_memory_search",
        ],
    }


__all__ = [
    "is_arrowhead_f_core_java_spring_available",
    "arrowhead_f_core_java_spring_memory_add",
    "arrowhead_f_core_java_spring_memory_search",
    "arrowhead_f_core_java_spring_get_info",
]

if _ARROWHEAD_F_CORE_JAVA_SPRING_AVAILABLE:
    _logger.info("arrowhead-f/core-java-spring adapter configured")
else:
    _logger.debug("arrowhead-f/core-java-spring adapter not configured")
