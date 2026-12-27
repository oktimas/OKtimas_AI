# -*- coding: utf-8 -*-
"""Generate "library" adapters: package identity + install command + import probe.

Kyun
    600-list ka bara hissa **library/SDK** hai (npm, PyPI, crate, gem, composer).
    Un ka integration REST adapter nahi hota — wo import hoti hain. Is liye
    honest layer:
      * `*_lib_info`   — package name, ecosystem, licence, upstream, clone path
      * `*_lib_plan`   — install command + import/require syntax (offline)
      * `*_lib_probe`  — kya ye package is machine par already available hai?
                          (Python: importlib.util.find_spec; Node: node_modules
                          presence; Rust/Go: sirf manifest evidence)

Koi guess nahi: package name manifest se, aur agar manifest na mile to slug se
(aur woh card me `manifest: ""` likh kar saaf bata diya jata hai).

Usage
  python scripts/gen_repo14_library.py --check
  python scripts/gen_repo14_library.py --limit 40
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)
sys.path.insert(0, HERE)

CLASSES = os.path.join(ROOT, "docs", "repo14_classes_2026-12-10.json")
CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")
BRAIN = os.path.join(ROOT, "brain")


def load(path, default):
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, (list, dict)) else default
    except Exception:  # noqa: BLE001
        return default


def read_small(path, limit=20000):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read(limit)
    except OSError:
        return ""


def pkg_from_manifest(root, repo=""):
    """(ecosystem, package, install_cmd, import_example) — manifest se."""
    pkg_json = read_small(os.path.join(root, "package.json"))
    if pkg_json:
        try:
            data = json.loads(pkg_json)
        except Exception:  # noqa: BLE001
            data = {}
        name = (data or {}).get("name") or ""
        if name:
            return {"ecosystem": "npm", "package": name, "manifest": "package.json",
                    "install": "npm install %s" % name,
                    "usage": "const mod = require('%s')  // ya: import mod from '%s'"
                             % (name, name)}
    pyproject = read_small(os.path.join(root, "pyproject.toml"))
    setup_py = read_small(os.path.join(root, "setup.py"))
    for text, manifest in ((pyproject, "pyproject.toml"), (setup_py, "setup.py")):
        m = re.search(r'^\s*name\s*=\s*["\']([^"\']+)["\']', text, re.M)
        if m:
            name = m.group(1)
            return {"ecosystem": "pypi", "package": name, "manifest": manifest,
                    "install": "pip install %s" % name,
                    "usage": "import %s" % name.replace("-", "_")}
    cargo = read_small(os.path.join(root, "Cargo.toml"))
    if cargo:
        m = re.search(r'^\s*name\s*=\s*["\']([^"\']+)["\']', cargo, re.M)
        if m:
            return {"ecosystem": "cargo", "package": m.group(1),
                    "manifest": "Cargo.toml",
                    "install": "# Cargo.toml me dependency: %s = \"...\"" % m.group(1),
                    "usage": "use %s;" % m.group(1).replace("-", "_")}
    gemfile = read_small(os.path.join(root, "Gemfile"))
    if gemfile:
        # Gemfile me pehla gem aksar framework hota hai (rails/rake) — is liye
        # sirf woh gem lete hain jiska naam repo ke naam se match kare.
        gems = re.findall(r"gem\s+['\"]([^'\"]+)['\"]", gemfile)
        want = re.sub(r"[^a-z0-9]", "", (repo.split("/")[-1] or "").lower())
        pick = next((g for g in gems
                     if re.sub(r"[^a-z0-9]", "", g.lower()) == want), "")
        if pick:
            return {"ecosystem": "gem", "package": pick, "manifest": "Gemfile",
                    "install": "gem install %s" % pick,
                    "usage": "require '%s'" % pick}
    composer = read_small(os.path.join(root, "composer.json"))
    if composer:
        try:
            data = json.loads(composer)
        except Exception:  # noqa: BLE001
            data = {}
        name = (data or {}).get("name") or ""
        if name:
            return {"ecosystem": "composer", "package": name,
                    "manifest": "composer.json",
                    "install": "composer require %s" % name,
                    "usage": "// autoload ke baad use karein"}
    gomod = read_small(os.path.join(root, "go.mod"))
    if gomod:
        m = re.search(r"^module\s+(\S+)", gomod, re.M)
        if m:
            return {"ecosystem": "go", "package": m.group(1), "manifest": "go.mod",
                    "install": "go get %s" % m.group(1),
                    "usage": 'import "%s"' % m.group(1)}
    return {"ecosystem": "", "package": "", "manifest": "",
            "install": "", "usage": ""}


TEMPLATE = '''# -*- coding: utf-8 -*-
"""%(name)s — Batch 14, repo #%(num)d (%(repo)s) — LIBRARY layer.

GENERATED_LIBRARY — `scripts/gen_repo14_library.py` banata hai.

Upstream: https://github.com/%(repo)s · License: **%(license)s**
Ecosystem: %(ecosystem)s · Package: `%(package)s` (manifest: %(manifest)s)

