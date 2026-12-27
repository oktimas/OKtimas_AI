"""Step-Video-T2V integration for OKTIMAS.

Step-Video-T2V (unverified) [565] — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/stepfun-ai/Step-Video-T2V

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('STEP_VIDEO_T2V_URL',)
_STEP_VIDEO_T2V_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _STEP_VIDEO_T2V_ENDPOINT = _val
        break
_STEP_VIDEO_T2V_AVAILABLE = bool(_STEP_VIDEO_T2V_ENDPOINT)
_STEP_VIDEO_T2V_IMPORT_ERROR = None if _STEP_VIDEO_T2V_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Step-Video-T2V adapter"
)


_logger = logging.getLogger("oktimas.step_video_t2v")


def is_step_video_t2v_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _STEP_VIDEO_T2V_AVAILABLE


def step_video_t2v_memory_add(text: str, namespace: str = "step_video_t2v") -> str:
    """Store a note in the OKTIMAS memory layer under the Step-Video-T2V namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def step_video_t2v_memory_search(query: str, namespace: str = "step_video_t2v", k: int = 3) -> list:
    """Search OKTIMAS memory for Step-Video-T2V notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def step_video_t2v_get_info() -> dict:
    """Return Step-Video-T2V integration info for discovery/registry."""
    return {
        "name": "Step-Video-T2V",
        "repo": "https://github.com/stepfun-ai/Step-Video-T2V",
        "license": "unverified",
        "kind": "adapter",
        "available": _STEP_VIDEO_T2V_AVAILABLE,
        "load_error": _STEP_VIDEO_T2V_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_step_video_t2v_available",
            "step_video_t2v_memory_add",
            "step_video_t2v_memory_search",
        ],
    }


__all__ = [
    "is_step_video_t2v_available",
    "step_video_t2v_memory_add",
    "step_video_t2v_memory_search",
    "step_video_t2v_get_info",
]

if _STEP_VIDEO_T2V_AVAILABLE:
    _logger.info("Step-Video-T2V adapter configured")
else:
    _logger.debug("Step-Video-T2V adapter not configured")
