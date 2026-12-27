"""GEO Research Code integration for OKTIMAS.

Native (not copied) adapter for GEO (Generative Engine Optimization)
research code and concepts: optimizing content for AI search engines.

License: varies by source; OKTIMAS ships native adapter only.
"""

from __future__ import annotations


def geo_research_code_get_info() -> dict:
    return {
        "name": "GEO Research Code",
        "repo": "https://github.com/GEO-optim/GEO",
        "license": "MIT",
        "available": True,
        "capabilities": ["geo_optimization", "ai_search_visibility", "citation_boost", "content_restructuring"],
    }


def geo_research_code_add_memory(text: str, namespace: str = "geo_research_code") -> str:
    from brain import memory_layer as ml
    return ml.mem_add(f"[geo_research_code] {text}", ns=namespace)


def geo_research_code_search_memory(query: str, namespace: str = "geo_research_code", k: int = 3) -> list:
    from brain import memory_layer as ml
    raw = ml.mem_search(query, ns=namespace, k=k)
    return [{"text": line.split(": ", 1)[-1] if ": " in line else line}
            for line in (raw or "").splitlines() if line.strip().startswith("M-")]


def geo_research_code_tool(op: str = "info", text: str = "", query: str = "", namespace: str = "geo_research_code", k: int = 3):
    if op == "info":
        return geo_research_code_get_info()
    if op == "add":
        return geo_research_code_add_memory(text, namespace)
    if op == "search":
        return geo_research_code_search_memory(query, namespace, k)
    raise ValueError("op must be one of: info, add, search")


__all__ = ["geo_research_code_get_info", "geo_research_code_add_memory",
           "geo_research_code_search_memory", "geo_research_code_tool"]