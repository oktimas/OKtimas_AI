"""Apply PyPI resolutions to a repo catalog and regenerate its wave bridges.

Jo rows resolve hue (asli PyPI package mila) unko `kind='py'` bana kar bridge
ko optional-dependency import wala functional adapter bana deta hai. Baqi rows
generic service/CLI adapter hi rehte hain (honest `available=False`).

Usage:
    python -B scripts/apply_pypi_c3.py                 # wave D (catalog C3)
    python -B scripts/apply_pypi_c3.py --wave c4       # wave E (catalog C4)
    python -B scripts/apply_pypi_c3.py --wave c4 --dry-run
"""

from __future__ import annotations

import argparse
import importlib
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import build_repo_wave_151_300 as base  # noqa: E402

BRAIN = os.path.join(BASE, "brain")
DOCS = os.path.join(BASE, "docs")

WAVES = {
    "c3": {
        "key": "c3",
        "catalog_module": "repo_catalog_c3",
        "catalog_file": os.path.join(HERE, "repo_catalog_c3.py"),
        "resolution": os.path.join(DOCS, "pypi_resolution_c3.json"),
        "report": os.path.join(DOCS, "PYPI_WAVE_D.md"),
        "wave_builder": "build_repo_wave_d",
        "title": "Wave D PyPI Mapping (entries 351-1061)",
        "catalog_doc": [
            '"""Repo catalog C3: entries 351-1061 (user-provided list).',
            "",
            "Generated. Each row: (num, name, slug, repo, license, pip_pkg, module, env, kind).",
            'kind = "py" jab asli PyPI package verified hua (docs/pypi_resolution_c3.json),',
            'warna "api" (service/CLI adapter). license = "unverified" ka matlab upstream',
            "se confirm karna zaroori (sirf adapter, koi source copy nahi).",
            '"""',
        ],
    },
    "c4": {
        "key": "c4",
        "catalog_module": "repo_catalog_c4",
        "catalog_file": os.path.join(HERE, "repo_catalog_c4.py"),
        "resolution": os.path.join(DOCS, "pypi_resolution_c4.json"),
        "report": os.path.join(DOCS, "PYPI_WAVE_E.md"),
        "wave_builder": "build_repo_wave_e",
        "title": "Wave E PyPI Mapping (entries 1062-1626)",
        "catalog_doc": [
            '"""Repo catalog C4: remaining queue entries (oktimas_repo_queue.json).',
            "",
            "Generated. Each row: (num, name, slug, repo, license, pip_pkg, module, env, kind).",
            'kind = "py" jab asli PyPI package verified hua (docs/pypi_resolution_c4.json),',
            'warna "api" (service/CLI adapter). license = "unverified" ka matlab upstream',
            "se confirm karna zaroori (sirf adapter, koi source copy nahi).",
            '"""',
        ],
    },
    "g": {
        "key": "g",
        "catalog_module": "repo_catalog_g",
        "catalog_file": os.path.join(HERE, "repo_catalog_g.py"),
        "resolution": os.path.join(DOCS, "pypi_resolution_g.json"),
        "report": os.path.join(DOCS, "PYPI_WAVE_G.md"),
        "wave_builder": "build_repo_wave_g",
        "title": "Wave G PyPI Mapping (user-provided repo list, new integrations)",
        "catalog_doc": [
            '"""Repo catalog G: user-provided repo list (new integrations).',
            "",
            "Generated. Each row: (num, name, slug, repo, license, pip_pkg, module, env, kind).",
            'kind = "py" jab asli PyPI package verified hua (docs/pypi_resolution_g.json),',
            'warna "api" (service/CLI adapter). license = "unverified" ka matlab upstream',
            "se confirm karna zaroori (sirf adapter, koi source copy nahi).",
            '"""',
        ],
    },
    "h": {
        "key": "h",
        "catalog_module": "repo_catalog_h",
        "catalog_file": os.path.join(HERE, "repo_catalog_h.py"),
        "resolution": os.path.join(DOCS, "pypi_resolution_h.json"),
        "report": os.path.join(DOCS, "PYPI_WAVE_H.md"),
        "wave_builder": "build_repo_wave_h",
        "title": "Wave H PyPI Mapping (discovery-index repos, new integrations)",
        "catalog_doc": [
            '"""Repo catalog H: discovery-index repos not covered by waves B-G.',
            "",
            "Generated. Each row: (num, name, slug, repo, license, pip_pkg, module, env, kind).",
            'kind = "py" jab asli PyPI package verified hua (docs/pypi_resolution_h.json),',
            'warna "api" (service/CLI adapter). license = "unverified" ka matlab upstream',
            "se confirm karna zaroori (sirf adapter, koi source copy nahi).",
            '"""',
        ],
    },
    "i": {
        "key": "i",
        "catalog_module": "repo_catalog_i",
        "catalog_file": os.path.join(HERE, "repo_catalog_i.py"),
        "resolution": os.path.join(DOCS, "pypi_resolution_i.json"),
        "report": os.path.join(DOCS, "PYPI_WAVE_I.md"),
        "wave_builder": "build_repo_wave_i",
        "title": "Wave I PyPI Mapping (fresh 2026 discovery + queue leftovers)",
        "catalog_doc": [
            '"""Repo catalog I: fresh 2026 discovery + remaining in-repo queue repos.',
            "",
            "Generated. Each row: (num, name, slug, repo, license, pip_pkg, module, env, kind).",
            'kind = "py" jab asli PyPI package verified hua (docs/pypi_resolution_i.json),',
            'warna "api" (service/CLI adapter). license = "unverified" ka matlab upstream',
            "se confirm karna zaroori (sirf adapter, koi source copy nahi).",
            '"""',
        ],
    },
    "j": {
        "key": "j",
        "catalog_module": "repo_catalog_j",
        "catalog_file": os.path.join(HERE, "repo_catalog_j.py"),
        "resolution": os.path.join(DOCS, "pypi_resolution_j.json"),
        "report": os.path.join(DOCS, "PYPI_WAVE_J.md"),
        "wave_builder": "build_repo_wave_j",
        "title": "Wave J PyPI Mapping (second discovery pass, new topics + deeper pages)",
        "catalog_doc": [
            '"""Repo catalog J: second discovery pass (new topics + deeper topic pages).',
            "",
            "Generated. Each row: (num, name, slug, repo, license, pip_pkg, module, env, kind).",
            'kind = "py" jab asli PyPI package verified hua (docs/pypi_resolution_j.json),',
            'warna "api" (service/CLI adapter). license = "unverified" ka matlab upstream',
            "se confirm karna zaroori (sirf adapter, koi source copy nahi).",
            '"""',
        ],
    },
}

