"""RecurrentGPT integration for OKTIMAS (52/550) — test-time-compute.

Upstream : https://github.com/aiwaves-cn/RecurrentGPT
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | recurrent | compress | plan | score | vote

What OKTIMAS does with it: recurrent long-text generation with short-term memory; OKTIMAS gets recurrent paragraph planner.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 52, 'slug': 'aiwaves-cn/RecurrentGPT', 'name': 'RecurrentGPT', 'license': 'GPL-3.0', 'domain': 'test-time-compute', 'summary': 'recurrent long-text generation with short-term memory; OKTIMAS gets recurrent paragraph planner.', 'extra_ops': ['recurrent', 'compress'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_aiwaves_cn_recurrentgpt_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def aiwaves_cn_recurrentgpt_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def aiwaves_cn_recurrentgpt_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def aiwaves_cn_recurrentgpt_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def aiwaves_cn_recurrentgpt_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_aiwaves_cn_recurrentgpt_available",
    "aiwaves_cn_recurrentgpt_get_info",
    "aiwaves_cn_recurrentgpt_memory_add",
    "aiwaves_cn_recurrentgpt_memory_search",
    "aiwaves_cn_recurrentgpt_run",
]
