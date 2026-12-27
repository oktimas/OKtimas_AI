"""salesforce/CodeT5 integration for OKTIMAS (6886/550) — code-intel.

Upstream : https://github.com/salesforce/CodeT5
License  : BSD-3-Clause
Tier     : native-offline
Ops      : demo | symbol_index | refs | ast_query | rewrite_plan | lsp_capabilities | code_search

What OKTIMAS does with it: Codet5 (salesforce) — code-model integration plans, context-window checks and token budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 6886, 'slug': 'salesforce/CodeT5', 'name': 'salesforce/CodeT5', 'license': 'BSD-3-Clause', 'domain': 'code-intel', 'summary': 'Codet5 (salesforce) — code-model integration plans, context-window checks and token budgets.', 'link_status': 'archived', 'license_verified': True, 'license_detail': 'BSD-3-Clause (read from LICENSE.txt)'}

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


def is_salesforce_codet5_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def salesforce_codet5_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def salesforce_codet5_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def salesforce_codet5_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def salesforce_codet5_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_salesforce_codet5_available",
    "salesforce_codet5_get_info",
    "salesforce_codet5_memory_add",
    "salesforce_codet5_memory_search",
    "salesforce_codet5_run",
]
