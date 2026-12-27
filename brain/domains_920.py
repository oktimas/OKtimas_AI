"""Domain + op vocabulary for Hassan's seventh list (#1-#920, 2026-12-10).

This batch is the scientific-computing / systems layer of the empire: HPC
runtimes and profilers, sparse solvers and partitioners, CFD and coastal
hydrodynamics, weather/climate/astronomy stacks, cheminformatics and molecular
dynamics, physics engines, operating-system research, desktop/web products,
home automation, and document/text intelligence.

Nothing here redefines what an earlier wave already owns: every mapping is
merged with ``setdefault`` by ``brain.empire_repos``.  The three implementation
modules are disjoint so parallel sessions never collide:

    b920_impl_science   hpc, sparse-solver, graph-partitioning, cfd,
                        coastal-hydro, astronomy, gnss, physics-engine,
                        cheminformatics
    b920_impl_systems   os-kernel, desktop-app, web-browser, browser-automation,
                        home-automation, ecs
    b920_impl_docs      text-analytics, document-ai
"""
from __future__ import annotations

from typing import Dict, List

DOMAIN_OPS: Dict[str, List[str]] = {
    # --- science ---------------------------------------------------------- #
    "hpc": ["rank_map", "comm_plan", "scaling_model", "build_matrix"],
    "profiling": ["profile_plan", "hotspot_report", "roofline_check", "trace_budget"],
    "sparse-solver": ["solver_plan", "precond_plan", "sparsity_check", "fill_estimate"],
    "graph-partitioning": ["partition_plan", "partition_quality"],
    "cfd": ["mesh_quality", "cfd_budget", "stability_check", "bc_check"],
    "coastal-hydro": ["grid_plan", "forcing_check", "flood_scenario", "sediment_budget"],
    "astronomy": ["obs_plan", "fov_plan", "photometry_plan", "spectra_plan"],
    "gnss": ["signal_plan", "position_budget", "acq_plan"],
    "physics-engine": ["sim_plan", "timestep_check", "contact_budget"],
    "cheminformatics": ["mol_check", "smiles_stats", "conformer_plan", "descriptor_plan"],
    # --- systems --------------------------------------------------------- #
    "os-kernel": ["kernel_plan", "iso_plan", "syscall_plan", "boot_budget"],
    "desktop-app": ["desktop_plan", "bundle_plan", "sign_plan", "runtime_budget"],
    "web-browser": ["browser_profile", "browser_privacy_check", "engine_budget"],
    "browser-automation": ["automation_plan", "stealth_check", "session_budget"],
    "home-automation": ["device_map", "home_scene_plan", "event_budget"],
    "ecs": ["entity_plan", "archetype_plan", "query_cost"],
    # --- text / documents ------------------------------------------------ #
    "text-analytics": ["topic_plan", "keyphrase_plan", "sentiment_plan", "dedup_plan",
                       "spell_plan", "language_check"],
    "document-ai": ["parse_plan", "layout_plan", "table_plan", "ocr_budget",
                    "extract_plan"],
}

