"""Generative AI With Langchain integration for OKTIMAS (3365/550) — model-family.

Upstream : https://github.com/benman1/generative_ai_with_langchain
License  : MIT
Tier     : native-offline
Ops      : demo | model_card | config_review | quant_plan | train_plan

What OKTIMAS does with it: Build production-ready LLM applications and advanced agents using Python, LangChain, and LangGraph. This is the companion repository for the book on generative AI with LangChain.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3365, 'slug': 'benman1/generative_ai_with_langchain', 'name': 'Generative AI With Langchain', 'license': 'MIT', 'domain': 'model-family', 'summary': 'Build production-ready LLM applications and advanced agents using Python, LangChain, and LangGraph. This is the companion repository for the book on generative AI with LangChain.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": "https://github.com/" + SLUG,
    "license": SPEC["license"],
    "domain": SPEC["domain"],
    "tier": "native-offline",
    "offline": True,
    "available": True,
    "ops": _er.ops_of(SPEC),
    "summary": SPEC["summary"],
    "memory_namespace": SLUG_ID,
    "link_status": SPEC.get("link_status", "unchecked"),
    "license_verified": SPEC.get("license_verified", False),
    "license_detail": SPEC.get("license_detail", ""),
}


def is_benman1_generative_ai_with_langchain_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def benman1_generative_ai_with_langchain_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def benman1_generative_ai_with_langchain_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def benman1_generative_ai_with_langchain_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def benman1_generative_ai_with_langchain_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_benman1_generative_ai_with_langchain_available",
    "benman1_generative_ai_with_langchain_get_info",
    "benman1_generative_ai_with_langchain_memory_add",
    "benman1_generative_ai_with_langchain_memory_search",
    "benman1_generative_ai_with_langchain_run",
]
