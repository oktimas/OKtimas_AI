"""Tika integration for OKTIMAS.

Tika (Apache-2.0) [1538] — optional self-hosted tika-server adapter bridge with OKTIMAS memory.
https://github.com/apache/tika

License: Apache-2.0 (upstream) — compatible with OKTIMAS (MIT). Clean-room
integration: no upstream source is copied; OKTIMAS-native ops run over the
tika-server REST contract.

What OKTIMAS does with it: content text extraction / understanding via a
self-hosted Tika server (MIME detection, language, cleaned text).

Ops:
    tika_extract_text(content, filename, endpoint) -> {"ok", "content", ...}
    tika_memory_add / tika_memory_search / tika_get_info / is_tika_available
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ("TIKA_ENDPOINT",)
_TIKA_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TIKA_ENDPOINT = _val
        break
_TIKA_AVAILABLE = bool(_TIKA_ENDPOINT)
_TIKA_IMPORT_ERROR = None if _TIKA_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tika adapter"
)

_LOGGER = logging.getLogger("oktimas.tika")


def is_tika_available() -> bool:
    """Return True when the self-hosted Tika endpoint is configured."""
    return _TIKA_AVAILABLE


def tika_memory_add(text: str, namespace: str = "tika") -> str:
    """Store one artefact (extracted text / trace) in the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tika_memory_search(query: str, namespace: str = "tika", k: int = 3) -> list:
    """Recall stored Tika artefacts relevant to the query."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def _text_from_payload(payload) -> str:
    """Normalise Tika server JSON/text responses into plain text."""
    text = ""
    if isinstance(payload, list):
        for item in payload:
            text += _text_from_payload(item)
        return text
    if isinstance(payload, dict):
        for key in ("Content", "content", "value", "text"):
            if payload.get(key):
                text += str(payload.get(key))
                break
        return text
    if payload is None:
        return ""
    return str(payload)


def tika_extract_text(content: str = "", filename: str = "", endpoint: str = "") -> dict:
    """Extract text via self-hosted Tika server (REST contract). Never raises."""
    base = (endpoint or _TIKA_ENDPOINT or "").strip().rstrip("/")
    if not base:
        return {"ok": False, "slug": "apache/tika", "error": "TIKA_ENDPOINT not set",
                "available": False,
                "message": "set TIKA_ENDPOINT to enable the tika adapter"}
    try:
        import requests
        files = {"file": (filename or "input", content or "", "application/octet-stream")}
        resp = requests.post(base + "/content", files=files, timeout=30)
        if resp.status_code != 200:
            return {"ok": False, "slug": "apache/tika", "error": "tika http_status=%s" % resp.status_code,
                    "status": resp.status_code}
        ctype = (resp.headers.get("content-type") or "")
        payload = resp.json() if "application/json" in ctype else None
        text = _text_from_payload(payload if payload is not None else resp.text)
        return {"ok": True, "slug": "apache/tika", "content": text.strip(), "filename": filename, "endpoint": base}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "slug": "apache/tika", "error": "%s: %s" % (type(exc).__name__, exc)}


def tika_get_info() -> dict:
    """Return Tika integration info for discovery/registry."""
    return {
        "name": "tika",
        "repo": "https://github.com/apache/tika",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _TIKA_AVAILABLE,
        "load_error": _TIKA_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "endpoint": _TIKA_ENDPOINT,
        "capabilities": [
            "is_tika_available",
            "tika_extract_text",
            "tika_memory_add",
            "tika_memory_search",
            "tika_get_info",
        ],
    }


__all__ = [
    "is_tika_available",
    "tika_extract_text",
    "tika_memory_add",
    "tika_memory_search",
    "tika_get_info",
]

if _TIKA_AVAILABLE:
    _LOGGER.info("tika adapter configured")
else:
    _LOGGER.debug("tika adapter not configured")
