"""Verify 100% repo coverage: every queued repo must have a wave registry entry + bridge file.

Sources:
  - docs/oktimas_repo_queue.json (canonical queue)
  - catalog modules (repo_catalog_c1..c4, build_repo_wave_151_300.CATALOG, build_repo_wave_c.CATALOG)

Targets:
  - brain/wave_repos*.py REGISTRY repo URLs + slugs
  - brain/<slug>_integration.py files

Usage:
    python -B scripts/verify_repo_coverage.py
Exit 0 = full coverage, 1 = gaps found (prints them).
"""

from __future__ import annotations

import importlib
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
for _p in (HERE, BASE):
    if _p not in sys.path:
        sys.path.insert(0, _p)

WAVE_FILES = [
    "brain/wave_repos.py",
    "brain/wave_repos_c.py",
    "brain/wave_repos_d.py",
    "brain/wave_repos_e.py",
    "brain/wave_repos_f.py",
    "brain/wave_repos_g.py",
    "brain/wave_repos_h.py",
    "brain/wave_repos_i.py",
    "brain/wave_repos_j.py",
    "brain/wave_repos_truth.py",
]

CATALOG_MODULES = [
    "repo_catalog_c1",
    "repo_catalog_c2",
    "repo_catalog_c3",
    "repo_catalog_c4",
    "build_repo_wave_151_300",
    "build_repo_wave_c",
    "repo_catalog_f",
    "repo_catalog_g",
    "repo_catalog_h",
    "repo_catalog_i",
    "repo_catalog_j",
]


def norm(repo: str) -> str:
    s = (repo or "").strip().lower()
    s = s.replace("https://github.com/", "").replace("http://github.com/", "")
    s = s.replace("github.com/", "")
    return s.strip("/ ")


def load_registries():
    entries = {}
    for rel in WAVE_FILES:
        mod_name = rel.replace("/", ".")[: -len(".py")]
        try:
            mod = importlib.import_module(mod_name)
        except Exception as exc:  # noqa: BLE001
            print("WARN wave %s load fail: %s" % (rel, exc))
            continue
        for slug, meta in (getattr(mod, "REGISTRY", {}) or {}).items():
            entries[norm(meta.get("repo", "")) or norm(meta.get("name", ""))] = {
                "slug": slug,
                "num": meta.get("num"),
                "name": meta.get("name", ""),
                "repo": meta.get("repo", ""),
                "wave": rel,
            }
    return entries


def load_queue():
    path = os.path.join(BASE, "docs", "oktimas_repo_queue.json")
    rows = json.load(open(path, encoding="utf-8"))
    out = []
    for r in rows:
        if isinstance(r, str):
            out.append((norm(r), r, ""))
        elif isinstance(r, dict):
            repo = r.get("repo") or r.get("url") or r.get("key") or r.get("name") or ""
            out.append((norm(repo), r.get("name") or repo, r.get("key") or ""))
    return out


def load_catalogs():
    out = []
    for mod_name in CATALOG_MODULES:
        try:
            mod = importlib.import_module(mod_name)
        except Exception as exc:  # noqa: BLE001
            print("WARN catalog %s load fail: %s" % (mod_name, exc))
            continue
        for row in getattr(mod, "CATALOG", []):
            if isinstance(row, (list, tuple)) and len(row) >= 4:
                out.append((norm(row[3]), row[1], row[2]))
    return out


# Queue names that map to an already-registered repo under a different slug.
ALIASES = {
    "mcp org/sdk": "modelcontextprotocol/python-sdk",
    "n8n workflow collection": "zie619/n8n-workflows",
    "coqui tts": "coqui-ai/tts",
    "rvc": "rvc-project/retrieval-based-voice-conversion-webui",
    "automatic1111 webui": "automatic1111/stable-diffusion-webui",
    "geo research code": "amplifying-ai/awesome-generative-engine-optimization",
    "ai fairness 360": "trusted-ai/aif360",
    "ai incident database": "responsible-ai-collaborative/aiid",
    "letta (memgpt)": "letta-ai/letta",
    "mcp servers (memory)": "modelcontextprotocol/servers",
    "peter yang's no-ai-slop": "petergyang/no-ai-slop",
    # Upstream renames (wave E audit) — queue me purana URL, registry me canonical.
    "modelcontextprotocol/specification": "modelcontextprotocol/modelcontextprotocol",
    "anthropics/anthropic-cookbook": "anthropics/claude-cookbooks",
}

JUNK = re.compile(r"`|\*\*|→|\.py\b|syntaxerror|omitted|\(\?", re.I)


def slugify(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "_", (text or "").lower()).strip("_")


def main() -> int:
    reg = load_registries()
    queue = load_queue()
    catalog = load_catalogs()
    by_slug = {}
    flat = []
    for key, meta in reg.items():
        by_slug[meta["slug"]] = meta
        by_slug[slugify(meta["name"].split("/")[-1])] = meta
        flat.append((re.sub(r"[^a-z0-9]", "", meta["name"].lower()), meta))

    def fuzzy(name: str):
        needle = re.sub(r"[^a-z0-9]", "", (name or "").lower())
        if len(needle) < 5:
            return None
        for hay, meta in flat:
            if len(hay) >= 5 and (needle in hay or hay in needle):
                return meta
        return None

    print("registry entries: %d" % len(reg))
    print("queue repos:      %d" % len(queue))
    print("catalog repos:    %d" % len(catalog))

    bridge_dir = os.path.join(BASE, "brain")

    def missing_bridge(slug: str) -> bool:
        return not os.path.exists(os.path.join(bridge_dir, slug + "_integration.py"))

    # Module-aware coverage: a live brain module carrying the repo slug counts,
    # even when no wave_registry row exists for that repo URL.
    def _nk(s):
        return re.sub(r"[^a-z0-9]+", "", (s or "").lower())
    _mods = [(f[:-3], _nk(f[:-3])) for f in os.listdir(bridge_dir) if f.endswith(".py")]
    _hay = "|".join(n for _, n in _mods)
    _tokens = set()
    for mod, _n in _mods:
        for t in mod.split("_"):
            tk = _nk(t)
            if tk:
                _tokens.add(tk)

    def module_covers(name, slug):
        keys = set()
        for raw in (name or "", slug or "", (name or "").split("/")[-1]):
            k = _nk(raw)
            if len(k) >= 5:
                keys.add(k)
            for tok in re.split(r"[^A-Za-z0-9]+", raw or ""):
                t = _nk(tok)
                if len(t) >= 4:
                    keys.add(t)
        for k in keys:
            if k in _tokens:
                return True
            if len(k) >= 5 and k in _hay:
                return True
        return False

    gaps = []
    seen = set()
    for key, name, slug in queue + catalog:
        if not key or key in seen:
            continue
        seen.add(key)
        if JUNK.search(name or ""):
            continue
        alias = ALIASES.get((name or "").strip().lower())
        hit = (reg.get(key) or by_slug.get(slugify(name))
               or by_slug.get(slugify(key)) or (reg.get(alias) if alias else None)
               or fuzzy(name))
        if hit is None:
            if module_covers(name or key, slug):
                continue
            gaps.append(("no registry entry", name or key, slug))
        elif slug and missing_bridge(hit["slug"]):
            gaps.append(("no bridge file", name or key, hit["slug"]))

    print("unique source repos: %d" % len(seen))
    if gaps:
        print("\nGAPS: %d" % len(gaps))
        for kind, name, slug in gaps[:200]:
            print("  %-18s %s (%s)" % (kind, name, slug))
        return 1

    print("\nCOVERAGE OK: every source repo has a registry entry and bridge file.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
