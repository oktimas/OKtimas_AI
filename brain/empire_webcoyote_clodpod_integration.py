"""Clodpod integration for OKTIMAS (6753/550) — post-training-rl.

Upstream : https://github.com/webcoyote/clodpod
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | config_review | train_plan | loss | dataset_audit | grpo

What OKTIMAS does with it: Run AI agents isolated inside an macOS virtual machine. Configured to run Claude Code, OpenAI Codex, Cursor Agent, Google Gemini.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6753, 'slug': 'webcoyote/clodpod', 'name': 'Clodpod', 'license': 'Apache-2.0', 'domain': 'post-training-rl', 'summary': 'Run AI agents isolated inside an macOS virtual machine. Configured to run Claude Code, OpenAI Codex, Cursor Agent, Google Gemini.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_webcoyote_clodpod_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def webcoyote_clodpod_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def webcoyote_clodpod_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def webcoyote_clodpod_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def webcoyote_clodpod_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_webcoyote_clodpod_available",
    "webcoyote_clodpod_get_info",
    "webcoyote_clodpod_memory_add",
    "webcoyote_clodpod_memory_search",
    "webcoyote_clodpod_run",
]
