"""tgi integration for OKTIMAS.

tgi (unverified) [1623] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/huggingface/text-generation-inference

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ()
_TEXT_GENERATION_INFERENCE_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TEXT_GENERATION_INFERENCE_ENDPOINT = _val
        break
_TEXT_GENERATION_INFERENCE_AVAILABLE = bool(_TEXT_GENERATION_INFERENCE_ENDPOINT)
_TEXT_GENERATION_INFERENCE_IMPORT_ERROR = None if _TEXT_GENERATION_INFERENCE_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the tgi adapter"
)


_logger = logging.getLogger("oktimas.text_generation_inference")


def is_text_generation_inference_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TEXT_GENERATION_INFERENCE_AVAILABLE


def text_generation_inference_memory_add(text: str, namespace: str = "text_generation_inference") -> str:
    """Store a note in the OKTIMAS memory layer under the tgi namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def text_generation_inference_memory_search(query: str, namespace: str = "text_generation_inference", k: int = 3) -> list:
    """Search OKTIMAS memory for tgi notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def text_generation_inference_get_info() -> dict:
    """Return tgi integration info for discovery/registry."""
    return {
        "name": "tgi",
        "repo": "https://github.com/huggingface/text-generation-inference",
        "license": "unverified",
        "kind": "adapter",
        "available": _TEXT_GENERATION_INFERENCE_AVAILABLE,
        "load_error": _TEXT_GENERATION_INFERENCE_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_text_generation_inference_available",
            "text_generation_inference_memory_add",
            "text_generation_inference_memory_search",
        ],
    }


__all__ = [
    "is_text_generation_inference_available",
    "text_generation_inference_memory_add",
    "text_generation_inference_memory_search",
    "text_generation_inference_get_info",
]

if _TEXT_GENERATION_INFERENCE_AVAILABLE:
    _logger.info("tgi adapter configured")
else:
    _logger.debug("tgi adapter not configured")
