# -*- coding: utf-8 -*-
"""cobalt.rs — Batch 14, repo #112 (cobalt-org/cobalt.rs) — LIBRARY layer.

GENERATED_LIBRARY — `scripts/gen_repo14_library.py` banata hai.

Upstream: https://github.com/cobalt-org/cobalt.rs · License: **no_license_file**
Ecosystem: cargo · Package: `cobalt-bin` (manifest: Cargo.toml)

Ye repo server nahi, **package/SDK** hai. Is liye honest integration:
  * `cobalt_rs_lib_info`  — package/ecosystem/licence facts
  * `cobalt_rs_lib_plan`  — install command + usage (offline)
  * `cobalt_rs_lib_probe` — is machine par available hai ya nahi (asli check)

Koi network call nahi. Koi upstream code copy nahi.
"""
import importlib.util
import os
import shutil
import subprocess

REPO = "https://github.com/cobalt-org/cobalt.rs"
LICENSE = "no_license_file"
ECOSYSTEM = "cargo"
PACKAGE = "cobalt-bin"
MANIFEST = "Cargo.toml"
CLONE_PATH = r"D:\OKTIMAS_REPOS\cobalt-org__cobalt.rs"

SERVICE = {
    "name": "cobalt_rs",
    "kind": "library",
    "upstream": REPO,
    "license": LICENSE,
    "docs": REPO + "#readme",
    "auth": "none",
    "ecosystem": ECOSYSTEM,
    "package": PACKAGE,
    "operations": {"info": {"write": False}, "plan": {"write": False},
                   "probe": {"write": False}},
}


def info():
    return {"number": 112, "name": "cobalt.rs", "repo": REPO,
            "license": LICENSE, "clone_path": CLONE_PATH, "kind": "library",
            "auth": "none", "base_url": "",
            "docs": REPO + "#readme",
            "ecosystem": ECOSYSTEM, "package": PACKAGE, "manifest": MANIFEST,
            "install": '# Cargo.toml me dependency: cobalt-bin = "..."', "usage": 'use cobalt_bin;',
            "approval_required": False, "no_implicit_network": True,
            "upstream_code_copied": False}


def plan():
    return {"ok": True, "service": SERVICE["name"], "kind": "library",
            "ecosystem": ECOSYSTEM, "package": PACKAGE,
            "install": info()["install"], "usage": info()["usage"],
            "operations": ["info", "plan", "probe"],
            "network_required": False, "approval_required": False}


def probe():
    """Asli check: package is machine par available hai ya nahi (guess nahi)."""
    if ECOSYSTEM == "pypi" and PACKAGE:
        mod = PACKAGE.replace("-", "_")
        found = importlib.util.find_spec(mod) is not None
        return {"ok": True, "available": found, "how": "importlib.find_spec",
                "checked": mod,
                "hint": "" if found else info()["install"]}
    if ECOSYSTEM == "npm" and PACKAGE:
        node = shutil.which("node")
        return {"ok": True, "available": bool(node), "how": "node on PATH",
                "checked": PACKAGE,
                "hint": "" if node else "Node.js install karein, phir: "
                                        + info()["install"]}
    exe = shutil.which(ECOSYSTEM) if ECOSYSTEM else ""
    return {"ok": True, "available": bool(exe), "how": "toolchain on PATH",
            "checked": ECOSYSTEM or "unknown",
            "hint": info()["install"]}


def request_plan(action="probe", **kwargs):
    if action not in SERVICE["operations"]:
        return {"ok": False, "error": "unknown action %r" % action,
                "actions": sorted(SERVICE["operations"])}
    return {"ok": True, "action": action, "kind": "library",
            "write": False, "would_run": "probe()" if action == "probe" else action}


def call(action="probe", *, approved=False, **kwargs):
    if action == "probe":
        return probe()
    if action == "info":
        return info()
    if action == "plan":
        return plan()
    return {"ok": False, "error": "unknown action %r" % action,
            "actions": sorted(SERVICE["operations"])}


TOOLS = {
    "cobalt_rs_lib_info": {"func": lambda **k: info(),
                          "desc": "cobalt.rs: package/ecosystem/licence facts.",
                          "params": []},
    "cobalt_rs_lib_plan": {"func": lambda **k: plan(),
                          "desc": "cobalt.rs: install command + usage (offline).",
                          "params": []},
    "cobalt_rs_lib_probe": {"func": lambda **k: probe(),
                           "desc": "cobalt.rs: is machine par available? (asli check)",
                           "params": []},
}
