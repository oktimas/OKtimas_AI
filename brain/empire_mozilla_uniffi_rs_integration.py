"""UniFFI integration for OKTIMAS (2015/550) — rust-ecosystem.

Upstream : https://github.com/mozilla/uniffi-rs
License  : MPL-2.0
Tier     : native-offline
Ops      : demo | rust_crate_plan | rust_feature_check | rust_build_budget

What OKTIMAS does with it: Generates foreign-language bindings for Rust libraries.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 2015, 'slug': 'mozilla/uniffi-rs', 'name': 'UniFFI', 'license': 'MPL-2.0', 'domain': 'rust-ecosystem', 'summary': 'Generates foreign-language bindings for Rust libraries.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MPL-2.0 (read from LICENSE)'}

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


def is_mozilla_uniffi_rs_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mozilla_uniffi_rs_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mozilla_uniffi_rs_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mozilla_uniffi_rs_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mozilla_uniffi_rs_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mozilla_uniffi_rs_available",
    "mozilla_uniffi_rs_get_info",
    "mozilla_uniffi_rs_memory_add",
    "mozilla_uniffi_rs_memory_search",
    "mozilla_uniffi_rs_run",
]
