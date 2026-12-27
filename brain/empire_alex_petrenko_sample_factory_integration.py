"""sample-factory integration for OKTIMAS (381/550) — rl-library.

Upstream : https://github.com/alex-petrenko/sample-factory
License  : MIT
Tier     : native-offline
Ops      : demo | env_spec | capacity | episode_stats | compare | gae | config_review

What OKTIMAS does with it: sample-factory (alex-petrenko) — rl-library integration: OKTIMAS-native ops over the paper/API contract, with memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 381, 'slug': 'alex-petrenko/sample-factory', 'name': 'sample-factory', 'license': 'MIT', 'domain': 'rl-library', 'summary': 'sample-factory (alex-petrenko) — rl-library integration: OKTIMAS-native ops over the paper/API contract, with memory.', 'extra_ops': ['env_spec', 'capacity'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_alex_petrenko_sample_factory_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def alex_petrenko_sample_factory_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def alex_petrenko_sample_factory_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def alex_petrenko_sample_factory_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def alex_petrenko_sample_factory_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_alex_petrenko_sample_factory_available",
    "alex_petrenko_sample_factory_get_info",
    "alex_petrenko_sample_factory_memory_add",
    "alex_petrenko_sample_factory_memory_search",
    "alex_petrenko_sample_factory_run",
]
