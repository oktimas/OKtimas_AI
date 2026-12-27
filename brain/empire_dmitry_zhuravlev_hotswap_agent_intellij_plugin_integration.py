"""Hotswap Agent Intellij Plugin integration for OKTIMAS (10109/550) — agent-architecture.

Upstream : https://github.com/dmitry-zhuravlev/hotswap-agent-intellij-plugin
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: This plugin intends to simplify the usage of http://hotswapagent.org. Agent provides real hotswap functionality together with https://dcevm.github.io which extends JVM class redefinition functionality.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 10109, 'slug': 'dmitry-zhuravlev/hotswap-agent-intellij-plugin', 'name': 'Hotswap Agent Intellij Plugin', 'license': 'Apache-2.0', 'domain': 'agent-architecture', 'summary': 'This plugin intends to simplify the usage of http://hotswapagent.org. Agent provides real hotswap functionality together with https://dcevm.github.io which extends JVM class redefinition functionality.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_dmitry_zhuravlev_hotswap_agent_intellij_plugin_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def dmitry_zhuravlev_hotswap_agent_intellij_plugin_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def dmitry_zhuravlev_hotswap_agent_intellij_plugin_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def dmitry_zhuravlev_hotswap_agent_intellij_plugin_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def dmitry_zhuravlev_hotswap_agent_intellij_plugin_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_dmitry_zhuravlev_hotswap_agent_intellij_plugin_available",
    "dmitry_zhuravlev_hotswap_agent_intellij_plugin_get_info",
    "dmitry_zhuravlev_hotswap_agent_intellij_plugin_memory_add",
    "dmitry_zhuravlev_hotswap_agent_intellij_plugin_memory_search",
    "dmitry_zhuravlev_hotswap_agent_intellij_plugin_run",
]
