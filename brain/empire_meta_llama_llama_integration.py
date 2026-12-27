"""llama integration for OKTIMAS (22/309) — multi-agent.

Upstream : https://github.com/meta-llama/llama
License  : NOASSERTION (unverified — see license_detail)
Tier     : native-offline
Ops      : demo | role_plan | debate_round | consensus_check | turn_budget

What OKTIMAS does with it: Llama (meta-llama) — multi-agent topology, tool and handoff planning.

House implementation only.  The op algorithms are written from the upstream
README / public API contract in the shared engine module; no upstream source is
copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'slug': 'meta-llama/llama', 'name': 'llama', 'license': 'NOASSERTION', 'domain': 'multi-agent', 'summary': 'Llama (meta-llama) — multi-agent topology, tool and handoff planning.', 'extra_ops': [], 'license_verified': False, 'license_detail': 'LLAMA 2 COMMUNITY LICENSE AGREEMENT\t', 'link_status': 'ok', 'user_num': 22, 'list_id': '650b', 'source': 'user list 650b (2026-12-10)', 'flag': '', 'num': 5040, 'url': 'https://github.com/meta-llama/llama'}

SLUG = SPEC["slug"]
SLUG_ID = _er.slug_of(SPEC)
INFO = {
    "name": SPEC["name"],
    "slug": SLUG,
    "url": SPEC.get("url", ""),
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
    "user_num": SPEC.get("user_num"),
    "list_id": SPEC.get("list_id", ""),
}


def is_meta_llama_llama_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def meta_llama_llama_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def meta_llama_llama_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def meta_llama_llama_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def meta_llama_llama_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC", "SLUG", "SLUG_ID", "INFO",
    "is_meta_llama_llama_available", "meta_llama_llama_get_info",
    "meta_llama_llama_memory_add", "meta_llama_llama_memory_search", "meta_llama_llama_run",
]
