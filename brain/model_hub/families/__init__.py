"""Family routing: one entry point for every model family."""
from __future__ import annotations

from typing import Any

from . import code, formats, llm, vision

LLM_SLUGS = llm.LLM_SLUGS
CODE_SLUGS = code.CODE_SLUGS
VISION_SLUGS = vision.VISION_SLUGS
FORMAT_SLUGS = formats.FORMAT_SLUGS
AGENT_SLUGS = ("deepagents", "aios", "roma", "agentlite")


def dispatch(slug: str, **kwargs: Any) -> dict[str, Any]:
    if slug in CODE_SLUGS:
        return code.dispatch(slug, **kwargs)
    if slug in VISION_SLUGS:
        return vision.dispatch(slug, **kwargs)
    if slug in FORMAT_SLUGS:
        return formats.dispatch(slug, **kwargs)
    if slug in LLM_SLUGS:
        return llm.dispatch(slug, **kwargs)
    if slug in AGENT_SLUGS:
        return {"ok": False, "error": "%s is an agent framework; use its dedicated tool"
                % slug, "family": slug}
    return {"ok": False, "error": "unknown family: %s" % slug, "family": slug}


__all__ = ["dispatch", "LLM_SLUGS", "CODE_SLUGS", "VISION_SLUGS", "FORMAT_SLUGS",
           "AGENT_SLUGS"]
