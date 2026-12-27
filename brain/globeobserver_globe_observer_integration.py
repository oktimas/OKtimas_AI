"""GLOBEObserver/globe-observer integration for OKTIMAS.

GLOBEObserver/globe-observer (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/GLOBEObserver/globe-observer

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GLOBEOBSERVER_GLOBE_OBSERVER_URL',)
_GLOBEOBSERVER_GLOBE_OBSERVER_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GLOBEOBSERVER_GLOBE_OBSERVER_ENDPOINT = _val
        break
_GLOBEOBSERVER_GLOBE_OBSERVER_AVAILABLE = bool(_GLOBEOBSERVER_GLOBE_OBSERVER_ENDPOINT)
_GLOBEOBSERVER_GLOBE_OBSERVER_IMPORT_ERROR = None if _GLOBEOBSERVER_GLOBE_OBSERVER_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GLOBEObserver/globe-observer adapter"
)


_logger = logging.getLogger("oktimas.globeobserver_globe_observer")


def is_globeobserver_globe_observer_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GLOBEOBSERVER_GLOBE_OBSERVER_AVAILABLE


def globeobserver_globe_observer_memory_add(text: str, namespace: str = "globeobserver_globe_observer") -> str:
    """Store a note in the OKTIMAS memory layer under the GLOBEObserver/globe-observer namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def globeobserver_globe_observer_memory_search(query: str, namespace: str = "globeobserver_globe_observer", k: int = 3) -> list:
    """Search OKTIMAS memory for GLOBEObserver/globe-observer notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def globeobserver_globe_observer_get_info() -> dict:
    """Return GLOBEObserver/globe-observer integration info for discovery/registry."""
    return {
        "name": "GLOBEObserver/globe-observer",
        "repo": "https://github.com/GLOBEObserver/globe-observer",
        "license": "unverified",
        "kind": "adapter",
        "available": _GLOBEOBSERVER_GLOBE_OBSERVER_AVAILABLE,
        "load_error": _GLOBEOBSERVER_GLOBE_OBSERVER_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_globeobserver_globe_observer_available",
            "globeobserver_globe_observer_memory_add",
            "globeobserver_globe_observer_memory_search",
        ],
    }


__all__ = [
    "is_globeobserver_globe_observer_available",
    "globeobserver_globe_observer_memory_add",
    "globeobserver_globe_observer_memory_search",
    "globeobserver_globe_observer_get_info",
]

if _GLOBEOBSERVER_GLOBE_OBSERVER_AVAILABLE:
    _logger.info("GLOBEObserver/globe-observer adapter configured")
else:
    _logger.debug("GLOBEObserver/globe-observer adapter not configured")
