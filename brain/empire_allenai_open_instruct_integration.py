"""open-instruct integration for OKTIMAS (150/550) — data-synthesis.

Upstream : https://github.com/allenai/open-instruct
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | dataset_mix | filter | synthesize | dataset_audit | dedup

What OKTIMAS does with it: open-instruct (allenai) — data-synthesis integration: OKTIMAS-native ops over the paper/API contract, with memory.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 150, 'slug': 'allenai/open-instruct', 'name': 'open-instruct', 'license': 'Apache-2.0', 'domain': 'data-synthesis', 'summary': 'open-instruct (allenai) — data-synthesis integration: OKTIMAS-native ops over the paper/API contract, with memory.', 'extra_ops': ['dataset_mix', 'filter', 'synthesize'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE)'}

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


def is_allenai_open_instruct_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def allenai_open_instruct_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def allenai_open_instruct_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def allenai_open_instruct_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def allenai_open_instruct_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_allenai_open_instruct_available",
    "allenai_open_instruct_get_info",
    "allenai_open_instruct_memory_add",
    "allenai_open_instruct_memory_search",
    "allenai_open_instruct_run",
]
