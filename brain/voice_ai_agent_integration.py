"""Voice-Ai-agent integration for OKTIMAS.

Voice-Ai-agent (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/mandanajignesh-byte/voice-ai-agent

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('VOICE_AI_AGENT_URL',)
_VOICE_AI_AGENT_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _VOICE_AI_AGENT_ENDPOINT = _val
        break
_VOICE_AI_AGENT_AVAILABLE = bool(_VOICE_AI_AGENT_ENDPOINT)
_VOICE_AI_AGENT_IMPORT_ERROR = None if _VOICE_AI_AGENT_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the Voice-Ai-agent adapter"
)


_logger = logging.getLogger("oktimas.voice_ai_agent")


def is_voice_ai_agent_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _VOICE_AI_AGENT_AVAILABLE


def voice_ai_agent_memory_add(text: str, namespace: str = "voice_ai_agent") -> str:
    """Store a note in the OKTIMAS memory layer under the Voice-Ai-agent namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def voice_ai_agent_memory_search(query: str, namespace: str = "voice_ai_agent", k: int = 3) -> list:
    """Search OKTIMAS memory for Voice-Ai-agent notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def voice_ai_agent_get_info() -> dict:
    """Return Voice-Ai-agent integration info for discovery/registry."""
    return {
        "name": "Voice-Ai-agent",
        "repo": "https://github.com/mandanajignesh-byte/voice-ai-agent",
        "license": "unverified",
        "kind": "adapter",
        "available": _VOICE_AI_AGENT_AVAILABLE,
        "load_error": _VOICE_AI_AGENT_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_voice_ai_agent_available",
            "voice_ai_agent_memory_add",
            "voice_ai_agent_memory_search",
        ],
    }


__all__ = [
    "is_voice_ai_agent_available",
    "voice_ai_agent_memory_add",
    "voice_ai_agent_memory_search",
    "voice_ai_agent_get_info",
]

if _VOICE_AI_AGENT_AVAILABLE:
    _logger.info("Voice-Ai-agent adapter configured")
else:
    _logger.debug("Voice-Ai-agent adapter not configured")
