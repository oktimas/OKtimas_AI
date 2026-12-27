"""Awesome Grokbot Playbooks integration for OKTIMAS (12286/550) — prompt-optimization.

Upstream : https://github.com/sit-in/awesome-grokbot-playbooks
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: 中文 Grok Bot 玩法与可抄配方清单：作战室、雷达 Routine、额度体检… 由 Grok Bot + Claude 协作维护 | Chinese-first Grok Bot playbooks.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 12286, 'slug': 'sit-in/awesome-grokbot-playbooks', 'name': 'Awesome Grokbot Playbooks', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': '中文 Grok Bot 玩法与可抄配方清单：作战室、雷达 Routine、额度体检… 由 Grok Bot + Claude 协作维护 | Chinese-first Grok Bot playbooks.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_sit_in_awesome_grokbot_playbooks_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def sit_in_awesome_grokbot_playbooks_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def sit_in_awesome_grokbot_playbooks_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def sit_in_awesome_grokbot_playbooks_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def sit_in_awesome_grokbot_playbooks_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_sit_in_awesome_grokbot_playbooks_available",
    "sit_in_awesome_grokbot_playbooks_get_info",
    "sit_in_awesome_grokbot_playbooks_memory_add",
    "sit_in_awesome_grokbot_playbooks_memory_search",
    "sit_in_awesome_grokbot_playbooks_run",
]
