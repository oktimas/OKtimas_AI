"""Pi Agent Guide integration for OKTIMAS (5957/550) — agent-architecture.

Upstream : https://github.com/zhoujianbin/pi-agent-guide
License  : CC-BY-SA-4.0
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: 拆解 Pi Agent 源码设计的学习站点，每章配面试问答.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 5957, 'slug': 'zhoujianbin/pi-agent-guide', 'name': 'Pi Agent Guide', 'license': 'CC-BY-SA-4.0', 'domain': 'agent-architecture', 'summary': '拆解 Pi Agent 源码设计的学习站点，每章配面试问答.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Creative Commons Attribution Share Alike 4.0 International'}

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


def is_zhoujianbin_pi_agent_guide_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def zhoujianbin_pi_agent_guide_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def zhoujianbin_pi_agent_guide_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def zhoujianbin_pi_agent_guide_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def zhoujianbin_pi_agent_guide_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_zhoujianbin_pi_agent_guide_available",
    "zhoujianbin_pi_agent_guide_get_info",
    "zhoujianbin_pi_agent_guide_memory_add",
    "zhoujianbin_pi_agent_guide_memory_search",
    "zhoujianbin_pi_agent_guide_run",
]
