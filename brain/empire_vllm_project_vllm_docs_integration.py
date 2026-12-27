"""vllm-docs integration for OKTIMAS (5860/550) — inference-serving.

Upstream : https://github.com/vllm-project/vllm-docs
License  : unverified
Tier     : native-offline
Ops      : demo | capacity | quant_plan | config_review

What OKTIMAS does with it: Vllm-docs (vllm-project) — local/remote model serving plans, kernel checks and load budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5860, 'slug': 'vllm-project/vllm-docs', 'name': 'vllm-docs', 'license': 'unverified', 'domain': 'inference-serving', 'summary': 'Vllm-docs (vllm-project) — local/remote model serving plans, kernel checks and load budgets.', 'link_status': 'unknown', 'license_verified': False, 'license_detail': 'unavailable: no LICENSE file at HEAD on GitHub'}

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


def is_vllm_project_vllm_docs_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def vllm_project_vllm_docs_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def vllm_project_vllm_docs_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def vllm_project_vllm_docs_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def vllm_project_vllm_docs_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_vllm_project_vllm_docs_available",
    "vllm_project_vllm_docs_get_info",
    "vllm_project_vllm_docs_memory_add",
    "vllm_project_vllm_docs_memory_search",
    "vllm_project_vllm_docs_run",
]
