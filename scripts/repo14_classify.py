# -*- coding: utf-8 -*-
"""Classify every Batch-14 row: is ke paas asli "machine surface" hai ya nahi?

Kyun
    600 list me sab kuch server API nahi hai: Android apps, docs sites, themes,
    static-site generators, desktop tools… Un par REST adapter banana jhooth
    hoga. Ye script clone ke **asli files** se decide karti hai (evidence):
    AndroidManifest? Info.plist? mkdocs.yml? composer.json me laravel?
    package.json me electron? go.mod? Cargo.toml?

Output: docs/repo14_classes_2026-12-10.json + .md

Class values
    server-app      -> REST/HTTP surface mumkin (adapter candidate)
    desktop-app     -> local data/CLI adapter (jaise #8-#17)
    android-app     -> phone app; yahan machine surface nahi (bridge only)
    ios-app         -> wahi
    docs            -> documentation repo (knowledge card)
    theme/assets    -> design/theme repo
    static-site     -> SSG/CMS-theme repo
    library         -> package/SDK (import-level integration)
    unclear         -> evidence kaafi nahi
"""
import argparse
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from batch14_license_check import rows as list_rows  # noqa: E402

CARDS = os.path.join(ROOT, "brain", "data", "repo_cards.json")
REBUILD = os.path.join(ROOT, "brain", "data", "repo_cards.rebuild.json")
LINKS = os.path.join(ROOT, "docs", "repo14_links_2026-12-10.json")
SURVEY = os.path.join(ROOT, "docs", "repo14_route_survey_2026-12-10.json")
AUDIT = os.path.join(ROOT, "brain", "data", "batch14_license_check.jsonl")
OUT_JSON = os.path.join(ROOT, "docs", "repo14_classes_2026-12-10.json")
OUT_MD = os.path.join(ROOT, "docs", "repo14_classes_2026-12-10.md")

SERVER_HINTS = ("django", "flask", "fastapi", "rails", "laravel", "express",
                "koa", "nest", "sails", "gin-gonic", "fiber", "phoenix",
                "spring-boot", "actix", "axum", "ktor", "play-framework",
                "symfony", "cakephp", "yii", "codeigniter", "slim")
DESKTOP_HINTS = ("electron", "tauri", "pyqt", "pyside", "gtk", "qt5", "qt6",
                 "wxwidgets", "tkinter", "javafx", "avalonia", "wpf")


def load(path, default):
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except Exception:  # noqa: BLE001
        return default


def read_small(path, limit=200_000):
    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            return fh.read(limit).lower()
    except OSError:
        return ""


def exists(root, *names):
    for name in names:
        if os.path.exists(os.path.join(root, name)):
            return name
    return ""


