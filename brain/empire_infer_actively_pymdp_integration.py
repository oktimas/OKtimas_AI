"""pymdp integration for OKTIMAS (451/550) — neuro-symbolic.

Upstream : https://github.com/infer-actively/pymdp
License  : MIT
Tier     : native-offline
Ops      : demo | plan | bn_structure | score | episode_stats | compress

What OKTIMAS does with it: active inference agent; OKTIMAS gets belief-update ops.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 451, 'slug': 'infer-actively/pymdp', 'name': 'pymdp', 'license': 'MIT', 'domain': 'neuro-symbolic', 'summary': 'active inference agent; OKTIMAS gets belief-update ops.', 'extra_ops': ['plan', 'bn_structure'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_infer_actively_pymdp_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def infer_actively_pymdp_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def infer_actively_pymdp_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def infer_actively_pymdp_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def infer_actively_pymdp_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_infer_actively_pymdp_available",
    "infer_actively_pymdp_get_info",
    "infer_actively_pymdp_memory_add",
    "infer_actively_pymdp_memory_search",
    "infer_actively_pymdp_run",
]
