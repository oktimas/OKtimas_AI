"""learn2learn integration for OKTIMAS (322/550) — memory.

Upstream : https://github.com/learnables/learn2learn
License  : MIT
Tier     : native-offline
Ops      : demo | meta_batches | forgetting | compare | rank | chunk | temporal | compress

What OKTIMAS does with it: learn2learn (learnables) — memory integration: OKTIMAS-native ops over the paper/API contract, with memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 322, 'slug': 'learnables/learn2learn', 'name': 'learn2learn', 'license': 'MIT', 'domain': 'memory', 'summary': 'learn2learn (learnables) — memory integration: OKTIMAS-native ops over the paper/API contract, with memory.', 'extra_ops': ['meta_batches', 'forgetting', 'compare'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_learnables_learn2learn_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def learnables_learn2learn_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def learnables_learn2learn_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def learnables_learn2learn_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def learnables_learn2learn_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_learnables_learn2learn_available",
    "learnables_learn2learn_get_info",
    "learnables_learn2learn_memory_add",
    "learnables_learn2learn_memory_search",
    "learnables_learn2learn_run",
]
