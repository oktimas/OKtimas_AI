"""Free LLM integration for OKTIMAS (3550/550) — post-training-rl.

Upstream : https://github.com/nejib1/Free-LLM
License  : MIT
Tier     : native-offline
Ops      : demo | config_review | train_plan | loss | dataset_audit | grpo

What OKTIMAS does with it: 84 free LLM API providers & 490+ free models — free AI API keys with rate limits & no-card options, verified daily. Gemini, Groq, NVIDIA NIM, OpenRouter, DeepSeek, Qwen… + Free-LLM Router: one OpenAI/Anthropic endpoint with failover for…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3550, 'slug': 'nejib1/Free-LLM', 'name': 'Free LLM', 'license': 'MIT', 'domain': 'post-training-rl', 'summary': '84 free LLM API providers & 490+ free models — free AI API keys with rate limits & no-card options, verified daily. Gemini, Groq, NVIDIA NIM, OpenRouter, DeepSeek, Qwen… + Free-LLM Router: one OpenAI/Anthropic endpoint with failover for…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_nejib1_free_llm_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def nejib1_free_llm_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def nejib1_free_llm_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def nejib1_free_llm_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def nejib1_free_llm_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_nejib1_free_llm_available",
    "nejib1_free_llm_get_info",
    "nejib1_free_llm_memory_add",
    "nejib1_free_llm_memory_search",
    "nejib1_free_llm_run",
]
