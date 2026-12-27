"""llama cookbook integration for OKTIMAS (2678/550) — prompt-optimization.

Upstream : https://github.com/meta-llama/llama-cookbook
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Official Llama cookbook for running and fine-tuning Llama models.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2678, 'slug': 'meta-llama/llama-cookbook', 'name': 'llama cookbook', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'Official Llama cookbook for running and fine-tuning Llama models.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_meta_llama_llama_cookbook_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def meta_llama_llama_cookbook_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def meta_llama_llama_cookbook_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def meta_llama_llama_cookbook_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def meta_llama_llama_cookbook_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_meta_llama_llama_cookbook_available",
    "meta_llama_llama_cookbook_get_info",
    "meta_llama_llama_cookbook_memory_add",
    "meta_llama_llama_cookbook_memory_search",
    "meta_llama_llama_cookbook_run",
]
