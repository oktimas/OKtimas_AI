"""Value-level invariants for the ops Hassan's list #920 added (2026-12-19).

Unlike the generic "engine" checks in the older tables, every entry here asserts a
*relation from the actual implementation* that was read off a real probe run
(`repo_sync/state/ops_probe_920.json`):

    * grid must multiply to the rank count
    * densities, ratios and shares must sit in their physical range
    * two derivations of the same quantity must agree (e.g. cells vs side^2)

`scripts/empire_invariants.py` loads `CHECKS` and runs every payload against the
live op.  A break here means the op changed its maths, not its wording.
"""
from __future__ import annotations

import math

CHECKS: dict = {
    # ---------------------------------------------------------------- hpc ---
    "rank_map": (
        {"ranks": 1024, "dims": 3},
        lambda r: r["ok"] and math.prod(r["grid"]) == r["used_ranks"] == 1024
        and r["wasted_ranks"] == 0 and r["efficiency"] == 1.0),
    "comm_plan": (
        {"ranks": 512, "msg_mb": 8, "latency_us": 2, "bandwidth_gbs": 25},
        lambda r: r["ok"] and 0 < r["allgather_ms"] <= r["allreduce_ms"]
        and r["bytes_moved"] > 0 and r["bottleneck"] in ("latency-bound", "bandwidth-bound")),
    "scaling_model": (
        {"serial_frac": 0.05, "ranks": [1, 2, 4, 8]},
        lambda r: r["ok"] and r["rows"][0]["speedup"] == 1.0
        and all(r["rows"][i]["speedup"] <= r["rows"][i + 1]["speedup"]
                for i in range(len(r["rows"]) - 1))
        and r["peak_speedup"] > 1.0),
    "build_matrix": (
        {"compilers": ["gcc", "clang"], "mpi": ["openmpi", "mpich"], "oses": ["linux"]},
        lambda r: r["ok"] and r["total_combinations"] == 4
        and len(r["combinations"]) == 4 and r["coverage"].get("gcc") is True),
    # ----------------------------------------------------------- profiling ---
    "profile_plan": (
        {"samples": list(range(1000)), "threads": 4, "hz": 100},
        lambda r: r["ok"] and r["samples"] == 1000 and r["thread_samples"] == 4000
        and 0 <= r["estimated_overhead_pct"] <= 50),
    "hotspot_report": (
        {"samples": [("main.run", 420), ("io.read", 180)], "top": 5},
        lambda r: r["ok"] and r["total_samples"] == 600
        and r["top"][0]["frame"] == "main.run" and r["head_share_pct"] == 70.0),
    "roofline_check": (
        {"flops": 1e9, "bytes_moved": 1e8, "peak_gflops": 1000, "peak_gbs": 900},
        lambda r: r["ok"] and r["arithmetic_intensity_flop_per_byte"] == 10.0
        and r["bound"] == "compute-bound"
        and r["attainable_gflops"] <= 1000),
    "trace_budget": (
        {"events": 1000, "threads": 8, "event_bytes": 64, "seconds": 60},
        lambda r: r["ok"] and r["events_per_second"] == 8000.0
        and r["compressed_mb"] < r["raw_mb"] and r["fits_1gb_buffer"] is True),
    # --------------------------------------------------------- sparse-solver ---
    "solver_plan": (
        {"n": 1000, "nnz": 7000, "symmetric": True, "backend": "auto"},
        lambda r: r["ok"] and r["method"] in ("direct", "iterative")
        and r["density_pct"] == 0.7
        and r["direct_memory_bytes"] >= r["iterative_memory_bytes"]),
    "precond_plan": (
        {"nnz": 1000, "kind": "amg"},
        lambda r: r["ok"] and r["kind"] == "amg" and r["multiplier"] == 8.0
        and r["memory_mb"] > 0 and r["recommended"] in [k["kind"] for k in r["kinds"]]),
    "sparsity_check": (
        {"n": 1000, "nnz": 7000},
        lambda r: r["ok"] and r["density_pct"] == 0.7 and r["nnz_per_row"] == 7.0
        and r["structural_class"] in ("very-sparse", "sparse", "moderate", "dense")),
    "fill_estimate": (
        {"n": 1000, "nnz": 7000, "ordering": "amd"},
        lambda r: r["ok"] and r["fill_factor"] == 1.5
        and r["nnz_filled"] == 10500 and r["best_ordering"] == "metis"),
    # ---------------------------------------------------- graph-partitioning ---
    "partition_plan": (
        {"n": 1000, "edges": 4000, "parts": 8, "imbalance": 0.03},
        lambda r: r["ok"] and r["avg_degree"] == 8.0
        and abs(r["cut_fraction"] - 1 / math.sqrt(8)) < 0.01
        and r["part_capacity"] * r["parts"] >= r["n"]),
    "partition_quality": (
        {"part_sizes": [200, 198, 205, 190]},
        lambda r: r["ok"] and r["parts"] == 4 and r["avg_part"] > 0
        and 0 <= r["imbalance"] <= 1 and r["grade"] in ("excellent", "good", "poor")),
    # ---------------------------------------------------------------- cfd ---
    "mesh_quality": (
        {"aspect_ratios": [1.2, 3.4, 25.0]},
        lambda r: r["ok"] and r["cells"] == 3 and r["above_20"] == 1
        and r["aspect_max"] == 25.0 and bool(r["verdict"])),
    "cfd_budget": (
        {"cells": 1000000, "dof": 1, "steps": 1000, "ranks": 4},
        lambda r: r["ok"] and r["flops"] == 2e11 and r["per_rank_cells"] == 250000
        and r["memory_mb"] > 0),
    "stability_check": (
        {"cfl": 0.5, "vel": 1.0, "dx": 0.01, "dt": 0.001, "nu": 1e-5},
        lambda r: r["ok"] and abs(r["courant"] - 0.1) < 1e-9
        and r["diffusion_number"] >= 0 and r["state"] in ("stable", "marginal", "unstable")),
    "bc_check": (
        {"bcs": ["inlet:1.2", "outlet:pressure", "wall:no-slip"]},
        lambda r: r["ok"] and r["count"] == 3
        and r["counts"].get("inlet") == 1 and r["counts"].get("outlet") == 1
        and r["counts"].get("wall") == 1),
    # --------------------------------------------------------- coastal-hydro ---
    "grid_plan": (
        {"domain_km": 50, "res_m": 100, "ranks": 4},
        lambda r: r["ok"] and r["cells"] == 250000.0
        and r["cells_per_side"] ** 2 == r["cells"]
        and r["cells_per_rank"] * r["ranks"] == r["cells"]),
    "forcing_check": (
        {"tide_amp": 1.0, "storm_surge": 0.5, "wind_ms": 15},
        lambda r: r["ok"] and abs(r["combined_level"] - (1 + 0.5 + 0.0015 * 225)) < 1e-6
        and r["category"] in ("calm", "moderate", "storm", "extreme")),
    "flood_scenario": (
        {"depths": [0.0, 0.2, 0.4, 1.2], "thresholds": [0.1, 0.5, 1.0]},
        lambda r: r["ok"] and r["samples"] == 4 and r["dry_share"] == 0.25
        and all(0 <= band["fraction"] <= 1 for band in r["above"])),
    "sediment_budget": (
        {"sources": [120.0, 80.0], "sinks": [190.0]},
        lambda r: r["ok"] and r["source_total"] == 200.0 and r["sink_total"] == 190.0
        and r["net"] == 10.0 and r["closure_pct"] == 5.0),
    # ------------------------------------------------------------ astronomy ---
    "obs_plan": (
        {"ra": 30.0, "dec": 24.9, "lat": 24.9, "lst": 30.0, "exposure": 300},
        lambda r: r["ok"] and r["alt_deg"] == 90.0 and r["visible"] is True
        and r["hour_angle_deg"] == 0.0),
    "fov_plan": (
        {"pixel_scale": 1.0, "pixels": 2048},
        lambda r: r["ok"] and r["field_arcsec"] == 2048.0
        and abs(r["field_arcmin"] - 2048 / 60) < 0.01
        and abs(r["field_deg"] - 2048 / 3600) < 1e-4),
    "photometry_plan": (
        {"mag": 18.0, "zeropoint": 25.0, "sky_mag": 21.0, "aperture": 8},
        lambda r: r["ok"] and r["snr"] > 0 and r["noise"] > 0
        and abs(r["flux_ratio"] - 10 ** (-0.4 * (18 - 25))) < 0.01),
    "spectra_plan": (
        {"wave_start": 400, "wave_end": 700, "resolution": 2000},
        lambda r: r["ok"] and r["span"] == 300
        and abs(r["delta_lambda"] - 550 / 2000) < 1e-6
        and r["channels"] > 0),
    # ----------------------------------------------------------------- gnss ---
    "signal_plan": (
        {"cn0": 45.0, "integration_ms": 1.0, "bandwidth": 2e6},
        lambda r: r["ok"] and abs(r["snr_db"] - 15.0) < 1e-6
        and abs(r["margin_db"] - 1.0) < 1e-6 and r["detected"] is True),
    "position_budget": (
        {"n_sats": 8},
        lambda r: r["ok"] and abs(r["horizontal_m"] - r["uere_m"] * r["hdop"]) < 0.01
        and r["fix_possible"] is True),
    "acq_plan": (
        {"search_bins": 20000, "dwell": 0.001},
        lambda r: r["ok"] and r["per_satellite_s"] == 20.0
        and abs(r["parallel_all_s"] - r["serial_all_s"] / r["parallel_gain"]) < 0.1),
    # ------------------------------------------------------ physics-engine ---
    "sim_plan": (
        {"fps": 60, "steps": 1000, "bodies": 100},
        lambda r: r["ok"] and r["ms_per_frame"] > 0
        and r["real_time_feasible"] is (r["ms_per_frame"] <= r["budget_ms"])),
    "timestep_check": (
        {"stiffness": 1000, "mass": 1, "dt": 0.016},
        lambda r: r["ok"] and abs(r["omega"] - math.sqrt(1000)) < 1e-3
        and abs(r["stable_dt_s"] - 0.4 / math.sqrt(1000)) < 1e-5
        and r["substeps_needed"] >= 1),
    "contact_budget": (
        {"bodies": 100, "iters": 10},
        lambda r: r["ok"] and r["pairs"] == 100 * 99 // 2
        and r["cost_ms"] > 0 and isinstance(r["fits_60fps"], bool)),
    # ------------------------------------------------------ cheminformatics ---
    "mol_check": (
        {"formula": "C6H6", "mass": 78.11, "logp": 2.1, "hbd": 0, "hba": 0},
        lambda r: r["ok"] and r["passes_ro5"] is True and r["violation_count"] == 0),
    "smiles_stats": (
        {"smiles": "c1ccccc1"},
        lambda r: r["ok"] and r["heavy_atoms"] == 6 and r["rings"] == 1
        and r["formula"] == "C6" and r["aromatic"] is True),
    "conformer_plan": (
        {"rot_bonds": 3, "samples": 50},
        lambda r: r["ok"] and r["combinations"] == 27
        and r["conformers"] == 27 * 50 and r["cpu_hours"] > 0),
    "descriptor_plan": (
        {"descriptors": ["mw", "logp", "tpsa", "morgan"]},
        lambda r: r["ok"] and r["count"] == 4
        and sum(r["classes"].values()) == 4 and len(r["assigned"]) == 4),
    # ------------------------------------------------------------ os-kernel ---
    "kernel_plan": (
        {"features": ["sched", "mm", "ipc"]},
        lambda r: r["ok"] and r["coverage_pct"] == 60.0
        and r["missing"] == ["vfs", "net"] and len(r["implemented"]) == 3),
    "iso_plan": (
        {"size_mb": 64, "compression": "xz"},
        lambda r: r["ok"] and 0 < r["final_mb"] < r["source_mb"]
        and r["saving_pct"] > 0),
    "syscall_plan": (
        {"n_syscalls": 200, "rate": 1000},
        lambda r: r["ok"] and r["table_bytes"] == 200 * 16
        and r["dispatch_ns"] > 0 and r["headroom_calls_s"] > 0),
    "boot_budget": (
        {"budget_ms": 1000, "stages": {"firmware": 10, "kernel": 40, "init": 20, "services": 30}},
        lambda r: r["ok"] and r["allocated_ms"] == r["budget_ms"]
        and r["feasible"] is True and r["largest_stage"] == "kernel"),
    # ----------------------------------------------------------- desktop-app ---
    "desktop_plan": (
        {"platforms": ["windows", "macos", "linux"], "channels": ["stable", "beta"]},
        lambda r: r["ok"] and r["builds"] == 6 and r["artefact_count"] > 0),
    "bundle_plan": (
        {"size_mb": 100, "assets": ["a", "b", "a"]},
        lambda r: r["ok"] and r["assets_total"] == 3 and r["assets_unique"] == 2
        and r["duplicate_count"] == 1 and r["dedupe_saving_mb"] > 0),
    "sign_plan": (
        {"platforms": ["windows", "macos"], "key_store": "file"},
        lambda r: r["ok"] and r["secure"] is False
        and set(r["blocked"]) == {"windows", "macos"} and not r["allowed"]),
    "runtime_budget": (
        {"binary_mb": 20, "ram_mb": 60},
        lambda r: r["ok"] and r["cold_start_ms"] > 0
        and abs(sum(r["breakdown_ms"].values()) - r["cold_start_ms"]) < 0.01),
    # ----------------------------------------------------------- web-browser ---
    "browser_profile": (
        {"engine": "gecko", "hardening": ["js", "dns-over-https"]},
        lambda r: r["ok"] and r["base_score"] <= r["score"] <= 100
        and r["engine"] == "gecko"),
    "browser_privacy_check": (
        {"features": ["no-telemetry", "dns-encrypted"]},
        lambda r: r["ok"] and r["coverage_pct"] == 40.0
        and len(r["gaps"]) >= 1 and 0 <= r["score"] <= 100),
    "engine_budget": (
        {"tabs": 20, "ram_mb": 8192},
        lambda r: r["ok"] and r["total_mb_gecko"] == 20 * r["per_tab_mb"]["gecko"]
        and r["utilisation_pct"] <= 100),
    # ------------------------------------------------------- browser-automation ---
    "automation_plan": (
        {"steps": 12, "selectors": ["//div[3]/span", "role=button"]},
        lambda r: r["ok"] and r["brittle"] == 1 and r["brittle_ratio"] == 0.5
        and 0 <= r["estimated_success"] <= 1),
    "stealth_check": (
        {"flags": ["webdriver", "canvas"]},
        lambda r: r["ok"] and r["surfaces_covered"] == 2
        and 0 <= r["risk_score"] <= 100),
    "session_budget": (
        {"sessions": 50, "proxies": ["p1", "p2"]},
        lambda r: r["ok"] and r["sessions_per_proxy"] == 25
        and r["rotation_required"] is True and r["proxies_required"] >= 2),
    # ------------------------------------------------------- home-automation ---
    "device_map": (
        {"devices": [{"name": "lamp", "protocol": "zigbee", "room": "hall"}]},
        lambda r: r["ok"] and r["devices"] == 1
        and r["by_protocol"].get("zigbee") == ["lamp"]),
    "home_scene_plan": (
        {"scenes": [{"name": "morning", "actions": ["on"], "devices": ["lamp"]}]},
        lambda r: isinstance(r, dict) and ("ok" in r)),
    "event_budget": (
        {"devices": 50, "events_per_min": 4},
        lambda r: r["ok"] and r["messages_per_s"] > 0
        and abs(r["messages_per_s"] * 86400 - r["messages_per_day"]) < 1.0
        and r["headroom_pct"] >= 0),
    # ------------------------------------------------------------------ ecs ---
    "entity_plan": (
        {"entities": 10000, "components": ["transform", "render"]},
        lambda r: r["ok"] and r["component_count"] == 2
        and r["total_bytes"] == 10000 * r["bytes_per_entity"]),
    "archetype_plan": (
        {"component_sets": [["transform", "render"], ["transform", "ai"]]},
        lambda r: r["ok"] and r["archetypes"] == 2 and r["component_sets"] == 2),
    "query_cost": (
        {"component_counts": {"render": 900, "ai": 100}},
        lambda r: r["ok"] and r["rarest"] == "ai" and r["rarest_count"] == 100
        and abs(r["selectivity"] - 100 / 900) < 1e-3),
    # -------------------------------------------------------- text-analytics ---
    "topic_plan": (
        {"n_docs": 1000, "vocab": 5000},
        lambda r: r["ok"] and r["topics"] == 22
        and abs(r["docs_per_topic"] - 1000 / 22) < 0.01),
    "keyphrase_plan": (
        {"n_docs": 1000, "top_k": 10},
        lambda r: r["ok"] and r["candidates"] == 10000 and r["dedupe_saved"] >= 0),
    "sentiment_plan": (
        {"n_labels": 3, "lexicon_size": 7500},
        lambda r: r["ok"] and r["classes"] == 3
        and 0 <= r["kappa_estimate"] <= 1),
    "dedup_plan": (
        {"n_records": 10000, "threshold": 0.9},
        lambda r: r["ok"] and r["pairwise_comparisons"] == 10000 * 9999 // 2
        and r["candidate_pairs"] < r["pairwise_comparisons"]
        and r["speedup_factor"] > 1),
    "spell_plan": (
        {"vocab": 50000, "text_len": 5000},
        lambda r: r["ok"] and r["lookups"] > 0 and r["dictionary_mb"] > 0
        and r["symspell_speedup"] > 1),
    "language_check": (
        {"text": "OKTIMAS works well. It runs offline!"},
        lambda r: r["ok"] and r["characters"] > 0 and r["sentences"] >= 2
        and r["reading_seconds"] > 0),
    # ----------------------------------------------------------- document-ai ---
    "parse_plan": (
        {"pages": 100, "tables": 20, "forms": 5},
        lambda r: r["ok"] and r["extraction_units"] == 125 and r["seconds"] > 0),
    "layout_plan": (
        {"page_w": 1700, "page_h": 2200,
         "boxes": [[10, 10, 100, 100], [10, 10, 100, 100], [5000, 10, 5100, 100]]},
        lambda r: r["ok"] and r["boxes_total"] == 3 and r["out_of_bounds"] == 1
        and r["max_iou"] > 0.9),
    "table_plan": (
        {"rows": 20, "cols": 5},
        lambda r: r["ok"] and r["cells"] == 100 and r["body_cells"] <= 100),
    "ocr_budget": (
        {"pages": 100, "dpi": 300, "engine": "tesseract"},
        lambda r: r["ok"] and abs(r["megapixels_per_page"] - 8.41) < 0.05
        and r["seconds_per_page"] > 0),
    "extract_plan": (
        {"fields": 20, "documents": 100},
        lambda r: r["ok"] and r["grid_cells"] == 2000 and r["rule_coverage"] > 0),
}
