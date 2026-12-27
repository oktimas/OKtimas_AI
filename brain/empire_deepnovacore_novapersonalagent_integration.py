"""NovaPersonalAgent integration for OKTIMAS (9810/550) — memory.

Upstream : https://github.com/deepnovacore/NovaPersonalAgent
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | rank | chunk | temporal | compress

What OKTIMAS does with it: A muse-style personal agent that runs everything on your phone/pc. It's privacy-first and you can 100% control your context/memory/llm/data. It's powerful and can talk and delegate tasks at the same time. It's proactive and take care of…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9810, 'slug': 'deepnovacore/NovaPersonalAgent', 'name': 'NovaPersonalAgent', 'license': 'GPL-3.0', 'domain': 'memory', 'summary': "A muse-style personal agent that runs everything on your phone/pc. It's privacy-first and you can 100% control your context/memory/llm/data. It's powerful and can talk and delegate tasks at the same time. It's proactive and take care of…", 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU General Public License v3.0'}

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


def is_deepnovacore_novapersonalagent_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def deepnovacore_novapersonalagent_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def deepnovacore_novapersonalagent_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def deepnovacore_novapersonalagent_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def deepnovacore_novapersonalagent_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_deepnovacore_novapersonalagent_available",
    "deepnovacore_novapersonalagent_get_info",
    "deepnovacore_novapersonalagent_memory_add",
    "deepnovacore_novapersonalagent_memory_search",
    "deepnovacore_novapersonalagent_run",
]
