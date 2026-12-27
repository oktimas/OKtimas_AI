"""watchfiles integration for OKTIMAS (1574/550) — async-runtime.

Upstream : https://github.com/samuelcolvin/watchfiles
License  : MIT
Tier     : native-offline
Ops      : demo | watch_plan | concurrency_plan | progress_plan | file_watch_plan

What OKTIMAS does with it: Rust-backed file watching with debounced change batches.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 1574, 'slug': 'samuelcolvin/watchfiles', 'name': 'watchfiles', 'license': 'MIT', 'domain': 'async-runtime', 'summary': 'Rust-backed file watching with debounced change batches.', 'extra_ops': ['watch_plan'], 'link_status': 'ok', 'license_verified': True, 'license_detail': 'MIT (read from LICENSE)'}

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


def is_samuelcolvin_watchfiles_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def samuelcolvin_watchfiles_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def samuelcolvin_watchfiles_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def samuelcolvin_watchfiles_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def samuelcolvin_watchfiles_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_samuelcolvin_watchfiles_available",
    "samuelcolvin_watchfiles_get_info",
    "samuelcolvin_watchfiles_memory_add",
    "samuelcolvin_watchfiles_memory_search",
    "samuelcolvin_watchfiles_run",
]
