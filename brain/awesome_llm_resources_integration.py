"""Awesome LLM Resources integration for OKTIMAS.

Provides a curated index of LLM resources (papers, courses, tools, datasets,
serving stacks) integrated into the OKTIMAS framework.

License: MIT (compatible with OKTIMAS)
Original: https://github.com/WangRongsheng/awesome-LLM-resources
"""

from __future__ import annotations

import logging

# Curated index repo - always usable offline.
_AWESOME_LLM_RESOURCES_AVAILABLE = True

_logger = logging.getLogger("oktimas.awesome_llm_resources")

_RESOURCES = {
    "learning": [
        "LLM University (Cohere)", "Hugging Face Course", "DeepLearning.AI Short Courses",
        "Andrej Karpathy: Neural Networks Zero to Hero", "Stanford CS324",
    ],
    "papers": [
        "Attention Is All You Need", "GPT-3", "InstructGPT", "LLaMA", "LLaMA 2",
        "Chain-of-Thought Prompting", "ReAct", "Reflexion", "Tree of Thoughts",
    ],
    "serving": [
        "vLLM", "llama.cpp", "Ollama", "Text Generation Inference", "SGLang",
    ],
    "tools": [
        "LangChain", "LangGraph", "LlamaIndex", "Haystack", "DSPy", "LiteLLM",
    ],
    "vectors": ["Chroma", "Qdrant", "Milvus", "Weaviate", "pgvector", "FAISS"],
    "evaluation": ["Ragas", "DeepEval", "promptfoo", "Langfuse", "Arize Phoenix"],
    "datasets": ["The Pile", "C4", "OpenWebText", "Alpaca", "ShareGPT"],
    "courses": [
        "HF Agents Course", "Microsoft AI Agents for Beginners", "Anthropic Cookbook",
    ],
}


def is_awesome_llm_resources_available() -> bool:
    """The curated index is always available (offline, no network needed)."""
    return _AWESOME_LLM_RESOURCES_AVAILABLE


def awesome_llm_resources_get_info() -> dict:
    """Return Awesome LLM Resources integration info."""
    return {
        "name": "Awesome LLM Resources",
        "url": "https://github.com/WangRongsheng/awesome-LLM-resources",
        "license": "MIT",
        "available": _AWESOME_LLM_RESOURCES_AVAILABLE,
        "categories": sorted(_RESOURCES),
        "total_resources": sum(len(v) for v in _RESOURCES.values()),
        "functions": [
            "is_awesome_llm_resources_available",
            "awesome_llm_resources_get_info",
            "awesome_llm_resources_categories",
            "awesome_llm_resources_list",
            "awesome_llm_resources_search",
            "awesome_llm_resources_memory_add",
            "awesome_llm_resources_memory_search",
        ],
    }


def awesome_llm_resources_categories() -> dict:
    """Return the full curated category -> resources mapping."""
    return {k: list(v) for k, v in _RESOURCES.items()}


def awesome_llm_resources_list(category: str = "") -> list:
    """List resources, optionally filtered by category."""
    if category:
        return list(_RESOURCES.get(str(category).strip().lower(), []))
    out = []
    for items in _RESOURCES.values():
        out.extend(items)
    return out


def awesome_llm_resources_search(query: str = "") -> list:
    """Search curated resources by name (case-insensitive substring)."""
    q = str(query or "").strip().lower()
    if not q:
        return awesome_llm_resources_list()
    hits = []
    for category, items in _RESOURCES.items():
        for item in items:
            if q in item.lower():
                hits.append({"name": item, "category": category})
    return hits


def awesome_llm_resources_memory_add(text: str,
                                     namespace: str = "awesome_llm_resources") -> str:
    """Store a resource note in the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    return ml.mem_add(text, ns=namespace)


def awesome_llm_resources_memory_search(
    query: str, namespace: str = "awesome_llm_resources", k: int = 3
) -> list:
    """Search resource notes via the OKTIMAS memory layer."""
    from brain import memory_layer as ml
    result = ml.mem_search(query, ns=namespace, k=k)
    rows = []
    for line in (result or "").splitlines():
        if line.strip().startswith("M-"):
            body = line.split(": ", 1)[-1] if ": " in line else line
            rows.append({"text": body})
    return rows


__all__ = [
    "is_awesome_llm_resources_available",
    "awesome_llm_resources_get_info",
    "awesome_llm_resources_categories",
    "awesome_llm_resources_list",
    "awesome_llm_resources_search",
    "awesome_llm_resources_memory_add",
    "awesome_llm_resources_memory_search",
]

_logger.debug("Awesome LLM Resources index loaded (%d resources)",
              len(awesome_llm_resources_list()))