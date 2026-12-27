"""mattpocock-skills-zh-CN integration for OKTIMAS.

mattpocock-skills-zh-CN (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/vinvcn/mattpocock-skills-zh-cn

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('MATTPOCOCK_SKILLS_ZH_CN_URL',)
_MATTPOCOCK_SKILLS_ZH_CN_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _MATTPOCOCK_SKILLS_ZH_CN_ENDPOINT = _val
        break
_MATTPOCOCK_SKILLS_ZH_CN_AVAILABLE = bool(_MATTPOCOCK_SKILLS_ZH_CN_ENDPOINT)
_MATTPOCOCK_SKILLS_ZH_CN_IMPORT_ERROR = None if _MATTPOCOCK_SKILLS_ZH_CN_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the mattpocock-skills-zh-CN adapter"
)


_logger = logging.getLogger("oktimas.mattpocock_skills_zh_cn")


def is_mattpocock_skills_zh_cn_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _MATTPOCOCK_SKILLS_ZH_CN_AVAILABLE


def mattpocock_skills_zh_cn_memory_add(text: str, namespace: str = "mattpocock_skills_zh_cn") -> str:
    """Store a note in the OKTIMAS memory layer under the mattpocock-skills-zh-CN namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def mattpocock_skills_zh_cn_memory_search(query: str, namespace: str = "mattpocock_skills_zh_cn", k: int = 3) -> list:
    """Search OKTIMAS memory for mattpocock-skills-zh-CN notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def mattpocock_skills_zh_cn_get_info() -> dict:
    """Return mattpocock-skills-zh-CN integration info for discovery/registry."""
    return {
        "name": "mattpocock-skills-zh-CN",
        "repo": "https://github.com/vinvcn/mattpocock-skills-zh-cn",
        "license": "unverified",
        "kind": "adapter",
        "available": _MATTPOCOCK_SKILLS_ZH_CN_AVAILABLE,
        "load_error": _MATTPOCOCK_SKILLS_ZH_CN_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_mattpocock_skills_zh_cn_available",
            "mattpocock_skills_zh_cn_memory_add",
            "mattpocock_skills_zh_cn_memory_search",
        ],
    }


__all__ = [
    "is_mattpocock_skills_zh_cn_available",
    "mattpocock_skills_zh_cn_memory_add",
    "mattpocock_skills_zh_cn_memory_search",
    "mattpocock_skills_zh_cn_get_info",
]

if _MATTPOCOCK_SKILLS_ZH_CN_AVAILABLE:
    _logger.info("mattpocock-skills-zh-CN adapter configured")
else:
    _logger.debug("mattpocock-skills-zh-CN adapter not configured")