CFG = WAVES["c3"]


def load_resolution(path):
    if not os.path.exists(path):
        raise SystemExit("resolution file missing: %s (run scripts/resolve_pypi_c3.py --wave ...)" % path)
    with open(path, encoding="utf-8") as fh:
        return json.load(fh).get("rows", {})


def is_generic_api_bridge(path):
    try:
        with open(path, encoding="utf-8") as fh:
            text = fh.read()
    except OSError:
        return True
    # Generic api/adapter bridges always declare kind="adapter"; rich hand-written
    # bridges use a different kind (or none) and must be preserved.
    return '"kind": "adapter"' in text


def patch_rows(rows, res):
    patched = []
    changed = []
    for num, name, slug, repo, lic, pip, module, env, kind in rows:
        entry = res.get(str(num)) or {}
        new_pip = entry.get("pip") or ""
        new_mod = entry.get("module") or ""
        if new_pip and new_mod:
            # Verified SPDX label (GitHub) ko preference; PyPI ka free-text license
            # sirf tab use karo jab catalog mein license hi na ho.
            if not lic or lic.lower() in ("unverified", "noassertion"):
                cand = entry.get("license") or ""
                if cand and cand != "unverified":
                    lic = cand
            if (pip, module, kind) != (new_pip, new_mod, "py"):
                changed.append((num, name, slug, new_pip, new_mod))
            patched.append((num, name, slug, repo, lic, new_pip, new_mod, env, "py"))
        else:
            patched.append((num, name, slug, repo, lic, pip, module, env, kind))
    return patched, changed


