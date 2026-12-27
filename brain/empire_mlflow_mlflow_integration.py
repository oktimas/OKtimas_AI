"""mlflow integration for OKTIMAS (3320/550) — training-systems.

Upstream : https://github.com/mlflow/mlflow
License  : Apache-2.0
Tier     : native-offline
Ops      : demo | config_review | train_plan | parallel_plan

What OKTIMAS does with it: MLflow tracking, model registry and packaging

House implementation only.  The algorithm behind each op is written from the
upstream paper / public API contract in brain/reasoning_impl + domain_impl + specialized_impl.py; no upstream source
is copied, so the only obligation is this attribution.
"""

from __future__ import annotations

from brain import empire_repos as _er
from brain import repo_bridge as _rb

SPEC = {'num': 3320, 'slug': 'mlflow/mlflow', 'name': 'mlflow', 'license': 'Apache-2.0', 'domain': 'training-systems', 'summary': 'MLflow tracking, model registry and packaging', 'link_status': 'ok', 'license_verified': True, 'license_detail': 'Apache-2.0 (read from LICENSE.txt)'}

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


def is_mlflow_mlflow_available() -> bool:
    """Native offline implementation — always available, needs no upstream install."""
    return True


def mlflow_mlflow_get_info() -> dict:
    """Discovery payload used by the registry and by the agent."""
    return dict(INFO)


def mlflow_mlflow_memory_add(text: str, namespace: str = "") -> str:
    """Store one artefact (trace, config, result) for this repo's namespace."""
    return _rb.memory_add(SLUG_ID, text, namespace)


def mlflow_mlflow_memory_search(query: str, namespace: str = "", k: int = 3) -> list:
    """Retrieve stored artefacts relevant to the query."""
    return _rb.memory_search(SLUG_ID, query, namespace, k)


def mlflow_mlflow_run(op: str = "demo", **kwargs) -> dict:
    """Run any capability of this integration (see INFO["ops"])."""
    return _er.run_op(SPEC, op, **kwargs)


__all__ = [
    "SPEC",
    "SLUG",
    "SLUG_ID",
    "INFO",
    "is_mlflow_mlflow_available",
    "mlflow_mlflow_get_info",
    "mlflow_mlflow_memory_add",
    "mlflow_mlflow_memory_search",
    "mlflow_mlflow_run",
]
