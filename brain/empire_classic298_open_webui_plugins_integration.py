"""Open Webui Plugins integration for OKTIMAS (3991/550) — prompt-optimization.

Upstream : https://github.com/Classic298/open-webui-plugins
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: A curated collection of Open WebUI plugins - tools, skills, filters, pipes, actions and events that extend your AI chat experience.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3991, 'slug': 'Classic298/open-webui-plugins', 'name': 'Open Webui Plugins', 'license': 'BSD-3-Clause', 'domain': 'prompt-optimization', 'summary': 'A curated collection of Open WebUI plugins - tools, skills, filters, pipes, actions and events that extend your AI chat experience.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD 3-Clause "New" or "Revised" License'}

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


def is_classic298_open_webui_plugins_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def classic298_open_webui_plugins_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def classic298_open_webui_plugins_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def classic298_open_webui_plugins_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def classic298_open_webui_plugins_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_classic298_open_webui_plugins_available",
    "classic298_open_webui_plugins_get_info",
    "classic298_open_webui_plugins_memory_add",
    "classic298_open_webui_plugins_memory_search",
    "classic298_open_webui_plugins_run",
]
