"""Spring Plugin integration for OKTIMAS (6485/550) — post-training-rl.

Upstream : https://github.com/explyt/spring-plugin
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | config_review | train_plan | loss | dataset_audit | grpo

What OKTIMAS does with it: Spring Explyt is a free, open-source (Apache-2.0) Spring and Spring Boot plugin for IntelliJ IDEA Community Edition and Ultimate. It gives runtime-accurate bean navigation, inspections, quick fixes, endpoint tools, a Spring debugger, an…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6485, 'slug': 'explyt/spring-plugin', 'name': 'Spring Plugin', 'license': 'Apache-2.0', 'domain': 'post-training-rl', 'summary': 'Spring Explyt is a free, open-source (Apache-2.0) Spring and Spring Boot plugin for IntelliJ IDEA Community Edition and Ultimate. It gives runtime-accurate bean navigation, inspections, quick fixes, endpoint tools, a Spring debugger, an…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_explyt_spring_plugin_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def explyt_spring_plugin_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def explyt_spring_plugin_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def explyt_spring_plugin_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def explyt_spring_plugin_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_explyt_spring_plugin_available",
    "explyt_spring_plugin_get_info",
    "explyt_spring_plugin_memory_add",
    "explyt_spring_plugin_memory_search",
    "explyt_spring_plugin_run",
]
