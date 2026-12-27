"""Good Learning integration for OKTIMAS (3592/550) — prompt-optimization.

Upstream : https://github.com/yoli-mi/good-learning
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Agent skill for structured study plans, daily lessons, mistake review, and LaTeX PDFs.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3592, 'slug': 'yoli-mi/good-learning', 'name': 'Good Learning', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'Agent skill for structured study plans, daily lessons, mistake review, and LaTeX PDFs.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_yoli_mi_good_learning_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def yoli_mi_good_learning_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def yoli_mi_good_learning_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def yoli_mi_good_learning_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def yoli_mi_good_learning_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_yoli_mi_good_learning_available",
    "yoli_mi_good_learning_get_info",
    "yoli_mi_good_learning_memory_add",
    "yoli_mi_good_learning_memory_search",
    "yoli_mi_good_learning_run",
]
