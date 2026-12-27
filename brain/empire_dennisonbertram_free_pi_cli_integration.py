"""Free Pi CLI integration for OKTIMAS (6488/550) — agent-architecture.

Upstream : https://github.com/dennisonbertram/free-pi-cli
License  : MIT
Tier     : native-offline
Ops      : demo | plan | score | vote | reflect | compress

What OKTIMAS does with it: Open-source terminal client for free-pi, a free AI coding agent. Sign in with GitHub and run npx free-pi-cli.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6488, 'slug': 'dennisonbertram/free-pi-cli', 'name': 'Free Pi CLI', 'license': 'MIT', 'domain': 'agent-architecture', 'summary': 'Open-source terminal client for free-pi, a free AI coding agent. Sign in with GitHub and run npx free-pi-cli.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT License'}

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


def is_dennisonbertram_free_pi_cli_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def dennisonbertram_free_pi_cli_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def dennisonbertram_free_pi_cli_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def dennisonbertram_free_pi_cli_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def dennisonbertram_free_pi_cli_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_dennisonbertram_free_pi_cli_available",
    "dennisonbertram_free_pi_cli_get_info",
    "dennisonbertram_free_pi_cli_memory_add",
    "dennisonbertram_free_pi_cli_memory_search",
    "dennisonbertram_free_pi_cli_run",
]
