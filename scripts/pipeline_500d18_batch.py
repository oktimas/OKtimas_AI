# -*- coding: utf-8 -*-
"""Pipeline for Hassan's 500-row list (list_id 500d18), one 15-row batch at a time.

Usage
    python scripts/pipeline_500d18_batch.py --batch 3
    python scripts/pipeline_500d18_batch.py --batch 3 --dry-run
    python scripts/pipeline_500d18_batch.py --rows 31-45

What it does (all evidence, no guessing)
  1. slice rows (batch N = rows (N-1)*15+1 .. N*15) from
     brain/data/empire_user_list_500_2026-12-18.txt   (never edited)
  2. GitHub-audit those rows via scripts/audit_list_repos.py
     (results cached per batch in brain/data/_b<N>_500d18_audit.json)
  3. rows already in the manifest are counted as owned by an earlier list and
     skipped (never integrated twice)
  4. for NEW rows fetch the repo description + topics from the GitHub API and
     curate (name, domain, summary, []) into
     brain/data/empire_batch_500d18_generated_specs.json
     plus the slug list brain/data/empire_batch_500d18_generated_slugs.txt
  5. seed the manifest with scripts/seed_batch_specs.py (audit drives licence)
  6. generate native modules with scripts/gen_empire_modules.py
  7. run tests.test_empire_batch_500d18

Cloning is separate on purpose (network-bound, disk-aware, resumable):
    python scripts/clone_multi_dest.py --list brain/data/_b<N>_500d18.txt ...

Exit codes: 0 ok, 1 test/seed failure, 2 bad input.
"""
from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
import time
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_500_2026-12-18.txt"
SPECS_FILE = ROOT / "brain" / "data" / "empire_specs.json"
GEN_SPECS = ROOT / "brain" / "data" / "empire_batch_500d18_generated_specs.json"
GEN_SLUGS = ROOT / "brain" / "data" / "empire_batch_500d18_generated_slugs.txt"

SAFE = re.compile(r"^[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+$")

#: ordered classifier: first matching rule wins, result must be a real
#: empire_repos.DOMAIN_OPS key (checked at runtime, else "general").
DOMAIN_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("memory", ("memory", "mem0", "memor", "recall", "knowledge graph of memory",
                "remember", "context engineering")),
    ("rag-graph", ("rag", "retrieval", "vector", "embedding", "knowledge graph",
                   "semantic search", "search engine", "crawler", "crawl",
                   "scrap", "web scraping", "document parsing", "pdf parsing",
                   "knowledge base")),
    ("benchmark", ("benchmark", "evaluation", "evaluate", "eval ", "eval\"",
                   "observability", "tracing", "llm ops", "llmops", "promptfoo",
                   "test framework", "testing")),
    ("rl-environment", ("reinforcement learning", "rl ", "rlhf", "gym",
                        "simulation", "robotics", "robot", "game ", "game-",
                        "mujoco", "environment for agents")),
    ("prompt-optimization", ("prompt", "system prompt", "skill", "skills",
                             "taste", "design.md", "persona", "instructions")),
    ("agent-society", ("multi-agent", "multi agent", "agent swarm",
                       "swarm", "orchestrat", "crew", "fleet", "agency",
                       "team of", "delegate", "workflow automation",
                       "agents framework", "agent framework")),
    ("planning", ("planning", "task planning", "todo", "project management",
                  "kanban", "roadmap")),
    ("model-family", ("fine-tun", "finetun", "llm training", "pretrain",
                      "weights", "model zoo", "local llm", "inference engine",
                      "quantiz", "llama", "qwen", "unsloth", "gguf")),
    ("post-training-rl", ("post-training", "dpo", "reward model", "grpo",
                          "alignment", "preference data")),
    ("inference-serving", ("serving", "server for", "gateway", "router",
                           "proxy", "api gateway", "load balanc", "inference",
                           "llm api")),
    ("data-synthesis", ("synthetic data", "dataset", "data generation",
                        "data pipeline", "etl ")),
    ("long-context", ("long context", "long-context", "context window",
                      "compression", "summariz")),
    ("interpretability", ("interpretability", "explainab", "mechanistic",
                          "probing", "visualiz")),
    ("neuro-symbolic", ("symbolic", "theorem", "solver", "constraint",
                        "formal", "logic ")),
    ("world-model", ("world model", "3d ", "cad", "render", "video generation",
                     "image generation", "diffusion")),
    ("agent-architecture", ("agent", "llm", "claude", "codex", "opencode",
                            "mcp", "model context protocol", "coding assistant",
                            "ai ", "ai-", "harness", "chatbot", "copilot",
                            "deepseek", "gemini", "openai")),
]

