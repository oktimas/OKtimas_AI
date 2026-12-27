"""Excalidraw integration for OKTIMAS.

Excalidraw (MIT) [678] — optional self-hosted excalidraw adapter bridge with OKTIMAS memory.
https://github.com/excalidraw/excalidraw

License: MIT (upstream) — compatible with OKTIMAS (MIT). Clean-room integration:
no upstream source is copied; OKTIMAS-native ops run over the excalidraw API contract.

What OKTIMAS does with it: validate + store Excalidraw diagram sources in the OKTIMAS
memory layer (agent workflows keep diagram JSON artefacts).

Ops:
    excalidraw_validate(source: str) -> {"ok", "valid", ...}
    excalidraw_memory_add / excalidraw_memory_search / excalidraw_get_info / is_excalidraw_available
"""

from __future__ import annotations

import json
import logging
import os

_ENV_REQUIRED = ("EXCALIDRAW_ENDPOINT",)
_EXCALIDRAW_ENDPOINT = ""


def _env_endpoint() -> str:
    value = ""
    for _key in _ENV_REQUIRED:
        _val = (os.getenv(_key) or "").strip()
        if _val:
            value = _val
            break
    return value


_EXCALIDRAW_ENDPOINT = _env_endpoint()
_EXCALIDRAW_AVAILABLE = bool(_EXCALIDRAW_ENDPOINT)
_EXCALIDRAW_IMPORT_ERROR = None if _EXCALIDRAW_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the excalidraw adapter"
)

_logger = logging.getLogger("oktimas.excalidraw")


def is_excalidraw_available() -> bool:
    """Return True when the self-hosted excalidraw endpoint is configured."""
    return _EXCALIDRAW_AVAILABLE


def excalidraw_memory_add(text: str, namespace: str = "excalidraw") -> str:
    """Store one artefact (diagram source / trace) in the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def excalidraw_memory_search(query: str, namespace: str = "excalidraw", k: int = 3) -> list:
    """Recall stored Excalidraw artefacts relevant to the query."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def excalidraw_validate(source: str = "") -> dict:
    """Validate an Excalidraw diagram JSON source. Never raises."""
    src = str(source or "").strip()
    if not src:
        return {"ok": False, "slug": "excalidraw/excalidraw", "error": "empty diagram source"}
    try:
        data = json.loads(src)
        ok = isinstance(data, dict)
        return {"ok": ok, "slug": "excalidraw/excalidraw", "valid": ok, "mime": data.get("mime") if ok else None}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "slug": "excalidraw/excalidraw", "error": "%s: %s" % (type(exc).__name__, exc)}


def excalidraw_get_info() -> dict:
    """Return Excalidraw integration info for discovery/registry."""
    return {
        "name": "Excalidraw",
        "repo": "https://github.com/excalidraw/excalidraw",
        "license": "MIT",
        "kind": "adapter",
        "available": _EXCALIDRAW_AVAILABLE,
        "load_error": _EXCALIDRAW_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "endpoint": _EXCALIDRAW_ENDPOINT,
        "capabilities": [
            "is_excalidraw_available",
            "excalidraw_validate",
            "excalidraw_memory_add",
            "excalidraw_memory_search",
            "excalidraw_get_info",
        ],
    }


__all__ = [
    "is_excalidraw_available",
    "excalidraw_validate",
    "excalidraw_memory_add",
    "excalidraw_memory_search",
    "excalidraw_get_info",
]

if _EXCALIDRAW_AVAILABLE:
    _logger.info("Excalidraw adapter configured")
else:
    _logger.debug("Excalidraw adapter not configured")
