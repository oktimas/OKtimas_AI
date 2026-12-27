# -*- coding: utf-8 -*-
"""Strict repo integration audit (no loose word-token matching).

`repo_truth_audit.py` accepts a repo when *any* word token of its name/owner
matches a brain module token, so `desplega-ai/agent-swarm` counted as
integrated because some generic `swarm_*` module exists.

A repo counts here only when:

  1. the exact repo (after display-name aliases) is in a wave registry or repo
     catalog, or
  2. a brain module name carries the repo slug — substring for slugs >= 4
     chars, token-boundary match for 3-char slugs, or
  3. the queue status is INTEGRATED_CLEANROOM_CLIENT.

Junk rows (bug descriptions pasted into the queue) and display-only names are
normalised exactly like `scripts/build_repo_wave_truth.py` does, so the output
is directly usable as that builder's input.

Writes docs/repo_strict_missing.json and docs/repo_truth_missing.json.

Usage: python -B scripts/repo_strict_audit.py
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
    "brain/wave_repos_truth.py",
]
CATALOG_MODULES = [
    "scripts.repo_catalog_c1", "scripts.repo_catalog_c2", "scripts.repo_catalog_c3",
    "scripts.repo_catalog_c4", "scripts.build_repo_wave_151_300",
    "scripts.build_repo_wave_c", "scripts.repo_catalog_f", "scripts.repo_catalog_g",
    "scripts.repo_catalog_h", "scripts.repo_catalog_i", "scripts.repo_catalog_j",
    "scripts.repo_catalog_truth",
]

JUNK = re.compile(r"`|\*\*|→|\.py\b|syntaxerror|omitted|\(\?|\bpoöra\b|escape ho", re.I)

ALIASES = {
    "n8n": "n8n-io/n8n",
    "n8n workflow collection": "zie619/n8n-workflows",
    "mitre atlas data": "mitre-atlas/atlas-data",
    "rvc": "rvc-project/retrieval-based-voice-conversion-webui",
    "stanford storm": "stanford-oval/storm",
    "next.js saas starter": "nextjs/saas-starter",
    "letta (memgpt)": "letta-ai/letta",
    "microsoft graphrag": "microsoft/graphrag",
    "neo4j graphrag (python)": "neo4j/neo4j-graphrag-python",
    "flagembedding (bge)": "flagopen/flagembedding",
    "peter yang's no-ai-slop": "petergyang/no-ai-slop",
    "trycompai open-source crm": "trycompai/crm",
}


def norm_repo(repo: str) -> str:
    s = (repo or "").strip().lower()
    s = s.replace("https://github.com/", "").replace("http://github.com/", "")
    s = s.replace("github.com/", "")
    return s.strip("/ ")


def norm_key(text: str) -> str:
    return re.sub(r"[^a-z0-9]+", "", (text or "").lower())


def registry_repos() -> set:
    out = set()
    for rel in WAVE_FILES:
        mod_name = rel.replace("/", ".")[:-3]
        try:
            mod = importlib.import_module(mod_name)
        except Exception:  # noqa: BLE001
            continue
        for _slug, meta in (getattr(mod, "REGISTRY", {}) or {}).items():
            r = norm_repo(meta.get("repo", "")) or norm_repo(meta.get("name", ""))
            if r:
                out.add(r)
    for mod_name in CATALOG_MODULES:
        try:
            mod = importlib.import_module(mod_name)
        except Exception:  # noqa: BLE001
            continue
        for row in getattr(mod, "CATALOG", []) or []:
            if isinstance(row, (list, tuple)) and len(row) >= 4:
                r = norm_repo(row[3])
                if r:
                    out.add(r)
    return out


def module_keys() -> list:
    brain = os.path.join(BASE, "brain")
    return [norm_key(fn[:-3]) for fn in os.listdir(brain) if fn.endswith(".py")]


def covered(keys, mods, hay, hay_tokens) -> bool:
    for k in keys:
        if len(k) >= 4:
            if k in hay:
                return True
        elif len(k) == 3 and ("_%s_" % k) in hay_tokens:
            return True
        elif len(k) <= 2 and k in mods:
            return True
    return False


def main() -> int:
    queue = json.load(open(os.path.join(BASE, "docs", "oktimas_repo_queue.json"), encoding="utf-8"))
    repos = registry_repos()
    mods = set(module_keys())
    hay = "|".join(mods)
    hay_tokens = "|_" + "_|_".join(mods) + "_|"

    missing, junk, scoped = [], 0, 0
    for row in queue:
        label = (row.get("name") or "") + " " + (row.get("repo") or "")
        if JUNK.search(label):
            junk += 1
            continue
        raw = norm_repo(row.get("repo") or row.get("url") or "")
        if not raw:
            continue
        scoped += 1
        repo = ALIASES.get(raw, raw)
        if repo in repos or row.get("status") == "INTEGRATED_CLEANROOM_CLIENT":
            continue
        parts = [p for p in repo.split("/") if p]
        keys = []
        if parts:
            keys.append(norm_key(parts[-1]))
        if len(parts) > 1:
            keys.append(norm_key(parts[0] + parts[1]))
            keys.append(norm_key(parts[0]))
        keys.append(norm_key((row.get("name") or "").split("/")[-1]))
        keys = [k for k in keys if len(k) >= 2]
        if covered(keys, mods, hay, hay_tokens):
            continue
        missing.append({
            "queue_id": row.get("queue_id"),
            "name": row.get("name"),
            "repo": repo,
            "raw_repo": row.get("repo"),
            "status": row.get("status"),
        })

    for path in ("docs/repo_strict_missing.json", "docs/repo_truth_missing.json"):
        with open(os.path.join(BASE, path), "w", encoding="utf-8") as fh:
            json.dump(missing, fh, ensure_ascii=False, indent=1)

    print("queue rows:        %d" % len(queue))
    print("scoped repos:      %d (junk skipped: %d)" % (scoped, junk))
    pct = 100.0 * (scoped - len(missing)) / scoped if scoped else 0.0
    print("strict integrated: %d (%.2f%%)" % (scoped - len(missing), pct))
    print("strict missing:    %d" % len(missing))
    for rec in missing[:40]:
        print("  %5s  %-38s %s" % (rec["queue_id"], (rec["name"] or "")[:38], rec["repo"]))
    print("wrote docs/repo_strict_missing.json and docs/repo_truth_missing.json")
    return 0 if not missing else 1


if __name__ == "__main__":
    raise SystemExit(main())