def classify(root, routes=0, repo=""):
    """(class, reason, evidence) — sab evidence files ke naam par."""
    if not root or not os.path.isdir(root):
        return "no-clone", "clone maujood nahi", ""
    if exists(root, "AndroidManifest.xml", "app/src/main/AndroidManifest.xml"):
        return "android-app", "AndroidManifest.xml mila", "AndroidManifest.xml"
    if exists(root, "Info.plist", "ios/Runner/Info.plist"):
        return "ios-app", "Info.plist mila", "Info.plist"
    has_docs_site = exists(root, "mkdocs.yml", "mkdocs.yaml",
                           "docusaurus.config.js", "book.toml")
    name_docs = repo.split("/")[-1].lower() in ("docs", "documentation")
    if (has_docs_site or name_docs) and routes == 0:
        name = has_docs_site or "repo name '%s'" % repo.split("/")[-1]
        return "docs", "documentation repo", name
    # PHP: web app vs package — public/index.php ya framework hint = app
    composer = read_small(os.path.join(root, "composer.json"))
    if composer:
        for hint in ("laravel/framework", "symfony/framework-bundle",
                     "cakephp/cakephp", "yiisoft/yii2", "codeigniter",
                     "slim/slim", "drupal/core"):
            if hint in composer:
                return "server-app", "composer.json: %s" % hint, "composer.json"
        if exists(root, "public/index.php", "index.php", "app", "core", "modules"):
            return ("server-app", "PHP web app (public/index.php ya app dirs)",
                    exists(root, "public/index.php", "index.php") or "app/")
        if routes >= 3:
            return "server-app", "composer routes mile", "composer.json"
        return "library", "PHP package (framework hint nahi)", "composer.json"
    pkg = read_small(os.path.join(root, "package.json"))
    if pkg:
        for hint in DESKTOP_HINTS:
            if hint in pkg:
                return "desktop-app", "package.json: %s" % hint, "package.json"
        for hint in ("express", "koa", "fastify", "@nestjs", "@apollo/server",
                     "apollo-server", "graphql-yoga", "hapi", "restify",
                     "socket.io"):
            if hint in pkg:
                return "server-app", "package.json: %s" % hint, "package.json"
        if routes >= 3:
            return "server-app", "package.json + routes", "package.json"
        for hint in ("react-scripts", "vite", "next", "nuxt", "svelte"):
            if hint in pkg:
                return "web-frontend", "package.json: %s" % hint, "package.json"
        return "library", "npm package (framework hint nahi)", "package.json"
    py_manifest = exists(root, "pyproject.toml", "setup.py", "requirements.txt")
    if py_manifest:
        text = read_small(os.path.join(root, py_manifest))
        for hint in SERVER_HINTS:
            if hint in text:
                return "server-app", "%s: %s" % (py_manifest, hint), py_manifest
        if routes >= 3:
            return "server-app", "%s + routes" % py_manifest, py_manifest
        return "library", "python package (%s)" % py_manifest, py_manifest
    if exists(root, "go.mod"):
        if routes >= 3:
            return "server-app", "go.mod + routes", "go.mod"
        return "library", "go module", "go.mod"
    if exists(root, "Cargo.toml"):
        if routes >= 3:
            return "server-app", "Cargo.toml + routes", "Cargo.toml"
        return "library", "crate (Cargo.toml)", "Cargo.toml"
    if exists(root, "Gemfile"):
        gem = read_small(os.path.join(root, "Gemfile"))
        if "rails" in gem or routes >= 3:
            return "server-app", "Gemfile: rails/routes", "Gemfile"
        return "library", "ruby gem", "Gemfile"
    if routes >= 3:
        return "server-app", "routes mile (manifest nahi)", "routes"
    if exists(root, "pom.xml", "build.gradle", "build.gradle.kts"):
        name = exists(root, "pom.xml", "build.gradle", "build.gradle.kts")
        text = read_small(os.path.join(root, name))
        if "spring" in text:
            return "server-app", "%s: spring" % name, name
        return "library", "JVM project", name
    if exists(root, "LICENSE", "LICENSE.md", "README.md"):
        return "unclear", "code manifest nahi mila", "README"
    return "unclear", "evidence kaafi nahi", ""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--print", action="store_true")
    args = ap.parse_args()

    dead = {r["num"] for r in load(LINKS, []) if r.get("status") == 404}
    cards = load(CARDS, {})
    rebuilt = load(REBUILD, {})
    best = rebuilt if len(rebuilt) > len(cards) else cards
    best = {k.lower(): v for k, v in best.items()}
    survey = {r["num"]: r for r in load(SURVEY, [])}
    audit = {}
    if os.path.exists(AUDIT):
        for line in open(AUDIT, encoding="utf-8"):
            line = line.strip()
            if line:
                rec = json.loads(line)
                audit[rec["num"]] = rec

    rows = []
    for num, repo in list_rows():
        card = best.get(repo.lower()) or {}
        survey_row = survey.get(num) or {}
        routes = survey_row.get("routes", 0)
        root = card.get("clone_path") or ""
        if num in dead:
            klass, reason, evidence = "dead-upstream", "GitHub 404", ""
        else:
            klass, reason, evidence = classify(root, routes=routes, repo=repo)
        spdx = (audit.get(num) or {}).get("spdx") or ""
        rows.append({"num": num, "repo": repo, "class": klass, "reason": reason,
                     "evidence": evidence, "routes": routes,
                     "frameworks": survey_row.get("frameworks", []),
                     "license": spdx, "clone": bool(card.get("present")),
                     "root": root if card.get("present") else ""})

    with open(OUT_JSON, "w", encoding="utf-8") as fh:
        json.dump(rows, fh, ensure_ascii=False, indent=1)

    counts = {}
    for row in rows:
        counts[row["class"]] = counts.get(row["class"], 0) + 1
    lines = ["# Batch-14 classes (evidence ke sath) — 2026-12-10", "",
             "| Class | Rows |", "|---|---|"]
    for key in sorted(counts, key=lambda k: -counts[k]):
        lines.append("| %s | %d |" % (key, counts[key]))
    lines += ["", "| # | Repo | Class | Reason | Evidence | Routes |",
              "|---|---|---|---|---|---|"]
    for row in rows:
        lines.append("| %d | `%s` | %s | %s | %s | %d |"
                     % (row["num"], row["repo"], row["class"], row["reason"],
                        row["evidence"] or "-", row["routes"]))
    with open(OUT_MD, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines) + "\n")

    print("classes:", counts)
    print("server-app rows:", sum(1 for r in rows if r["class"] == "server-app"))
    if args.print:
        for row in rows:
            if row["class"] in ("server-app", "unclear"):
                print("  %3d %-45s %-14s %s" % (row["num"], row["repo"],
                                                row["class"], row["reason"]))
    print("wrote:", OUT_MD)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
