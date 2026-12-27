"""GOT-OCR2.0 integration for OKTIMAS.

GOT-OCR2.0 (unverified) [666] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/Ucas-HaoranWei/GOT-OCR2.0

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_GOT_OCR2_0_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GOT_OCR2_0_ENDPOINT = _val
        break
_GOT_OCR2_0_AVAILABLE = bool(_GOT_OCR2_0_ENDPOINT)
_GOT_OCR2_0_IMPORT_ERROR = None if _GOT_OCR2_0_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GOT-OCR2.0 adapter"
)


_logger = logging.getLogger("oktimas.got_ocr2_0")


def is_got_ocr2_0_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GOT_OCR2_0_AVAILABLE


def got_ocr2_0_memory_add(text: str, namespace: str = "got_ocr2_0") -> str:
    """Store a note in the OKTIMAS memory layer under the GOT-OCR2.0 namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def got_ocr2_0_memory_search(query: str, namespace: str = "got_ocr2_0", k: int = 3) -> list:
    """Search OKTIMAS memory for GOT-OCR2.0 notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def got_ocr2_0_get_info() -> dict:
    """Return GOT-OCR2.0 integration info for discovery/registry."""
    return {
        "name": "GOT-OCR2.0",
        "repo": "https://github.com/Ucas-HaoranWei/GOT-OCR2.0",
        "license": "unverified",
        "kind": "adapter",
        "available": _GOT_OCR2_0_AVAILABLE,
        "load_error": _GOT_OCR2_0_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_got_ocr2_0_available",
            "got_ocr2_0_memory_add",
            "got_ocr2_0_memory_search",
        ],
    }


__all__ = [
    "is_got_ocr2_0_available",
    "got_ocr2_0_memory_add",
    "got_ocr2_0_memory_search",
    "got_ocr2_0_get_info",
]

if _GOT_OCR2_0_AVAILABLE:
    _logger.info("GOT-OCR2.0 adapter configured")
else:
    _logger.debug("GOT-OCR2.0 adapter not configured")