ACRONYMS = {"ai": "AI", "llm": "LLM", "llms": "LLMs", "mcp": "MCP", "cli": "CLI",
            "sdk": "SDK", "api": "API", "ui": "UI", "ux": "UX", "gpt": "GPT",
            "rag": "RAG", "tui": "TUI", "sse": "SSE", "http": "HTTP",
            "json": "JSON", "yaml": "YAML", "sql": "SQL", "db": "DB",
            "os": "OS", "vm": "VM", "ci": "CI", "cd": "CD", "ide": "IDE",
            "n8n": "n8n", "llmops": "LLMOps", "devops": "DevOps",
            "whatsapp": "WhatsApp", "github": "GitHub", "gitlab": "GitLab",
            "youtube": "YouTube", "pdf": "PDF", "ocr": "OCR", "ts": "TS",
            "js": "JS", "py": "Py", "web3": "Web3", "saas": "SaaS",
            "crm": "CRM", "seo": "SEO", "mcp-server": "MCP Server",
            "openai": "OpenAI", "deepseek": "DeepSeek", "gpt-4": "GPT-4",
            "agent": "Agent", "agents": "Agents", "eval": "Eval", "evals": "Evals",
            "hub": "Hub", "lab": "Lab", "pro": "Pro", "plus": "Plus",
            "app": "App", "apps": "Apps", "bot": "Bot", "code": "Code",
            "graph": "Graph", "flow": "Flow", "kit": "Kit", "tools": "Tools",
            "tool": "Tool", "bench": "Bench", "chat": "Chat", "doc": "Doc",
            "docs": "Docs", "web": "Web", "data": "Data", "base": "Base",
            "cloud": "Cloud", "core": "Core", "open": "Open", "sync": "Sync",
            "search": "Search", "note": "Note", "notes": "Notes"}


def parse_list(path: Path) -> dict[int, str]:
    rows: dict[int, str] = {}
    for line in path.read_text(encoding="utf-8-sig", errors="replace").splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        parts = line.split("|")
        if len(parts) >= 2 and parts[0].strip().isdigit():
            rows[int(parts[0].strip())] = parts[1].strip()
    return rows


def prettify_name(slug: str) -> str:
    repo = slug.split("/", 1)[1]
    words = [w for w in re.split(r"[-_.]+", repo) if w]
    if not words:
        return slug
    out = []
    for w in words:
        low = w.lower()
        if low in ACRONYMS:
            out.append(ACRONYMS[low])
        elif any(c.isupper() for c in w[1:]):
            out.append(w)  # already camelCase, keep it
        else:
            out.append(w.capitalize())
    return " ".join(out)


def _github_token() -> str:
    env_file = ROOT / ".env"
    try:
        for line in env_file.read_text(encoding="utf-8", errors="replace").splitlines():
            if "=" in line and not line.strip().startswith("#"):
                k, v = line.split("=", 1)
                if k.strip() in ("GITHUB_TOKEN", "GH_TOKEN") and v.strip():
                    return v.strip()
    except Exception:
        pass
    return ""


def fetch_repo_meta(slug: str, token: str) -> dict:
    headers = {"User-Agent": "oktimas-500d18", "Accept": "application/vnd.github+json"}
    if token:
        headers["Authorization"] = "Bearer " + token
    req = urllib.request.Request("https://api.github.com/repos/" + slug, headers=headers)
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8", errors="replace"))
        return {"ok": True,
                "description": str(data.get("description") or "").strip(),
                "topics": list(data.get("topics") or []),
                "language": data.get("language") or "",
                "archived": bool(data.get("archived")),
                "default_branch": data.get("default_branch") or "",
                "license_spdx": ((data.get("license") or {}).get("spdx_id") or ""),
                "homepage": data.get("homepage") or ""}
    except Exception as exc:  # noqa: BLE001
        return {"ok": False, "error": "%s: %s" % (type(exc).__name__, exc)}


