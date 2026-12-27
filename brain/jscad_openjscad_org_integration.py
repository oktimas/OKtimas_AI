"""jscad/OpenJSCAD.org integration for OKTIMAS.

jscad/OpenJSCAD.org (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/jscad/OpenJSCAD.org

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('JSCAD_OPENJSCAD_ORG_URL',)
_JSCAD_OPENJSCAD_ORG_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _JSCAD_OPENJSCAD_ORG_ENDPOINT = _val
        break
_JSCAD_OPENJSCAD_ORG_AVAILABLE = bool(_JSCAD_OPENJSCAD_ORG_ENDPOINT)
_JSCAD_OPENJSCAD_ORG_IMPORT_ERROR = None if _JSCAD_OPENJSCAD_ORG_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the jscad/OpenJSCAD.org adapter"
)


_logger = logging.getLogger("oktimas.jscad_openjscad_org")


def is_jscad_openjscad_org_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _JSCAD_OPENJSCAD_ORG_AVAILABLE


def jscad_openjscad_org_memory_add(text: str, namespace: str = "jscad_openjscad_org") -> str:
    """Store a note in the OKTIMAS memory layer under the jscad/OpenJSCAD.org namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def jscad_openjscad_org_memory_search(query: str, namespace: str = "jscad_openjscad_org", k: int = 3) -> list:
    """Search OKTIMAS memory for jscad/OpenJSCAD.org notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def jscad_openjscad_org_get_info() -> dict:
    """Return jscad/OpenJSCAD.org integration info for discovery/registry."""
    return {
        "name": "jscad/OpenJSCAD.org",
        "repo": "https://github.com/jscad/OpenJSCAD.org",
        "license": "unverified",
        "kind": "adapter",
        "available": _JSCAD_OPENJSCAD_ORG_AVAILABLE,
        "load_error": _JSCAD_OPENJSCAD_ORG_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_jscad_openjscad_org_available",
            "jscad_openjscad_org_memory_add",
            "jscad_openjscad_org_memory_search",
        ],
    }


__all__ = [
    "is_jscad_openjscad_org_available",
    "jscad_openjscad_org_memory_add",
    "jscad_openjscad_org_memory_search",
    "jscad_openjscad_org_get_info",
]

if _JSCAD_OPENJSCAD_ORG_AVAILABLE:
    _logger.info("jscad/OpenJSCAD.org adapter configured")
else:
    _logger.debug("jscad/OpenJSCAD.org adapter not configured")
