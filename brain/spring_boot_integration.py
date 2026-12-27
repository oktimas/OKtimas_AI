"""Spring Boot integration for OKTIMAS.

Spring Boot (unverified) [512] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/spring-projects/spring-boot

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_SPRING_BOOT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SPRING_BOOT_ENDPOINT = _val
        break
_SPRING_BOOT_AVAILABLE = bool(_SPRING_BOOT_ENDPOINT)
_SPRING_BOOT_IMPORT_ERROR = None if _SPRING_BOOT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Spring Boot adapter"
)


_logger = logging.getLogger("oktimas.spring_boot")


def is_spring_boot_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SPRING_BOOT_AVAILABLE


def spring_boot_memory_add(text: str, namespace: str = "spring_boot") -> str:
    """Store a note in the OKTIMAS memory layer under the Spring Boot namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def spring_boot_memory_search(query: str, namespace: str = "spring_boot", k: int = 3) -> list:
    """Search OKTIMAS memory for Spring Boot notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def spring_boot_get_info() -> dict:
    """Return Spring Boot integration info for discovery/registry."""
    return {
        "name": "Spring Boot",
        "repo": "https://github.com/spring-projects/spring-boot",
        "license": "unverified",
        "kind": "adapter",
        "available": _SPRING_BOOT_AVAILABLE,
        "load_error": _SPRING_BOOT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_spring_boot_available",
            "spring_boot_memory_add",
            "spring_boot_memory_search",
        ],
    }


__all__ = [
    "is_spring_boot_available",
    "spring_boot_memory_add",
    "spring_boot_memory_search",
    "spring_boot_get_info",
]

if _SPRING_BOOT_AVAILABLE:
    _logger.info("Spring Boot adapter configured")
else:
    _logger.debug("Spring Boot adapter not configured")
