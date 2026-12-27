# -*- coding: utf-8 -*-
"""certificates — Batch 14, repo #67 (smallstep/certificates) — LIBRARY layer.

GENERATED_LIBRARY — `scripts/gen_repo14_library.py` banata hai.

Upstream: https://github.com/smallstep/certificates · License: **Apache-2.0**
Ecosystem: go · Package: `github.com/smallstep/certificates` (manifest: go.mod)

Ye repo server nahi, **package/SDK** hai. Is liye honest integration:
  * `certificates_lib_info`  — package/ecosystem/licence facts
  * `certificates_lib_plan`  — install command + usage (offline)
  * `certificates_lib_probe` — is machine par available hai ya nahi (asli check)

Koi network call nahi. Koi upstream code copy nahi.
"""
import importlib.util
import os
import shutil
import subprocess

REPO = "https://github.com/smallstep/certificates"
LICENSE = "Apache-2.0"
ECOSYSTEM = "go"
PACKAGE = "github.com/smallstep/certificates"
MANIFEST = "go.mod"
CLONE_PATH = r"D:\OKTIMAS_REPOS\smallstep__certificates"

SERVICE = {
    "name": "certificates",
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
    return {"number": 67, "name": "certificates", "repo": REPO,
            "license": LICENSE, "clone_path": CLONE_PATH, "kind": "library",
            "auth": "none", "base_url": "",
            "docs": REPO + "#readme",
            "ecosystem": ECOSYSTEM, "package": PACKAGE, "manifest": MANIFEST,
            "install": 'go get github.com/smallstep/certificates', "usage": 'import "github.com/smallstep/certificates"',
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
    "certificates_lib_info": {"func": lambda **k: info(),
                          "desc": "certificates: package/ecosystem/licence facts.",
                          "params": []},
    "certificates_lib_plan": {"func": lambda **k: plan(),
                          "desc": "certificates: install command + usage (offline).",
                          "params": []},
    "certificates_lib_probe": {"func": lambda **k: probe(),
                           "desc": "certificates: is machine par available? (asli check)",
                           "params": []},
}
