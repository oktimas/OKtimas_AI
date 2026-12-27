"""open-seo-mcp-claude-skills integration for OKTIMAS.

open-seo-mcp-claude-skills (license unverified) — optional service/CLI adapter bridge with OKTIMAS memory.
https://github.com/ryze-ai-adgent/open-seo-mcp-claude-skills

License: unverified. Upstream source copied nahi hai — ye adapter hai jo
self-hosted service/CLI ko env var se opt-in karta hai.
"""

from __future__ import annotations

import logging
import os

_ENV_REQUIRED = ('OPEN_SEO_MCP_CLAUDE_SKILLS_URL',)
_OPEN_SEO_MCP_CLAUDE_SKILLS_ENDPOINT = ""
for _key in _ENV_REQUIRED:
    _val = (os.getenv(_key) or "").strip()
    if _val:
        _OPEN_SEO_MCP_CLAUDE_SKILLS_ENDPOINT = _val
        break
_OPEN_SEO_MCP_CLAUDE_SKILLS_AVAILABLE = bool(_OPEN_SEO_MCP_CLAUDE_SKILLS_ENDPOINT)
_OPEN_SEO_MCP_CLAUDE_SKILLS_IMPORT_ERROR = None if _OPEN_SEO_MCP_CLAUDE_SKILLS_AVAILABLE else (
    "set " + " or ".join(_ENV_REQUIRED) + " to enable the open-seo-mcp-claude-skills adapter"
)


_logger = logging.getLogger("oktimas.open_seo_mcp_claude_skills")


def is_open_seo_mcp_claude_skills_available() -> bool:
    """Return True when the self-hosted endpoint/CLI path is configured."""
    return _OPEN_SEO_MCP_CLAUDE_SKILLS_AVAILABLE


def open_seo_mcp_claude_skills_memory_add(text: str, namespace: str = "open_seo_mcp_claude_skills") -> str:
    """Store a note in the OKTIMAS memory layer under the open-seo-mcp-claude-skills namespace."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def open_seo_mcp_claude_skills_memory_search(query: str, namespace: str = "open_seo_mcp_claude_skills", k: int = 3) -> list:
    """Search OKTIMAS memory for open-seo-mcp-claude-skills notes."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


def open_seo_mcp_claude_skills_get_info() -> dict:
    """Return open-seo-mcp-claude-skills integration info for discovery/registry."""
    return {
        "name": "open-seo-mcp-claude-skills",
        "repo": "https://github.com/ryze-ai-adgent/open-seo-mcp-claude-skills",
        "license": "unverified",
        "kind": "adapter",
        "available": _OPEN_SEO_MCP_CLAUDE_SKILLS_AVAILABLE,
        "load_error": _OPEN_SEO_MCP_CLAUDE_SKILLS_IMPORT_ERROR,
        "env_required": list(_ENV_REQUIRED),
        "env_present": {k: bool(os.getenv(k)) for k in _ENV_REQUIRED},
        "capabilities": [
            "is_open_seo_mcp_claude_skills_available",
            "open_seo_mcp_claude_skills_memory_add",
            "open_seo_mcp_claude_skills_memory_search",
        ],
    }


__all__ = [
    "is_open_seo_mcp_claude_skills_available",
    "open_seo_mcp_claude_skills_memory_add",
    "open_seo_mcp_claude_skills_memory_search",
    "open_seo_mcp_claude_skills_get_info",
]

if _OPEN_SEO_MCP_CLAUDE_SKILLS_AVAILABLE:
    _logger.info("open-seo-mcp-claude-skills adapter configured")
else:
    _logger.debug("open-seo-mcp-claude-skills adapter not configured")
