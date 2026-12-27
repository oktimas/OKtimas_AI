"""Awesome-LLM integration for OKTIMAS (65/550) — model-family.

Upstream : https://github.com/Hannibal046/Awesome-LLM
License  : CC0-1.0
Tier     : native-offline
Ops      : demo | template | compress | vote | model_card | config_review | quant_plan | train_plan

What OKTIMAS does with it: LLM research index; OKTIMAS gets a model/technique index.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 65, 'slug': 'Hannibal046/Awesome-LLM', 'name': 'Awesome-LLM', 'license': 'CC0-1.0', 'domain': 'model-family', 'summary': 'LLM research index; OKTIMAS gets a model/technique index.', 'extra_ops': ['template', 'compress', 'vote'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'CC0-1.0 (read from LICENSE.md)'}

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


def is_hannibal046_awesome_llm_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def hannibal046_awesome_llm_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def hannibal046_awesome_llm_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def hannibal046_awesome_llm_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def hannibal046_awesome_llm_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_hannibal046_awesome_llm_available",
    "hannibal046_awesome_llm_get_info",
    "hannibal046_awesome_llm_memory_add",
    "hannibal046_awesome_llm_memory_search",
    "hannibal046_awesome_llm_run",
]