OP_IMPL: Dict[str, str] = {
    # hpc
    "rank_map": "b920_impl_science:rank_map",
    "comm_plan": "b920_impl_science:comm_plan",
    "scaling_model": "b920_impl_science:scaling_model",
    "build_matrix": "b920_impl_science:build_matrix",
    # profiling
    "profile_plan": "b920_impl_profiling:profile_plan",
    "hotspot_report": "b920_impl_profiling:hotspot_report",
    "roofline_check": "b920_impl_profiling:roofline_check",
    "trace_budget": "b920_impl_profiling:trace_budget",
    # sparse-solver
    "solver_plan": "b920_impl_science:solver_plan",
    "precond_plan": "b920_impl_science:precond_plan",
    "sparsity_check": "b920_impl_science:sparsity_check",
    "fill_estimate": "b920_impl_science:fill_estimate",
    # graph-partitioning
    "partition_plan": "b920_impl_science:partition_plan",
    "partition_quality": "b920_impl_science:partition_quality",
    # cfd
    "mesh_quality": "b920_impl_science:mesh_quality",
    "cfd_budget": "b920_impl_science:cfd_budget",
    "stability_check": "b920_impl_science:stability_check",
    "bc_check": "b920_impl_science:bc_check",
    # coastal-hydro
    "grid_plan": "b920_impl_science:grid_plan",
    "forcing_check": "b920_impl_science:forcing_check",
    "flood_scenario": "b920_impl_science:flood_scenario",
    "sediment_budget": "b920_impl_science:sediment_budget",
    # astronomy
    "obs_plan": "b920_impl_science:obs_plan",
    "fov_plan": "b920_impl_science:fov_plan",
    "photometry_plan": "b920_impl_science:photometry_plan",
    "spectra_plan": "b920_impl_science:spectra_plan",
    # gnss
    "signal_plan": "b920_impl_science:signal_plan",
    "position_budget": "b920_impl_science:position_budget",
    "acq_plan": "b920_impl_science:acq_plan",
    # physics-engine
    "sim_plan": "b920_impl_science:sim_plan",
    "timestep_check": "b920_impl_science:timestep_check",
    "contact_budget": "b920_impl_science:contact_budget",
    # cheminformatics
    "mol_check": "b920_impl_science:mol_check",
    "smiles_stats": "b920_impl_science:smiles_stats",
    "conformer_plan": "b920_impl_science:conformer_plan",
    "descriptor_plan": "b920_impl_science:descriptor_plan",
    # os-kernel
    "kernel_plan": "b920_impl_systems:kernel_plan",
    "iso_plan": "b920_impl_systems:iso_plan",
    "syscall_plan": "b920_impl_systems:syscall_plan",
    "boot_budget": "b920_impl_systems:boot_budget",
    # desktop-app
    "desktop_plan": "b920_impl_systems:desktop_plan",
    "bundle_plan": "b920_impl_systems:bundle_plan",
    "sign_plan": "b920_impl_systems:sign_plan",
    "runtime_budget": "b920_impl_systems:runtime_budget",
    # web-browser
    "browser_profile": "b920_impl_systems:browser_profile",
    "browser_privacy_check": "b920_impl_systems:browser_privacy_check",
    "engine_budget": "b920_impl_systems:engine_budget",
    # browser-automation
    "automation_plan": "b920_impl_systems:automation_plan",
    "stealth_check": "b920_impl_systems:stealth_check",
    "session_budget": "b920_impl_systems:session_budget",
    # home-automation
    "device_map": "b920_impl_systems:device_map",
    "home_scene_plan": "b920_impl_systems:home_scene_plan",
    "event_budget": "b920_impl_systems:event_budget",
    # ecs
    "entity_plan": "b920_impl_systems:entity_plan",
    "archetype_plan": "b920_impl_systems:archetype_plan",
    "query_cost": "b920_impl_systems:query_cost",
    # text-analytics
    "topic_plan": "b920_impl_docs:topic_plan",
    "keyphrase_plan": "b920_impl_docs:keyphrase_plan",
    "sentiment_plan": "b920_impl_docs:sentiment_plan",
    "dedup_plan": "b920_impl_docs:dedup_plan",
    "spell_plan": "b920_impl_docs:spell_plan",
    "language_check": "b920_impl_docs:language_check",
    # document-ai
    "parse_plan": "b920_impl_docs:parse_plan",
    "layout_plan": "b920_impl_docs:layout_plan",
    "table_plan": "b920_impl_docs:table_plan",
    "ocr_budget": "b920_impl_docs:ocr_budget",
    "extract_plan": "b920_impl_docs:extract_plan",
}

