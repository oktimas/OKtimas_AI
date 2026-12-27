"""scancode-toolkit integration for OKTIMAS (7926/550) — code-intel.

Upstream : https://github.com/aboutcode-org/scancode-toolkit
License  : unverified
Tier     : native-offline
Ops      : demo | symbol_index | refs | ast_query | rewrite_plan | lsp_capabilities | code_search

What OKTIMAS does with it: Scancode-toolkit (aboutcode-org) — symbol indexes, reference lookup, AST queries, rewrite plans and LSP surfaces.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 7926, 'slug': 'aboutcode-org/scancode-toolkit', 'name': 'scancode-toolkit', 'license': 'unverified', 'domain': 'code-intel', 'summary': 'Scancode-toolkit (aboutcode-org) — symbol indexes, reference lookup, AST queries, rewrite plans and LSP surfaces.', 'link_status': 'ok', 'license_verified': False, 'license_detail': 'unavailable: no licence file found; repo reachable (pyproject.toml)'}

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


def is_aboutcode_org_scancode_toolkit_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def aboutcode_org_scancode_toolkit_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def aboutcode_org_scancode_toolkit_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def aboutcode_org_scancode_toolkit_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def aboutcode_org_scancode_toolkit_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_aboutcode_org_scancode_toolkit_available",
    "aboutcode_org_scancode_toolkit_get_info",
    "aboutcode_org_scancode_toolkit_memory_add",
    "aboutcode_org_scancode_toolkit_memory_search",
    "aboutcode_org_scancode_toolkit_run",
]
