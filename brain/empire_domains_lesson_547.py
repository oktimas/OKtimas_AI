"""New domain vocabulary introduced by Hassan's fourth repo list.

Only two domains are new; everything else in the 547 list reuses the existing
vocabulary (`model-family`, `learning-science`, `dev-toolchain`, ...), which is
why this module is small.  `brain.empire_repos` merges it with `setdefault`, so
an op that already exists is never redefined.
"""
from __future__ import annotations

from typing import Dict, List

DOMAIN_OPS: Dict[str, List[str]] = {
    "catalog-registry": ["catalog_search", "catalog_entry", "catalog_audit"],
    "3d-reconstruction": ["scene_plan", "splat_budget", "camera_plan"],
}

OP_IMPL: Dict[str, str] = {
    "catalog_search": "empire_impl_lesson_547:catalog_search",
    "catalog_entry": "empire_impl_lesson_547:catalog_entry",
    "catalog_audit": "empire_impl_lesson_547:catalog_audit",
    "scene_plan": "empire_impl_lesson_547:scene_plan",
    "splat_budget": "empire_impl_lesson_547:splat_budget",
    "camera_plan": "empire_impl_lesson_547:camera_plan",
}

OP_PARAMS: Dict[str, List[str]] = {
    "catalog_search": ["entries", "query", "k", "tags"],
    "catalog_entry": ["name", "description", "url", "license", "tags", "category"],
    "catalog_audit": ["entries", "required"],
    "scene_plan": ["images", "method", "quality", "gpu_mb"],
    "splat_budget": ["gaussians", "bytes_per_gaussian", "budget_mb", "target_fps"],
    "camera_plan": ["views", "radius", "height", "mode", "fov_deg"],
}

__all__ = ["DOMAIN_OPS", "OP_IMPL", "OP_PARAMS"]
