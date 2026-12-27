"""Spark-TTS integration for OKTIMAS.

Spark-TTS (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/sparkaudio/spark-tts

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('SPARK_TTS_URL',)
_SPARK_TTS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _SPARK_TTS_ENDPOINT = _val
        break
_SPARK_TTS_AVAILABLE = bool(_SPARK_TTS_ENDPOINT)
_SPARK_TTS_IMPORT_ERROR = None if _SPARK_TTS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Spark-TTS adapter"
)


_logger = logging.getLogger("oktimas.spark_tts")


def is_spark_tts_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _SPARK_TTS_AVAILABLE


def spark_tts_memory_add(text: str, namespace: str = "spark_tts") -> str:
    """Store a note in the OKTIMAS memory layer under the Spark-TTS namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def spark_tts_memory_search(query: str, namespace: str = "spark_tts", k: int = 3) -> list:
    """Search OKTIMAS memory for Spark-TTS notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def spark_tts_get_info() -> dict:
    """Return Spark-TTS integration info for discovery/registry."""
    return {
        "name": "Spark-TTS",
        "repo": "https://github.com/sparkaudio/spark-tts",
        "license": "unverified",
        "kind": "adapter",
        "available": _SPARK_TTS_AVAILABLE,
        "load_error": _SPARK_TTS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_spark_tts_available",
            "spark_tts_memory_add",
            "spark_tts_memory_search",
        ],
    }


__all__ = [
    "is_spark_tts_available",
    "spark_tts_memory_add",
    "spark_tts_memory_search",
    "spark_tts_get_info",
]

if _SPARK_TTS_AVAILABLE:
    _logger.info("Spark-TTS adapter configured")
else:
    _logger.debug("Spark-TTS adapter not configured")
