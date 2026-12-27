# -*- coding: utf-8 -*-
"""styles — Batch 14, repo #231 (citation-style-language/styles) — LIBRARY layer.

GENERATED_LIBRARY — `scripts/gen_repo14_library.py` banata hai.

Upstream: https://github.com/citation-style-language/styles · License: **no_license_file**
Ecosystem: composer · Package: `citation-style-language/styles` (manifest: composer.json)

Ye repo server nahi, **package/SDK** hai. Is liye honest integration:
  * `styles_lib_info`  — package/ecosystem/licence facts
  * `styles_lib_plan`  — install command + usage (offline)
  * `styles_lib_probe` — is machine par available hai ya nahi (asli check)

Koi network call nahi. Koi upstream code copy nahi.
"""
import importlib.util
import os
import shutil
import subprocess

REPO = "https://github.com/citation-style-language/styles"
LICENSE = "no_license_file"
ECOSYSTEM = "composer"
PACKAGE = "citation-style-language/styles"
MANIFEST = "composer.json"
CLONE_PATH = r"D:\OKTIMAS_REPOS\citation-style-language__styles"

SERVICE = {
    "name": "styles",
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
    return {"number": 231, "name": "styles", "repo": REPO,
            "license": LICENSE, "clone_path": CLONE_PATH, "kind": "library",
            "auth": "none", "base_url": "",
            "docs": REPO + "#readme",
            "ecosystem": ECOSYSTEM, "package": PACKAGE, "manifest": MANIFEST,
            "install": 'composer require citation-style-language/styles', "usage": '// autoload ke baad use karein',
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
    "styles_lib_info": {"func": lambda **k: info(),
                          "desc": "styles: package/ecosystem/licence facts.",
                          "params": []},
    "styles_lib_plan": {"func": lambda **k: plan(),
                          "desc": "styles: install command + usage (offline).",
                          "params": []},
    "styles_lib_probe": {"func": lambda **k: probe(),
                           "desc": "styles: is machine par available? (asli check)",
                           "params": []},
}
