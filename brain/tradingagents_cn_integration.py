"""TradingAgents-CN integration for OKTIMAS.

TradingAgents-CN (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/hsliuping/TradingAgents-CN

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('TRADINGAGENTS_CN_URL',)
_TRADINGAGENTS_CN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _TRADINGAGENTS_CN_ENDPOINT = _val
        break
_TRADINGAGENTS_CN_AVAILABLE = bool(_TRADINGAGENTS_CN_ENDPOINT)
_TRADINGAGENTS_CN_IMPORT_ERROR = None if _TRADINGAGENTS_CN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the TradingAgents-CN adapter"
)


_logger = logging.getLogger("oktimas.tradingagents_cn")


def is_tradingagents_cn_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _TRADINGAGENTS_CN_AVAILABLE


def tradingagents_cn_memory_add(text: str, namespace: str = "tradingagents_cn") -> str:
    """Store a note in the OKTIMAS memory layer under the TradingAgents-CN namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def tradingagents_cn_memory_search(query: str, namespace: str = "tradingagents_cn", k: int = 3) -> list:
    """Search OKTIMAS memory for TradingAgents-CN notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def tradingagents_cn_get_info() -> dict:
    """Return TradingAgents-CN integration info for discovery/registry."""
    return {
        "name": "TradingAgents-CN",
        "repo": "https://github.com/hsliuping/TradingAgents-CN",
        "license": "unverified",
        "kind": "adapter",
        "available": _TRADINGAGENTS_CN_AVAILABLE,
        "load_error": _TRADINGAGENTS_CN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_tradingagents_cn_available",
            "tradingagents_cn_memory_add",
            "tradingagents_cn_memory_search",
        ],
    }


__all__ = [
    "is_tradingagents_cn_available",
    "tradingagents_cn_memory_add",
    "tradingagents_cn_memory_search",
    "tradingagents_cn_get_info",
]

if _TRADINGAGENTS_CN_AVAILABLE:
    _logger.info("TradingAgents-CN adapter configured")
else:
    _logger.debug("TradingAgents-CN adapter not configured")
