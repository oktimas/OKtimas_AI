"""Juridico Open integration for OKTIMAS (6691/550) — prompt-optimization.

Upstream : https://github.com/criptogus/juridico-open
License  : MIT
Tier     : native-offline
Ops      : demo | prompt_score | search_space | evolve | compress

What OKTIMAS does with it: Legislação brasileira versionada e skills abertas para agentes e bots jurídicos com fontes verificáveis.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6691, 'slug': 'criptogus/juridico-open', 'name': 'Juridico Open', 'license': 'MIT', 'domain': 'prompt-optimization', 'summary': 'Legislação brasileira versionada e skills abertas para agentes e bots jurídicos com fontes verificáveis.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_criptogus_juridico_open_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def criptogus_juridico_open_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def criptogus_juridico_open_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def criptogus_juridico_open_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def criptogus_juridico_open_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_criptogus_juridico_open_available",
    "criptogus_juridico_open_get_info",
    "criptogus_juridico_open_memory_add",
    "criptogus_juridico_open_memory_search",
    "criptogus_juridico_open_run",
]
