"""CrackMapExec integration for OKTIMAS (7438/550) — dfir-forensics.

Upstream : https://github.com/Porchetta-Industries/CrackMapExec
License  : BSD-2-Clause
Tier     : native-offline
Ops      : demo | timeline_merge | artifact_triage | hash_manifest

What OKTIMAS does with it: CrackMapExec (Porchetta-Industries) — timeline merge, artifact triage and hash manifests.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7438, 'slug': 'Porchetta-Industries/CrackMapExec', 'name': 'CrackMapExec', 'license': 'BSD-2-Clause', 'domain': 'dfir-forensics', 'summary': 'CrackMapExec (Porchetta-Industries) — timeline merge, artifact triage and hash manifests.', 'link_status': 'redirect', 'canonical_url': 'https://github.com/byt3bl33d3r/CrackMapExec', 'license_verified': True, 'license_detail': 'BSD-2-Clause (read from LICENSE)'}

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
"canonical_url": SPEC["canonical_url"],}


def is_porchetta_industries_crackmapexec_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def porchetta_industries_crackmapexec_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def porchetta_industries_crackmapexec_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def porchetta_industries_crackmapexec_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def porchetta_industries_crackmapexec_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_porchetta_industries_crackmapexec_available",
    "porchetta_industries_crackmapexec_get_info",
    "porchetta_industries_crackmapexec_memory_add",
    "porchetta_industries_crackmapexec_memory_search",
    "porchetta_industries_crackmapexec_run",
]
