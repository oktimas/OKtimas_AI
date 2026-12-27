"""Certbot integration for OKTIMAS (942/550) — secrets-crypto.

Upstream : https://github.com/certbot/certbot
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | cert_plan | secret_plan | crypto_plan | provenance_plan

What OKTIMAS does with it: ACME client that issues and renews Let's Encrypt certificates.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 942, 'slug': 'certbot/certbot', 'name': 'Certbot', 'license': 'Apache-2.0', 'domain': 'secrets-crypto', 'summary': "ACME client that issues and renews Let's Encrypt certificates.", 'extra_ops': ['cert_plan'], 'link_status': 'unchecked', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE.txt)'}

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


def is_certbot_certbot_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def certbot_certbot_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def certbot_certbot_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def certbot_certbot_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def certbot_certbot_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_certbot_certbot_available",
    "certbot_certbot_get_info",
    "certbot_certbot_memory_add",
    "certbot_certbot_memory_search",
    "certbot_certbot_run",
]