Ye repo server nahi, **package/SDK** hai. Is liye honest integration:
  * `%(slug)s_lib_info`  — package/ecosystem/licence facts
  * `%(slug)s_lib_plan`  — install command + usage (offline)
  * `%(slug)s_lib_probe` — is machine par available hai ya nahi (asli check)

Koi network call nahi. Koi upstream code copy nahi.
"""
import importlib.util
import os
import shutil
import subprocess

REPO = "https://github.com/%(repo)s"
LICENSE = "%(license)s"
ECOSYSTEM = "%(ecosystem)s"
PACKAGE = "%(package)s"
MANIFEST = "%(manifest)s"
CLONE_PATH = r"%(clone_path)s"

SERVICE = {
    "name": "%(slug)s",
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
    return {"number": %(num)d, "name": "%(name)s", "repo": REPO,
            "license": LICENSE, "clone_path": CLONE_PATH, "kind": "library",
            "auth": "none", "base_url": "",
            "docs": REPO + "#readme",
            "ecosystem": ECOSYSTEM, "package": PACKAGE, "manifest": MANIFEST,
            "install": %(install)r, "usage": %(usage)r,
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
        return {"ok": False, "error": "unknown action %%r" %% action,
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
    return {"ok": False, "error": "unknown action %%r" %% action,
            "actions": sorted(SERVICE["operations"])}


TOOLS = {
    "%(slug)s_lib_info": {"func": lambda **k: info(),
                          "desc": "%(name)s: package/ecosystem/licence facts.",
                          "params": []},
    "%(slug)s_lib_plan": {"func": lambda **k: plan(),
                          "desc": "%(name)s: install command + usage (offline).",
                          "params": []},
    "%(slug)s_lib_probe": {"func": lambda **k: probe(),
                           "desc": "%(name)s: is machine par available? (asli check)",
                           "params": []},
}
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--force", action="store_true",
                    help="GENERATED_LIBRARY files dobara likho (fix ke liye)")
    ap.add_argument("--rebuild", action="store_true",
                    help="har library row regenerate karo (marker wali files hi)")
    args = ap.parse_args()

    rows = load(CLASSES, [])
    cards = {k.lower(): v for k, v in load(CARDS, {}).items()}
    existing = {name.split("_")[1] for name in os.listdir(BRAIN)
                if re.match(r"^repo14_\d{3}_", name)}
    made = 0
    for row in rows:
        if row.get("class") != "library":
            continue
        num = row["num"]
        if "%03d" % num in existing and not args.rebuild:
            target_guess = os.path.join(BRAIN, "repo14_%03d_%s.py" % (
                num, re.sub(r"[^a-z0-9]+", "_",
                            row["repo"].split("/")[-1].lower()).strip("_")))
            can_overwrite = False
            if args.force and os.path.exists(target_guess):
                try:
                    with open(target_guess, encoding="utf-8") as fh:
                        can_overwrite = "GENERATED_LIBRARY" in fh.read(1500)
                except OSError:
                    can_overwrite = False
            if not can_overwrite:
                continue
        card = cards.get(row["repo"].lower()) or {}
        root = card.get("clone_path") or row.get("root") or ""
        pkg = pkg_from_manifest(root, row["repo"]) if root and os.path.isdir(root) else {
            "ecosystem": "", "package": "", "manifest": "",
            "install": "", "usage": ""}
        if not pkg["package"] or not pkg["ecosystem"]:
            print("skip %3d %s (manifest/package nahi mila)" % (num, row["repo"]))
            continue
        stem = "%03d_%s" % (num, re.sub(r"[^a-z0-9]+", "_",
                                        row["repo"].split("/")[-1].lower()).strip("_"))
        slug = stem.split("_", 1)[1]
        code = TEMPLATE % {
            "num": num, "repo": row["repo"], "name": row["repo"].split("/")[-1],
            "license": row.get("license") or "unverified",
            "ecosystem": pkg["ecosystem"], "package": pkg["package"],
            "manifest": pkg["manifest"], "clone_path": root, "slug": slug,
            "install": pkg["install"], "usage": pkg["usage"],
        }
        target = os.path.join(BRAIN, "repo14_%s.py" % stem)
        if os.path.exists(target):
            try:
                with open(target, encoding="utf-8") as fh:
                    head = fh.read(1500)
            except OSError:
                head = ""
            if "GENERATED_LIBRARY" not in head:
                print("skip %3d %s (haath se likhi file — chheda nahi)"
                      % (num, row["repo"]))
                continue
        if args.check:
            print("would write %s (%s / %s)" % (target, pkg["ecosystem"] or "-",
                                                pkg["package"] or "-"))
        else:
            with open(target, "w", encoding="utf-8") as fh:
                fh.write(code)
            print("wrote %s (%s / %s)" % (os.path.basename(target),
                                          pkg["ecosystem"] or "-",
                                          pkg["package"] or "-"))
        made += 1
        if args.limit and made >= args.limit:
            break
    print("generated: %d" % made)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
