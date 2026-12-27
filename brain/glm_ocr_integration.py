"""GLM-OCR integration for OKTIMAS.

GLM-OCR (Apache-2.0) [58] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/zai-org/GLM-OCR

License: Apache-2.0. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('GLM_OCR_URL',)
_GLM_OCR_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _GLM_OCR_ENDPOINT = _val
        break
_GLM_OCR_AVAILABLE = bool(_GLM_OCR_ENDPOINT)
_GLM_OCR_IMPORT_ERROR = None if _GLM_OCR_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the GLM-OCR adapter"
)


_logger = logging.getLogger("oktimas.glm_ocr")


def is_glm_ocr_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _GLM_OCR_AVAILABLE


def glm_ocr_memory_add(text: str, namespace: str = "glm_ocr") -> str:
    """Store a note in the OKTIMAS memory layer under the GLM-OCR namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def glm_ocr_memory_search(query: str, namespace: str = "glm_ocr", k: int = 3) -> list:
    """Search OKTIMAS memory for GLM-OCR notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def glm_ocr_get_info() -> dict:
    """Return GLM-OCR integration info for discovery/registry."""
    return {
        "name": "GLM-OCR",
        "repo": "https://github.com/zai-org/GLM-OCR",
        "license": "Apache-2.0",
        "kind": "adapter",
        "available": _GLM_OCR_AVAILABLE,
        "load_error": _GLM_OCR_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_glm_ocr_available",
            "glm_ocr_memory_add",
            "glm_ocr_memory_search",
        ],
    }


__all__ = [
    "is_glm_ocr_available",
    "glm_ocr_memory_add",
    "glm_ocr_memory_search",
    "glm_ocr_get_info",
]

if _GLM_OCR_AVAILABLE:
    _logger.info("GLM-OCR adapter configured")
else:
    _logger.debug("GLM-OCR adapter not configured")
