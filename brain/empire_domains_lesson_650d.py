"""Domain + op vocabulary for Hassan's ninth list (650 rows, 2026-12-10).

The list is the developer-tooling stack: GitHub Actions, VSCode / Neovim / Emacs
extensions, Flutter / React Native packages, desktop and notes apps, game engines,
Blender / 3D tooling, audio and creative coding, homelab / self-hosting, IoT and
embedded firmware, Terraform / Kubernetes / supply-chain, observability, security
and DFIR, docs tooling, API specs and e-commerce.

Almost every domain it touches already existed (cicd-pipeline, editor-ide,
mobile-framework, desktop-app, notes, diagramming, 3d-cad, game-engine, web-3d,
web-animation, media-libs, daw-audio, music-programming, live-coding,
music-library, image, simulation, iot-home, home-automation, self-hosting,
dashboard-app, kubernetes, observability, supply-chain, security-ops,
dfir-forensics, malware-analysis, runtime-security, docs-tooling, api-spec,
baas-cms, test-automation, e-commerce).  Reusing those means no duplicated code:
`brain/empire_repos.py` merges this module with ``setdefault``.

Only the two domains that genuinely had no vocabulary are declared here:

    iac-terraform  embedded-firmware

Design rules (same contract as the 948 / 920 / 650c batches):

* one auditable registry: ``DOMAINS`` -> ops with (engine, title, detail)
* ``DOMAIN_OPS`` / ``OP_IMPL`` / ``OP_PARAMS`` are derived, so an op cannot
  exist without an implementation pointer or declared parameters
* no upstream source is copied; ops run the shared native engines in
  ``brain/empire_impl_lesson_650d.py``
"""
from __future__ import annotations

from typing import Dict, List, Tuple

# engine -> accepted parameters (single source of truth for OP_PARAMS)
ENGINE_PARAMS: Dict[str, List[str]] = {
    "plan": ["goal", "target", "platform", "notes", "data"],
    "budget": ["count", "size", "budget", "target", "fps", "resolution"],
    "check": ["path", "data", "format", "notes", "text", "fields"],
    "matrix": ["query", "platform", "format", "language"],
    "schema": ["entity", "fields", "target"],
}

# domain -> {op: (engine, title, detail)}
DOMAINS: Dict[str, Dict[str, Tuple[str, str, List[str]]]] = {
    "iac-terraform": {
        "tf_module_plan": ("plan", "Terraform module plan",
                           ["providers", "inputs/outputs", "backend", "workspaces",
                            "module boundaries"]),
        "tf_plan_review": ("check", "Plan / state review",
                           ["resource diff", "destroy count", "drift", "state lock",
                            "sensitive outputs"]),
        "tf_state_budget": ("budget", "Apply cost / time budget",
                            ["resource count", "API calls", "apply minutes",
                             "parallelism", "refresh policy"]),
        "tf_var_matrix": ("matrix", "Environment × variable matrix",
                          ["environments", "vars", "secrets source", "defaults",
                           "precedence"]),
    },
    "embedded-firmware": {
        "fw_board_plan": ("plan", "Board / firmware build plan",
                          ["mcu", "framework", "partition table", "pins", "toolchain"]),
        "fw_firmware_check": ("check", "Firmware image check",
                              ["flash size", "ram use", "OTA slot", "secure boot",
                               "rollback"]),
        "fw_flash_budget": ("budget", "Flash / RAM budget",
                            ["image size", "ram", "fs", "headroom", "flash cycles"]),
        "fw_pin_map": ("matrix", "Peripheral × pin map",
                       ["peripherals", "pins", "bus", "conflicts", "reserved"]),
    },
}

DOMAIN_OPS: Dict[str, List[str]] = {
    domain: list(spec.keys()) for domain, spec in DOMAINS.items()
}

OP_IMPL: Dict[str, str] = {
    op: "empire_impl_lesson_650d:" + op
    for spec in DOMAINS.values() for op in spec
}

OP_PARAMS: Dict[str, List[str]] = {
    op: list(ENGINE_PARAMS.get(meta[0], []))
    for spec in DOMAINS.values() for op, meta in spec.items()
}

OP_TITLE: Dict[str, str] = {op: meta[1] for spec in DOMAINS.values() for op, meta in spec.items()}
OP_ENGINE: Dict[str, str] = {op: meta[0] for spec in DOMAINS.values() for op, meta in spec.items()}
OP_DETAIL: Dict[str, List[str]] = {op: list(meta[2]) for spec in DOMAINS.values() for op, meta in spec.items()}


def op_catalog() -> Dict[str, int]:
    """domain -> number of ops (used by the audit + tests)."""
    return {domain: len(ops) for domain, ops in DOMAIN_OPS.items()}


__all__ = ["DOMAINS", "DOMAIN_OPS", "OP_IMPL", "OP_PARAMS", "OP_TITLE",
           "OP_ENGINE", "OP_DETAIL", "ENGINE_PARAMS", "op_catalog"]
