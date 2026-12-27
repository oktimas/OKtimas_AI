"""AiSOC integration for OKTIMAS (9522/550) — security-ops.

Upstream : https://github.com/beenuar/AiSOC
License  : AGPL-3.0
Tier     : native-offline
Ops      : demo | ioc_extract | engagement_plan | finding_triage | detonation_plan | attack_map

What OKTIMAS does with it: AiSOC (beenuar) — guardrail, injection and safety-policy checks.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 9522, 'slug': 'beenuar/AiSOC', 'name': 'AiSOC', 'license': 'AGPL-3.0', 'domain': 'security-ops', 'summary': 'AiSOC (beenuar) — guardrail, injection and safety-policy checks.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GNU Affero General Public License v3.0'}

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


def is_beenuar_aisoc_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def beenuar_aisoc_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def beenuar_aisoc_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def beenuar_aisoc_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def beenuar_aisoc_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_beenuar_aisoc_available",
    "beenuar_aisoc_get_info",
    "beenuar_aisoc_memory_add",
    "beenuar_aisoc_memory_search",
    "beenuar_aisoc_run",
]