def classify(desc: str, topics: list, slug: str, valid_domains: set[str]) -> str:
    text = ("%s %s %s" % (slug, desc, " ".join(topics))).lower()
    for domain, keys in DOMAIN_RULES:
        if domain not in valid_domains:
            continue
        for k in keys:
            if k in text:
                return domain
    return "general" if "general" in valid_domains else sorted(valid_domains)[0]


def short_summary(desc: str, slug: str) -> str:
    d = " ".join(desc.split())
    if not d:
        return "Native adapter for %s." % slug
    if len(d) > 240:
        cut = d[:240].rsplit(" ", 1)[0].rstrip(",;:")
        d = cut + "…"
    if not d.endswith("."):
        d = d + "."
    return d


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def run(cmd: list[str], timeout: int = 1800) -> int:
    print("$ " + " ".join(cmd), flush=True)
    proc = subprocess.run(cmd, cwd=str(ROOT))
    return proc.returncode


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="500d18 batch pipeline (15 rows per batch)")
    ap.add_argument("--batch", type=int, default=0)
    ap.add_argument("--rows", default="")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--skip-tests", action="store_true")
    args = ap.parse_args(argv)

    rows = parse_list(LIST_FILE)
    if args.rows:
        lo, hi = [int(x) for x in args.rows.split("-", 1)]
        batch_no = 0
    elif args.batch:
        lo = (args.batch - 1) * 15 + 1
        hi = args.batch * 15
        batch_no = args.batch
    else:
        print("give --batch N or --rows A-B")
        return 2
    hi = min(hi, 500)
    window = {n: rows[n] for n in range(lo, hi + 1) if n in rows}
    if not window:
        print("empty window", lo, hi)
        return 2
    label = "b%d" % batch_no if batch_no else "r%d_%d" % (lo, hi)
    list_txt = ROOT / "brain" / "data" / ("_b%s_500d18.txt" % batch_no) if batch_no else ROOT / "brain" / "data" / ("_%s_500d18.txt" % label)
    list_txt.write_text("\n".join("%d|%s" % (n, window[n]) for n in sorted(window)) + "\n",
                        encoding="utf-8")
    audit_file = ROOT / "brain" / "data" / ("_b%s_500d18_audit.json" % batch_no) if batch_no else \
        ROOT / "brain" / "data" / ("_%s_500d18_audit.json" % label)

    # 1. audit (cached per batch)
    audit = load_json(audit_file, [])
    audited = {str(a.get("slug", "")).lower() for a in audit if isinstance(a, dict) and a.get("slug")}
    missing_audit = [s for s in window.values() if s.lower() not in audited]
    if missing_audit:
        rc = run([sys.executable, "-X", "utf8", "-B", "scripts/audit_list_repos.py",
                  "--list", str(list_txt), "--out", str(audit_file)])
        if rc != 0 and not audit_file.is_file():
            print("audit failed rc=%s" % rc)
            return 1
        audit = load_json(audit_file, [])
    by_slug = {str(a.get("slug", "")).lower(): a for a in audit if isinstance(a, dict)}
    not_ok = [s for s in window.values()
              if not ((by_slug.get(s.lower()) or {}).get("api") or {}).get("ok")]
    if not_ok:
        print("AUDIT NOT OK (left unresolved, not invented): %s" % not_ok)

    # 2. existing vs new
    manifest = load_json(SPECS_FILE, []) or []
    have = {str(r.get("slug", "")).lower() for r in manifest}
    existing = [s for s in window.values() if s.lower() in have]
    new = [s for s in window.values() if s.lower() not in have
           and s.lower() not in {x.lower() for x in not_ok}]
    print("batch rows=%d existing=%d new=%d not_audited_ok=%d"
          % (len(window), len(existing), len(new), len(not_ok)))

    # 3. descriptions for new rows (cache)
    desc_file = ROOT / "brain" / "data" / ("_b%s_500d18_desc.json" % batch_no) if batch_no else \
        ROOT / "brain" / "data" / ("_%s_500d18_desc.json" % label)
    desc_cache = load_json(desc_file, {})
    token = _github_token()
    for slug in new:
        if slug.lower() in desc_cache and desc_cache[slug.lower()].get("ok"):
            continue
        desc_cache[slug.lower()] = fetch_repo_meta(slug, token)
        time.sleep(0.05)
    desc_file.write_text(json.dumps(desc_cache, indent=1, ensure_ascii=False), encoding="utf-8")

    # 4. curate
    import ast  # noqa: E402 - locals to keep the startup import-free
    valid_domains = {"general"}
    try:
        _tree = ast.parse((ROOT / "brain" / "empire_repos.py").read_text(encoding="utf-8"))
        for _node in _tree.body:
            if isinstance(_node, ast.AnnAssign) and getattr(_node.target, "id", "") == "DOMAIN_OPS":
                valid_domains = set(ast.literal_eval(_node.value))
                break
    except Exception:
        pass
    gen_specs = load_json(GEN_SPECS, {})
    if not isinstance(gen_specs, dict):
        gen_specs = {}
    gen_slugs = []
    if GEN_SLUGS.is_file():
        gen_slugs = [x.strip() for x in GEN_SLUGS.read_text(encoding="utf-8").splitlines()
                     if x.strip() and not x.strip().startswith("#")]
    known_slugs = {x.lower() for x in gen_slugs}
    added_rows = []
    for num in sorted(window):
        slug = window[num]
        if slug.lower() in have:
            continue
        if slug.lower() in {x.lower() for x in not_ok}:
            continue
        meta = desc_cache.get(slug.lower(), {}) or {}
        desc = str(meta.get("description") or "")
        topics = list(meta.get("topics") or [])
        domain = classify(desc, topics, slug, valid_domains)
        name = prettify_name(slug)
        summary = short_summary(desc, slug)
        gen_specs[str(num)] = [name, domain, summary, []]
        if slug.lower() not in known_slugs:
            gen_slugs.append(slug)
            known_slugs.add(slug.lower())
        added_rows.append((num, slug, name, domain, summary))
    for num, slug, name, domain, summary in added_rows:
        print("  + %-3d %-52s %-20s %s" % (num, slug, domain, summary[:70]))
    if args.dry_run:
        print("dry run — nothing written")
        return 0
    GEN_SPECS.write_text(json.dumps(gen_specs, indent=1, ensure_ascii=False), encoding="utf-8")
    GEN_SLUGS.write_text("# generated by scripts/pipeline_500d18_batch.py\n" +
                         "\n".join(gen_slugs) + "\n", encoding="utf-8")

    # 5. seed + 6. generate modules (retry: another session may hold the manifest)
    import time as _time
    rc = 1
    for _attempt in range(4):
        rc = run([sys.executable, "-X", "utf8", "-B", "scripts/seed_batch_specs.py",
                  "--specs", "brain.specs_500d18",
                  "--list", str(LIST_FILE), "--list-id", "500d18",
                  "--audit", str(audit_file)])
        if rc == 0:
            break
        print("seed attempt %d failed rc=%s; retrying in 15s" % (_attempt + 1, rc), flush=True)
        _time.sleep(15)
    if rc != 0:
        print("seed failed rc=%s" % rc)
        return 1
    rc = 1
    for _attempt in range(4):
        rc = run([sys.executable, "-X", "utf8", "-B", "scripts/gen_empire_modules.py"])
        if rc == 0:
            break
        print("module generation attempt %d failed rc=%s; retrying in 10s" % (_attempt + 1, rc), flush=True)
        _time.sleep(10)
    if rc != 0:
        print("module generation failed rc=%s" % rc)
        return 1

    # 7. tests
    if not args.skip_tests:
        rc = run([sys.executable, "-X", "utf8", "-B", "-m", "unittest",
                  "tests.test_empire_batch_500d18"])
        if rc != 0:
            print("TESTS FAILED rc=%s" % rc)
            return 1

    stamp = datetime.now(timezone.utc).isoformat(timespec="seconds")
    print("BATCH_DONE rows=%d..%d existing=%d new=%d at %s"
          % (lo, hi, len(existing), len(added_rows), stamp))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