OP_PARAMS: Dict[str, List[str]] = {
    "rank_map": ["ranks", "dims"],
    "comm_plan": ["ranks", "msg_mb", "latency_us", "bandwidth_gbs"],
    "scaling_model": ["serial_frac", "ranks"],
    "build_matrix": ["compilers", "mpi", "oses"],
    "profile_plan": ["samples", "threads", "hz"],
    "hotspot_report": ["samples", "top"],
    "roofline_check": ["flops", "bytes_moved", "peak_gflops", "peak_gbs"],
    "trace_budget": ["events", "threads", "event_bytes", "seconds"],
    "solver_plan": ["n", "nnz", "symmetric", "backend"],
    "precond_plan": ["nnz", "kind"],
    "sparsity_check": ["n", "nnz"],
    "fill_estimate": ["n", "nnz", "ordering"],
    "partition_plan": ["n", "edges", "parts", "imbalance"],
    "partition_quality": ["part_sizes", "cut_edges"],
    "mesh_quality": ["aspect_ratios", "skewness"],
    "cfd_budget": ["cells", "dof", "steps", "ranks"],
    "stability_check": ["cfl", "vel", "dx", "dt", "nu"],
    "bc_check": ["bcs"],
    "grid_plan": ["domain_km", "res_m", "ranks"],
    "forcing_check": ["tide_amp", "storm_surge", "wind_ms"],
    "flood_scenario": ["depths", "thresholds"],
    "sediment_budget": ["sources", "sinks"],
    "obs_plan": ["ra", "dec", "lat", "lst", "exposure"],
    "fov_plan": ["pixel_scale", "pixels"],
    "photometry_plan": ["mag", "zeropoint", "sky_mag", "aperture"],
    "spectra_plan": ["wave_start", "wave_end", "resolution"],
    "signal_plan": ["cn0", "integration_ms", "bandwidth"],
    "position_budget": ["n_sats", "dops"],
    "acq_plan": ["search_bins", "dwell"],
    "sim_plan": ["fps", "steps", "bodies"],
    "timestep_check": ["stiffness", "mass", "dt"],
    "contact_budget": ["bodies", "pairs", "iters"],
    "mol_check": ["formula", "mass", "logp", "hbd", "hba"],
    "smiles_stats": ["smiles"],
    "conformer_plan": ["rot_bonds", "samples"],
    "descriptor_plan": ["descriptors"],
    "kernel_plan": ["features"],
    "iso_plan": ["size_mb", "compression"],
    "syscall_plan": ["n_syscalls", "rate"],
    "boot_budget": ["budget_ms", "stages"],
    "desktop_plan": ["platforms", "channels"],
    "bundle_plan": ["size_mb", "assets"],
    "sign_plan": ["platforms", "key_store"],
    "runtime_budget": ["binary_mb", "ram_mb"],
    "browser_profile": ["engine", "hardening"],
    "browser_privacy_check": ["features"],
    "engine_budget": ["tabs", "ram_mb"],
    "automation_plan": ["steps", "selectors"],
    "stealth_check": ["flags"],
    "session_budget": ["sessions", "proxies"],
    "device_map": ["devices"],
    "home_scene_plan": ["scenes"],
    "event_budget": ["devices", "events_per_min"],
    "entity_plan": ["entities", "components"],
    "archetype_plan": ["component_sets"],
    "query_cost": ["component_counts"],
    "topic_plan": ["n_docs", "vocab"],
    "keyphrase_plan": ["n_docs", "top_k"],
    "sentiment_plan": ["n_labels", "lexicon_size"],
    "dedup_plan": ["records", "threshold"],
    "spell_plan": ["vocab", "text_len"],
    "language_check": ["text"],
    "parse_plan": ["pages", "tables", "forms"],
    "layout_plan": ["page_w", "page_h", "boxes"],
    "table_plan": ["rows", "cols"],
    "ocr_budget": ["pages", "dpi", "engine"],
    "extract_plan": ["fields", "documents"],
}

__all__ = ["DOMAIN_OPS", "OP_IMPL", "OP_PARAMS"]
