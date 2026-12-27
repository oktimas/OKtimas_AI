"""cvc5 integration for OKTIMAS (475/550) — neuro-symbolic.

Upstream : https://github.com/cvc5/cvc5
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | asp | proof_state | plan | score | episode_stats | compress

What OKTIMAS does with it: SMT solver; OKTIMAS gets SMT-query ops.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 475, 'slug': 'cvc5/cvc5', 'name': 'cvc5', 'license': 'BSD-3-Clause', 'domain': 'neuro-symbolic', 'summary': 'SMT solver; OKTIMAS gets SMT-query ops.', 'extra_ops': ['asp', 'proof_state'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from COPYING)'}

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


def is_cvc5_cvc5_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def cvc5_cvc5_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def cvc5_cvc5_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def cvc5_cvc5_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def cvc5_cvc5_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_cvc5_cvc5_available",
    "cvc5_cvc5_get_info",
    "cvc5_cvc5_memory_add",
    "cvc5_cvc5_memory_search",
    "cvc5_cvc5_run",
]
