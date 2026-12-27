"""GreenButtonAlliance/OpenESPI-GreenButton-Java integration for OKTIMAS.

GreenButtonAlliance/OpenESPI-GreenButton-Java (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/greenbuttonalliance/openespi-greenbutton-java

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GREENBUTTONALLIANCE_OPENESPI_GREENBUTTON_JAVA_URL',)
_GREENBUTTONALLIANCE_OPENESPI_GREENBUTTON_JAVA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GREENBUTTONALLIANCE_OPENESPI_GREENBUTTON_JAVA_ENDPOINT = _val
        break
_GREENBUTTONALLIANCE_OPENESPI_GREENBUTTON_JAVA_AVAILABLE = bool(_GREENBUTTONALLIANCE_OPENESPI_GREENBUTTON_JAVA_ENDPOINT)
_GREENBUTTONALLIANCE_OPENESPI_GREENBUTTON_JAVA_IMPORT_ERROR = None if _GREENBUTTONALLIANCE_OPENESPI_GREENBUTTON_JAVA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GreenButtonAlliance/OpenESPI-GreenButton-Java adapter"
)


_logger = logging.getLogger("oktimas.greenbuttonalliance_openespi_greenbutton_java")


def is_greenbuttonalliance_openespi_greenbutton_java_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GREENBUTTONALLIANCE_OPENESPI_GREENBUTTON_JAVA_AVAILABLE


def greenbuttonalliance_openespi_greenbutton_java_memory_add(text: str, namespace: str = "greenbuttonalliance_openespi_greenbutton_java") -> str:
    """Store a note in the OKTIMAS memory layer under the GreenButtonAlliance/OpenESPI-GreenButton-Java namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def greenbuttonalliance_openespi_greenbutton_java_memory_search(query: str, namespace: str = "greenbuttonalliance_openespi_greenbutton_java", k: int = 3) -> list:
    """Search OKTIMAS memory for GreenButtonAlliance/OpenESPI-GreenButton-Java notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def greenbuttonalliance_openespi_greenbutton_java_get_info() -> dict:
    """Return GreenButtonAlliance/OpenESPI-GreenButton-Java integration info for discovery/registry."""
    return {
        "name": "GreenButtonAlliance/OpenESPI-GreenButton-Java",
        "repo": "https://github.com/greenbuttonalliance/openespi-greenbutton-java",
        "license": "unverified",
        "kind": "adapter",
        "available": _GREENBUTTONALLIANCE_OPENESPI_GREENBUTTON_JAVA_AVAILABLE,
        "load_error": _GREENBUTTONALLIANCE_OPENESPI_GREENBUTTON_JAVA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_greenbuttonalliance_openespi_greenbutton_java_available",
            "greenbuttonalliance_openespi_greenbutton_java_memory_add",
            "greenbuttonalliance_openespi_greenbutton_java_memory_search",
        ],
    }


__all__ = [
    "is_greenbuttonalliance_openespi_greenbutton_java_available",
    "greenbuttonalliance_openespi_greenbutton_java_memory_add",
    "greenbuttonalliance_openespi_greenbutton_java_memory_search",
    "greenbuttonalliance_openespi_greenbutton_java_get_info",
]

if _GREENBUTTONALLIANCE_OPENESPI_GREENBUTTON_JAVA_AVAILABLE:
    _logger.info("GreenButtonAlliance/OpenESPI-GreenButton-Java adapter configured")
else:
    _logger.debug("GreenButtonAlliance/OpenESPI-GreenButton-Java adapter not configured")
