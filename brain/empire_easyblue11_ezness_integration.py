"""Ezness integration for OKTIMAS (7478/550) — prompt-optimization.

Upstream : https://github.com/Easyblue11/ezness
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Windows desktop AI workbench beyond chat. Hand an agent a project folder to read, search, edit and run commands within your permissions. It connects over SSH to manage remote server directories. A built-in Work Director tracks tasks and…

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7478, 'slug': 'Easyblue11/ezness', 'name': 'Ezness', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'Windows desktop AI workbench beyond chat. Hand an agent a project folder to read, search, edit and run commands within your permissions. It connects over SSH to manage remote server directories. A built-in Work Director tracks tasks and…', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_easyblue11_ezness_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def easyblue11_ezness_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def easyblue11_ezness_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def easyblue11_ezness_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def easyblue11_ezness_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_easyblue11_ezness_available",
    "easyblue11_ezness_get_info",
    "easyblue11_ezness_memory_add",
    "easyblue11_ezness_memory_search",
    "easyblue11_ezness_run",
]
