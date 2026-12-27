"""paraswap-dex-lib integration for OKTIMAS (4515/550) — blockchain-defi.

Upstream : https://github.com/VeloraDEX/paraswap-dex-lib
License  : GPL-3.0
Tier     : native-offline
Ops      : demo | chain_contract_plan | abi_check | gas_budget

What OKTIMAS does with it: paraswap-dex-lib (VeloraDEX) — contract/deployment plans, ABI/invariant checks and gas budgets.

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 4515, 'slug': 'VeloraDEX/paraswap-dex-lib', 'name': 'paraswap-dex-lib', 'license': 'GPL-3.0', 'domain': 'blockchain-defi', 'summary': 'paraswap-dex-lib (VeloraDEX) — contract/deployment plans, ABI/invariant checks and gas budgets.', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'GPL-3.0 (read from LICENSE)'}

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


def is_veloradex_paraswap_dex_lib_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def veloradex_paraswap_dex_lib_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def veloradex_paraswap_dex_lib_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def veloradex_paraswap_dex_lib_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def veloradex_paraswap_dex_lib_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_veloradex_paraswap_dex_lib_available",
    "veloradex_paraswap_dex_lib_get_info",
    "veloradex_paraswap_dex_lib_memory_add",
    "veloradex_paraswap_dex_lib_memory_search",
    "veloradex_paraswap_dex_lib_run",
]
