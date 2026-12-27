"""Jules integration for OKTIMAS (3763/550) — interpretability.

Upstream : https://github.com/gemini-cli-extensions/jules
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | score | compare | compress

What OKTIMAS does with it: A Gemini CLI extension that allows you to use the Gemini CLI to orchestrate the Jules asynchronous agent to perform coding tasks like bug fixing, refactoring, and dependency updates.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3763, 'slug': 'gemini-cli-extensions/jules', 'name': 'Jules', 'license': 'Apache-2.0', 'domain': 'interpretability', 'summary': 'A Gemini CLI extension that allows you to use the Gemini CLI to orchestrate the Jules asynchronous agent to perform coding tasks like bug fixing, refactoring, and dependency updates.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache License 2.0'}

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


def is_gemini_cli_extensions_jules_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def gemini_cli_extensions_jules_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def gemini_cli_extensions_jules_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def gemini_cli_extensions_jules_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def gemini_cli_extensions_jules_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_gemini_cli_extensions_jules_available",
    "gemini_cli_extensions_jules_get_info",
    "gemini_cli_extensions_jules_memory_add",
    "gemini_cli_extensions_jules_memory_search",
    "gemini_cli_extensions_jules_run",
]
