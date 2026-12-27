"""Agent Eval Refine integration for OKTIMAS (6190/550) — benchmark.

Upstream : https://github.com/Berkeley-NLP/Agent-Eval-Refine
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | grade | report | needle | normalize

What OKTIMAS does with it: Code for Paper: Autonomous Evaluation and Refinement of Digital Agents [COLM 2024].

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6190, 'slug': 'Berkeley-NLP/Agent-Eval-Refine', 'name': 'Agent Eval Refine', 'license': 'BSD-3-Clause', 'domain': 'benchmark', 'summary': 'Code for Paper: Autonomous Evaluation and Refinement of Digital Agents [COLM 2024].', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD 3-Clause "New" or "Revised" License'}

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


def is_berkeley_nlp_agent_eval_refine_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def berkeley_nlp_agent_eval_refine_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def berkeley_nlp_agent_eval_refine_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def berkeley_nlp_agent_eval_refine_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def berkeley_nlp_agent_eval_refine_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_berkeley_nlp_agent_eval_refine_available",
    "berkeley_nlp_agent_eval_refine_get_info",
    "berkeley_nlp_agent_eval_refine_memory_add",
    "berkeley_nlp_agent_eval_refine_memory_search",
    "berkeley_nlp_agent_eval_refine_run",
]
