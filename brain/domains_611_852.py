"""Domain + op vocabulary for batch #161-#852 — waves 10-14 (#611-#852).

The earlier waves covered #161-#610.  What remains is the *systems* tail of
Hassan's third list:

    async-runtime      boltons, pendulum, tqdm, watchfiles, anyio, trio, uvloop,
                       twisted
    sat-solving        CaDiCaL, Kissat  (with formal-methods for the provers)
    hpc                Slurm, Apptainer, UCX, NCCL, HPX, Legion, Open OnDemand,
                       EasyBuild, cuda-python, CCCL, nvidia-container-toolkit,
                       gpu-operator, KAI-Scheduler, HAMi
    ml-framework       dask, determined, horovod, mosaicml-streaming, webdataset,
                       petastorm, DALI, FFCV
    carbon-sustainability  cloud-carbon-footprint, codecarbon, scaphandre, SCI,
                       brightway2, olca-app
    compliance-audit   InSpec, ComplianceAsCode, OSCAL, trestle, ciso-assistant
    adversarial-ml     PyRIT, LLM Top 10, ATLAS, ART, CleverHans, Foolbox,
                       TextAttack, counterfit, modelscan, safetensors, picklescan
    navigation-sim     JSBSim, FlightGear, OpenMDAO, OpenCPN, SignalK,
                       AIS-catcher, pyais, OpenSky API
    sparse-solver/fem  DOLFINx, deal.II, MOOSE, Firedrake, MFEM, Trilinos
    quantum-chemistry  LAMMPS, OpenMM, QE, CP2K, PySCF, Psi4
    weather-climate    iris, Herbie, Aurora, FourCastNet, Pangu, NeuralGCM,
                       WeatherBench2, Earth2Studio
    geo-spatial        TorchGeo, segment-geospatial, Clay, TerraTorch, GRASS,
                       STAC spec, stac-fastapi, pystac, TiTiler
    pdf-tooling        pypdf, pdfminer.six, pikepdf, WeasyPrint, pdf.js,
                       pdfmake, jsPDF, PDFKit
    document-ai        img2table, table-transformer, zerox, pymupdf4llm,
                       extractous, LangExtract
    text-analytics     GLiNER, Flair, spacy-llm, REBEL, DeepKE, OpenNRE
    model-family       evolutionary-model-merge, setfit, transformers.js,
                       huggingface_hub, nanoVLM
    robotics-middleware  pinocchio, ruckig, PythonRobotics, robotics-toolbox,
                       crocoddyl, tesseract-robotics, py_trees, rerun, viser
    astronomy          healpy, ROOT
    formal-methods     ProofNet, Aesop, HOL Light, Vampire, E Prover, GSM8K, AIMO
    datasets           GSM8K, AIMO Progress Prize
    malware-analysis   picklescan, modelscan
    security-ops       nuclei-templates, HackTricks, ATT&CK, chainsaw, hayabusa
    web-pentest        DVWA, WebGoat, CTFd
    secrets-privacy    scrubadub, ARX
    civic-tech         Rapid, HDX CKAN

Only genuinely new capability families get new domains here; everything else
merges into the vocabulary that already exists (setdefault, never redefined).
"""
from __future__ import annotations

from typing import Dict, List

DOMAIN_OPS: Dict[str, List[str]] = {
    # ---- new: async runtime ---------------------------------------------- #
    "async-runtime": ["concurrency_plan", "progress_plan", "file_watch_plan"],
    # ---- new: SAT solving ------------------------------------------------ #
    "sat-solving": ["cnf_plan", "sat_budget", "solver_pick"],
    # ---- new: carbon / sustainability ------------------------------------ #
    "carbon-sustainability": ["carbon_estimate", "energy_budget", "lca_plan"],
    # ---- new: compliance audit ------------------------------------------- #
    "compliance-audit": ["control_map", "audit_plan", "oscal_check"],
    # ---- new: adversarial ML / AI safety --------------------------------- #
    "adversarial-ml": ["attack_plan", "robustness_check", "model_scan_plan"],
    # ---- new: navigation / flight / marine simulation --------------------- #
    "navigation-sim": ["flight_sim_plan", "track_plan", "route_budget"],
}

OP_IMPL: Dict[str, str] = {
    # async-runtime
    "concurrency_plan": "batch611_impl:concurrency_plan",
    "progress_plan": "batch611_impl:progress_plan",
    "file_watch_plan": "batch611_impl:file_watch_plan",
    # sat-solving
    "cnf_plan": "batch611_impl:cnf_plan",
    "sat_budget": "batch611_impl:sat_budget",
    "solver_pick": "batch611_impl:solver_pick",
    # carbon
    "carbon_estimate": "batch611_impl:carbon_estimate",
    "energy_budget": "batch611_impl:energy_budget",
    "lca_plan": "batch611_impl:lca_plan",
    # compliance
    "control_map": "batch611_impl:control_map",
    "audit_plan": "batch611_impl:audit_plan",
    "oscal_check": "batch611_impl:oscal_check",
    # adversarial ML
    "attack_plan": "batch611_impl:attack_plan",
    "robustness_check": "batch611_impl:robustness_check",
    "model_scan_plan": "batch611_impl:model_scan_plan",
    # navigation-sim
    "flight_sim_plan": "batch611_impl:flight_sim_plan",
    "track_plan": "batch611_impl:track_plan",
    "route_budget": "batch611_impl:route_budget",
}

OP_PARAMS: Dict[str, List[str]] = {
    "concurrency_plan": ["tasks", "io_bound", "cpu_bound", "workers"],
    "progress_plan": ["items", "rate_per_sec", "unit"],
    "file_watch_plan": ["paths", "debounce_ms", "recursive"],
    "cnf_plan": ["variables", "clauses", "kind"],
    "sat_budget": ["variables", "clauses", "ratio"],
    "solver_pick": ["kind", "size", "need_unsat_proof"],
    "carbon_estimate": ["kwh", "region", "hours"],
    "energy_budget": ["instances", "gpu_hours", "pue"],
    "lca_plan": ["material", "mass_kg", "process"],
    "control_map": ["framework", "controls"],
    "audit_plan": ["controls", "systems"],
    "oscal_check": ["document"],
    "attack_plan": ["target", "goal", "budget_hours"],
    "robustness_check": ["model", "attacks", "success_rate"],
    "model_scan_plan": ["file_kind", "size_mb", "trusted_source"],
    "flight_sim_plan": ["aircraft", "duration_minutes", "wind_kts"],
    "track_plan": ["vessels", "hours", "interval_seconds"],
    "route_budget": ["distance_nm", "speed_kts", "fuel_rate"],
}

__all__ = ["DOMAIN_OPS", "OP_IMPL", "OP_PARAMS"]