def write_catalog(rows, path, doc_lines):
    lines = list(doc_lines)
    lines.append("CATALOG = [")
    for row in rows:
        lines.append("    (" + ", ".join(repr(f) for f in row) + "),")
    lines.append("]")
    lines.append("")
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))


def rebuild_bridges(rows, only_slugs, builder):
    created = 0
    skipped = 0
    for num, name, slug, repo, lic, pip, module, env, kind in rows:
        if slug not in only_slugs:
            continue
        path = os.path.join(BRAIN, slug + "_integration.py")
        if os.path.exists(path) and not is_generic_api_bridge(path):
            skipped += 1
            continue
        text = base.render_py(num, name, slug, repo, lic, pip, module, env,
                              builder.desc_for(name, lic, num, kind), kind)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        created += 1
    return created, skipped


def write_report(rows, res, created, skipped, cfg):
    total = len(rows)
    mapped = [r for r in rows if r[8] == "py"]
    api = total - len(mapped)
    lines = [
        "# " + cfg["title"],
        "",
        "Generated by `scripts/apply_pypi_c3.py --wave %s` from `%s`."
        % (cfg.get("key", "c3"), os.path.basename(cfg["resolution"])),
        "",
        "Mapping rule: PyPI package tabhi accept hua jab PyPI metadata me wahi",
        "GitHub repo link mila (ya hand-verified override). Is se galat package",
        'mapping nahi hoti. `kind="py"` = bridge asli package import karta hai.',
        "",
        "## Summary",
        "",
        "- Catalog rows: **%d**" % total,
        '- `kind="py"` (real package import): **%d**' % len(mapped),
        '- `kind="api"` (service/CLI adapter, honest no-op): **%d**' % api,
        "- Bridge files regenerated this run: **%d** (richer hand-written bridges skipped: **%d**)"
        % (created, skipped),
        "",
        "## Python-mapped repos",
        "",
        "| # | Repo | PyPI package | Import | Version | License |",
        "|---:|---|---|---|---|---|",
    ]
    for num, name, slug, repo, lic, pip, module, env, kind in mapped:
        entry = res.get(str(num)) or {}
        lines.append("| %s | [%s](https://github.com/%s) | `%s` | `%s` | %s | %s |"
                     % (num, name, repo, pip, module, entry.get("version") or "—", lic))
    lines += [
        "",
        "Baqi rows intentionally adapters hain: wo Go/Rust/JS/Java services, CLIs ya",
        "research repos hain jin ka koi PyPI package nahi — unke bridges env var se",
        "opt-in hote hain aur `available=False` imandari se batate hain.",
        "",
    ]
    with open(cfg["report"], "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(lines))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--wave", choices=sorted(WAVES), default="c3")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    global CFG
    CFG = WAVES[args.wave]
    catalog = importlib.import_module(CFG["catalog_module"])
    builder = importlib.import_module(CFG["wave_builder"])

    res = load_resolution(CFG["resolution"])
    rows = [tuple(r) for r in catalog.CATALOG]
    patched, changed = patch_rows(rows, res)
    print("rows: %d, newly mapped: %d, py total: %d"
          % (len(rows), len(changed), sum(1 for r in patched if r[8] == "py")))
    for num, name, slug, pip, module in changed[:15]:
        print("  + %s %s -> %s (%s)" % (num, name, pip, module))
    if args.dry_run:
        return 0

    write_catalog(patched, CFG["catalog_file"], CFG["catalog_doc"])
    importlib.reload(catalog)
    only = {r[2] for r in patched if r[8] == "py"}
    created, skipped = rebuild_bridges(patched, only, builder)
    with open(builder.WAVE_FILE, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(builder.build_wave_module(patched))
    builder.update_registry()
    builder.build_tracker(patched)
    write_report(patched, res, created, skipped, CFG)
    print("bridges regenerated: %d, hand-written skipped: %d" % (created, skipped))
    print("%s + tool_registry.py + tracker + %s updated"
          % (os.path.basename(builder.WAVE_FILE), os.path.basename(CFG["report"])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
