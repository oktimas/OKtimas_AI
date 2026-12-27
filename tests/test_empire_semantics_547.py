"""Value-level invariants for the domains added by Hassan's 547 list.

`scripts/empire_invariants.py` loads `CHECKS` from every table listed in its
`TABLES` tuple; this is the table for `catalog-registry` and
`3d-reconstruction`.  Each entry is (payload, invariant) and the invariant must
hold on the real op output — no mocks, no shape-only checks.
"""
from __future__ import annotations

CATALOG = [
    {"name": "Public APIs", "description": "free APIs for developers",
     "url": "https://example.org/public-apis", "tags": ["api", "free"]},
    {"name": "Awesome Rust", "description": "curated rust crates",
     "url": "https://example.org/awesome-rust", "tags": ["rust"]},
]

CHECKS: dict = {
    "catalog_search": (
        {"entries": CATALOG, "query": "free api for developers", "k": 3,
         "tags": ["api"]},
        lambda r: len(r["results"]) == 1
                  and r["results"][0]["name"] == "Public APIs"
                  and r["results"][0]["score"] >= 1.0
                  and r["matches"] == 1
                  and r["searched"] == 2),
    "catalog_entry": (
        {"name": "Public APIs", "description": "free APIs",
         "url": "https://example.org", "license": "MIT",
         "tags": ["api", "free"], "category": "dev"},
        lambda r: r["ok"] is True and r["entry"]["slug"] == "public-apis"
                  and r["entry"]["tags"] == ["api", "free"]
                  and r["warnings"] == []),
    "catalog_audit": (
        {"entries": [{"name": "A", "url": "https://a.example"},
                     {"name": "A", "url": "https://a.example/"},
                     {"name": "B", "url": "http://b.example"}],
         "required": ["name", "url"]},
        lambda r: r["entries"] == 3 and r["duplicate_names"] == ["a"]
                  and r["duplicate_urls"] and r["insecure_urls"] == ["B"]
                  and r["issues"] == 3 and 0.0 <= r["clean_ratio"] < 1.0),
    "scene_plan": (
        {"images": 24, "method": "gaussian_splatting", "quality": "balanced",
         "gpu_mb": 8192},
        lambda r: r["ok"] is True and r["images"] == 24
                  and r["estimated_minutes"] == 28.8
                  and r["gpu_memory_mb"] == 6144 and len(r["steps"]) == 5
                  and r["warnings"] == []),
    "splat_budget": (
        {"gaussians": 2000000, "bytes_per_gaussian": 236, "budget_mb": 8192,
         "target_fps": 60},
        lambda r: r["memory_mb"] == round(2000000 * 236 / (1024 * 1024), 1)
                  and r["max_gaussians_for_budget"] == int(8192 * 1024 * 1024 / 236)
                  and r["headroom_mb"] > 0 and r["estimated_fps"] > 0
                  and r["advice"]),
    "camera_plan": (
        {"views": 36, "radius": 2.0, "height": 0.0, "mode": "orbit",
         "fov_deg": 50},
        lambda r: r["views"] == 36 and r["step_deg"] == 10.0
                  and len(r["positions"]) == 12
                  and r["angular_overlap"] == 1.0 and r["warnings"] == []),
}

__all__ = ["CHECKS"]
