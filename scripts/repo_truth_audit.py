"""Authoritative repo integration audit.

For every repo in docs/oktimas_repo_queue.json, decide whether it is really
integrated into OKTIMAS by checking (in order):

  1. wave registries (brain/wave_repos*.py REGISTRY) — canonical repo entries
  2. repo catalogs (repo_catalog_*.py / build_repo_wave_*.py CATALOG)
  3. an actual module file in brain/ whose name carries the repo slug
     (covers <slug>_integration.py, <slug>_layer.py, repoNNN_<slug>.py,
      empire_<owner>_<repo>_integration.py)

Outputs:
  docs/REPO_TRUTH_REPORT.md          human summary + missing table
  docs/repo_truth_missing.json       machine list of missing repos
  docs/repo_truth_integrated.json    machine list of integrated repos

Exit 0 = every queue repo integrated, 1 = gaps remain.

Usage: python -B scripts/repo_truth_audit.py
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
    "brain/wave_repos.py", "brain/wave_repos_c.py", "brain/wave_repos_d.py",
    "brain/wave_repos_e.py", "brain/wave_repos_f.py", "brain/wave_repos_g.py",
    "brain/wave_repos_h.py", "brain/wave_repos_i.py", "brain/wave_repos_j.py",
]
CATALOG_MODULES = [
    "repo_catalog_c1", "repo_catalog_c2", "repo_catalog_c3", "repo_catalog_c4",
    "build_repo_wave_151_300", "build_repo_wave_c", "repo_catalog_f",
    "repo_catalog_g", "repo_catalog_h", "repo_catalog_i", "repo_catalog_j",
]


def norm_repo(repo: str) -> str:
    s = (repo or "").strip().lower()
    s = s.replace("https://github.com/", "").replace("http://github.com/", "")
    s = s.replace("github.com/", "")
    return s.strip("/ ")


def norm_key(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", (text or "").lower())


def load_queue():
    path = os.path.join(BASE, "docs", "oktimas_repo_queue.json")
    return json.load(open(path, encoding="utf-8"))


def load_wave_repos():
    repos = set()
    for rel in WAVE_FILES:
        mod_name = rel.replace("/", ".")[:-3]
        try:
            mod = importlib.import_module(mod_name)
        except Exception:  # noqa: BLE001
            continue
        for _slug, meta in (getattr(mod, "REGISTRY", {}) or {}).items():
            r = norm_repo(meta.get("repo", "")) or norm_repo(meta.get("name", ""))
            if r:
                repos.add(r)
    return repos


def load_catalog_repos():
    repos = set()
    for mod_name in CATALOG_MODULES:
        try:
            mod = importlib.import_module(mod_name)
        except Exception:  # noqa: BLE001
            continue
        for row in getattr(mod, "CATALOG", []) or []:
            if isinstance(row, (list, tuple)) and len(row) >= 4:
                r = norm_repo(row[3])
                if r:
                    repos.add(r)
    return repos


def build_module_index():
    """Return list of (module_name, normalized_module_name)."""
    out = []
    brain = os.path.join(BASE, "brain")
    for fn in os.listdir(brain):
        if not fn.endswith(".py"):
            continue
        mod = fn[:-3]
        out.append((mod, norm_key(mod)))
    return out


JUNK = re.compile(r"`|\*\*|→|\.py\b|syntaxerror|omitted|\(\?|\bpoöra\b|escape ho", re.I)


def repo_keys(row) -> set:
    """Normalized slug candidates + word tokens for a queue row."""
    keys = set()
    repo = row.get("repo") or row.get("url") or ""
    name = row.get("name") or ""
    repo_path = norm_repo(repo)
    parts = [p for p in repo_path.split("/") if p]
    owner = parts[0] if len(parts) > 1 else ""
    for raw in (parts[-1] if parts else "", owner, name.split("/")[-1], name):
        k = norm_key(raw)
        if len(k) >= 2:
            keys.add(k)
        # word tokens (spaces, parens, dashes already split by norm_repo on name)
        for tok in re.split(r"[^A-Za-z0-9]+", raw):
            t = norm_key(tok)
            if len(t) >= 4:
                keys.add(t)
    return keys


STOPWORDS = {
    "data", "open", "docs", "test", "tests", "code", "api", "the", "for",
    "and", "with", "from", "into", "your", "this", "that", "python", "list",
    "awesome", "integration", "layer", "tool", "tools", "agent", "agents",
    "model", "models", "llm", "llms", "lang", "small", "large", "learning",
    "guide", "handbook", "book", "ready", "based", "using", "about", "best",
}


_TOKEN_INDEX = None
_FULL_NORMS = None
_HAYSTACK = None


def _build_index(module_index):
    global _TOKEN_INDEX, _FULL_NORMS, _HAYSTACK
    tok = {}
    full = []
    for mod, nmod in module_index:
        if len(nmod) < 2:
            continue
        full.append((nmod, mod))
        for t in mod.split("_"):
            nt = norm_key(t)
            if nt:
                tok.setdefault(nt, mod)
    _TOKEN_INDEX = tok
    _FULL_NORMS = full
    _HAYSTACK = "|".join(nmod for nmod, _ in full)


def module_matches(keys, module_index) -> list:
    """Match queue keys to brain modules (token index + len>=6 substring)."""
    if _TOKEN_INDEX is None:
        _build_index(module_index)
    hits = set()
    for key in keys:
        if key in STOPWORDS:
            continue
        if key in _TOKEN_INDEX:
            hits.add(_TOKEN_INDEX[key])
            continue
        if len(key) >= 5 and key in _HAYSTACK:
            for nmod, mod in _FULL_NORMS:
                if key in nmod:
                    hits.add(mod)
                    break
    return sorted(hits)


def main() -> int:
    queue = load_queue()
    wave = load_wave_repos()
    catalog = load_catalog_repos()
    module_index = build_module_index()

    integrated, missing = [], []
    junk_skipped = 0
    for row in queue:
        label = (row.get("name") or "") + " " + (row.get("repo") or "")
        if JUNK.search(label):
            junk_skipped += 1
            continue
        repo_n = norm_repo(row.get("repo") or row.get("url") or "")
        keys = repo_keys(row)
        modhits = module_matches(keys, module_index)
        in_wave = bool(repo_n and (repo_n in wave or repo_n in catalog))
        # also accept a queue-status that proves a clean-room/client integration
        status_ok = row.get("status") in (
            "INTEGRATED_CLEANROOM_CLIENT",
        )
        rec = {
            "queue_id": row.get("queue_id"),
            "name": row.get("name"),
            "repo": row.get("repo"),
            "status": row.get("status"),
        }
        if in_wave or modhits or status_ok:
            rec["signal"] = []
            if in_wave:
                rec["signal"].append("wave/catalog registry")
            if modhits:
                rec["signal"].append("module:" + modhits[0])
            if status_ok:
                rec["signal"].append("status:" + row.get("status"))
            integrated.append(rec)
        else:
            missing.append(rec)

    total = len(integrated) + len(missing)
    os.makedirs(os.path.join(BASE, "docs"), exist_ok=True)
    with open(os.path.join(BASE, "docs", "repo_truth_missing.json"), "w", encoding="utf-8") as f:
        json.dump(missing, f, ensure_ascii=False, indent=1)
    with open(os.path.join(BASE, "docs", "repo_truth_integrated.json"), "w", encoding="utf-8") as f:
        json.dump(integrated, f, ensure_ascii=False, indent=1)

    md = ["# REPO TRUTH AUDIT", "",
          "_authoritative: queue x (wave registry | brain module | clean-room status)_", "",
          "| metric | value |", "|---|---|",
          "| queue repos | %d |" % total,
          "| integrated | %d |" % len(integrated),
          "| missing | %d |" % len(missing),
          "| coverage | %.2f%% |" % (100.0 * len(integrated) / total if total else 0), "",
          "## Missing repos", "", "| # | queue_id | name | repo | status |", "|---|---|---|---|---|"]
    for i, rec in enumerate(missing, 1):
        md.append("| %d | %s | %s | %s | %s |" % (
            i, rec["queue_id"], rec["name"], rec["repo"], rec["status"]))
    with open(os.path.join(BASE, "docs", "REPO_TRUTH_REPORT.md"), "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")

    print("queue entries: %d (scoped repos: %d)" % (len(queue), total))
    print("integrated:   %d (%.2f%%)" % (len(integrated), 100.0 * len(integrated) / total if total else 0))
    print("missing:      %d" % len(missing))
    print("junk/non-repo entries skipped: %d" % junk_skipped)
    print("wrote docs/REPO_TRUTH_REPORT.md, docs/repo_truth_missing.json")
    if missing:
        print("\nfirst 30 missing:")
        for rec in missing[:30]:
            print("  %4s  %-40s %s" % (rec["queue_id"], (rec["name"] or "")[:40], rec["repo"]))
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
