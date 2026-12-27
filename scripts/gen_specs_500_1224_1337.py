# -*- coding: utf-8 -*-
"""Generate curated specs for Hassan's 2026-12-24 500-list (list_id 500_1224_1337).

Every row was live-verified on GitHub first (`scripts/audit_500_1224_1337.py` ->
`brain/data/empire_user_list_500_1224_1337_audit.json`). Rows already present in the
manifest (owned by an earlier list) are NEVER duplicated: they go into the
reused ledger. New rows are classified into an OKTIMAS domain from the repo's
own GitHub description + topics + language, with a summary taken from the
description (never invented).

Writes:
  brain/data/empire_batch_500_1224_1337_specs.json    new rows: num -> [name, domain, summary, []]
  brain/data/empire_batch_500_1224_1337_reused.json   already-owned rows (honesty ledger)
  brain/data/empire_batch_500_1224_1337_stats.json    counts (domains, licences, coverage)
"""
from __future__ import annotations

import ast
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LIST_FILE = ROOT / "brain" / "data" / "empire_user_list_500_1224_1337.txt"
AUDIT_FILE = ROOT / "brain" / "data" / "empire_user_list_500_1224_1337_audit.json"
MANIFEST = ROOT / "brain" / "data" / "empire_specs.json"
OUT_SPECS = ROOT / "brain" / "data" / "empire_batch_500_1224_1337_specs.json"
OUT_REUSED = ROOT / "brain" / "data" / "empire_batch_500_1224_1337_reused.json"
OUT_STATS = ROOT / "brain" / "data" / "empire_batch_500_1224_1337_stats.json"

#: Rows deliberately NOT integrated (honest ledger — never silently dropped).
#: #88 is a C++ framework for building educational malware agents/keyloggers;
#: the owner is a minor, so it is excluded for safety.
EXCLUDED = {
    88: ("richkmeli/Richkware",
         "malware-building framework (keylogger/malware agents) - excluded for safety (minor owner)"),
}

# Ordered classifier: first matching rule wins, result must be a real
# empire_repos.DOMAIN_OPS key (checked at runtime, else "general").
DOMAIN_RULES: list[tuple[str, tuple[str, ...]]] = [
    ("memory", ("memory", "mem0", "memor", "recall", "remember",
                 "context engineering", "second brain", "knowledge retention")),
    ("rag-graph", ("rag", "retrieval", "vector", "embedding", "knowledge graph",
                   "semantic search", "search engine", "crawler", "crawl",
                   "scrap", "web scraping", "document parsing", "pdf parsing",
                   "knowledge base", "indexer", "code graph", "codebase graph")),
    ("benchmark", ("benchmark", "evaluation", "evaluate", "eval ", "evals",
                   "observability", "tracing", "llm ops", "llmops", "promptfoo",
                   "test framework", "testing", "grader", "leaderboard",
                   "profiler", "profiling", "monitoring")),
    ("rl-environment", ("reinforcement learning", "rl ", "rlhf", "gym",
                        "simulation", "robotics", "robot", "game ", "game-",
                        "mujoco", "godot", "physics", "environment for agents")),
    ("post-training-rl", ("post-training", "dpo", "reward model", "grpo",
                          "alignment", "preference data")),
    ("prompt-optimization", ("prompt", "system prompt", "skill", "skills",
                             "taste", "design.md", "persona", "instructions",
                             "writing style", "humanizer")),
    ("self-improvement", ("self-evolv", "self improv", "self-improv", "evolve",
                          "evolution", "genetic", "mutat", "fitness")),
    ("planning", ("planning", "task planning", "todo", "project management",
                  "kanban", "roadmap", "scheduler", "workflow engine",
                  "task management")),
    ("long-context", ("long context", "long-context", "context window",
                      "compression", "summariz", "transcript", "minutes")),
    ("data-synthesis", ("synthetic data", "dataset", "data generation",
                        "data pipeline", "etl ", "data cleaning")),
    ("model-family", ("fine-tun", "finetun", "llm training", "pretrain",
                      "weights", "model zoo", "local llm", "inference engine",
                      "quantiz", "llama", "qwen", "unsloth", "gguf", "vllm")),
    ("inference-serving", ("serving", "server for", "gateway", "router",
                           "proxy", "api gateway", "load balanc", "inference",
                           "llm api", "openrouter", "model proxy")),
    ("interpretability", ("interpretability", "explainab", "mechanistic",
                          "probing", "visualiz", "profiler", "perf")),
    ("neuro-symbolic", ("symbolic", "theorem", "solver", "constraint",
                        "formal", "logic ", "smt ", "sat solver")),
    ("world-model", ("world model", "3d ", "cad", "render", "video generation",
                     "image generation", "diffusion", "game engine", "animation",
                     "blender", "godot", "unity")),
    ("peft-quantization", ("lora", "peft", "qlora", "adapter tuning")),
    ("architecture", ("model architecture", "transformer architecture")),
    ("training-systems", ("distributed training", "training framework",
                          "training system")),
    ("knowledge-edit", ("knowledge editing", "model editing", "unlearning")),
    ("test-time-compute", ("test-time", "test time compute", "self-consistency")),
    ("reasoning", ("reasoning", "chain-of-thought", "chain of thought",
                   "theorem prov", "math solver")),
    ("rl-library", ("rl library", "reinforcement learning library")),
    ("agent-society", ("multi-agent", "multi agent", "agent swarm",
                       "swarm", "orchestrat", "crew", "fleet", "agency",
                       "team of", "delegate", "workflow automation",
                       "agents framework", "agent framework", "agent teams",
                       "subagents", "sub-agents")),
    ("agent-architecture", ("agent", "llm", "claude", "codex", "opencode",
                            "mcp", "model context protocol", "coding assistant",
                            "ai ", "ai-", "harness", "chatbot", "copilot",
                            "deepseek", "gemini", "openai", "assistant",
                            "skill", "skills", "browser", "computer use")),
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
            "crm": "CRM", "seo": "SEO", "openai": "OpenAI", "deepseek": "DeepSeek",
            "gpt-4": "GPT-4", "agent": "Agent", "agents": "Agents", "eval": "Eval",
            "evals": "Evals", "hub": "Hub", "lab": "Lab", "pro": "Pro",
            "plus": "Plus", "app": "App", "apps": "Apps", "bot": "Bot",
            "code": "Code", "graph": "Graph", "flow": "Flow", "kit": "Kit",
            "tools": "Tools", "tool": "Tool", "bench": "Bench", "chat": "Chat",
            "doc": "Docs", "docs": "Docs", "web": "Web", "data": "Data",
            "base": "Base", "cloud": "Cloud", "core": "Core", "open": "Open",
            "sync": "Sync", "search": "Search", "note": "Notes", "notes": "Notes",
            "go": "Go", "rust": "Rust", "java": "Java", "php": "PHP",
            "osint": "OSINT", "tts": "TTS", "stt": "STT", "asr": "ASR",
            "cua": "CUA", "soc": "SOC", "iam": "IAM", "k8s": "K8s",
            "kubernetes": "Kubernetes", "docker": "Docker", "sqlite": "SQLite",
            "postgres": "Postgres", "mysql": "MySQL", "redis": "Redis",
            "gpu": "GPU", "cpu": "CPU", "ml": "ML", "dl": "DL", "cv": "CV",
            "nlp": "NLP", "rl": "RL", "api-first": "API-First"}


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


def load_json(path: Path, default):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def valid_domains() -> set[str]:
    out = {"general"}
    try:
        tree = ast.parse((ROOT / "brain" / "empire_repos.py").read_text(encoding="utf-8"))
        for node in tree.body:
            if isinstance(node, ast.AnnAssign) and getattr(node.target, "id", "") == "DOMAIN_OPS":
                out = set(ast.literal_eval(node.value))
                break
    except Exception:
        pass
    return out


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
            out.append(w)
        else:
            out.append(w.capitalize())
    return " ".join(out)


def classify(desc: str, topics: list, slug: str, lang: str, domains: set[str]) -> str:
    text = ("%s %s %s %s" % (slug, desc, " ".join(topics), lang)).lower()
    for domain, keys in DOMAIN_RULES:
        if domain not in domains:
            continue
        for k in keys:
            if k in text:
                return domain
    return "general" if "general" in domains else sorted(domains)[0]


def short_summary(desc: str, slug: str, limit: int = 240) -> str:
    d = " ".join(str(desc or "").split())
    if not d:
        return "Native adapter for %s." % slug
    if len(d) > limit:
        d = d[:limit].rsplit(" ", 1)[0].rstrip(",;:") + "…"
    if not d.endswith((".", "…", "!")):
        d = d + "."
    return d


def main() -> int:
    rows = parse_list(LIST_FILE)
    audit = load_json(AUDIT_FILE, [])
    audit_by = {str(r.get("slug", "")).lower(): r for r in audit if isinstance(r, dict)}
    manifest = load_json(MANIFEST, [])
    by_slug = {str(r.get("slug", "")).lower(): r for r in manifest if isinstance(r, dict)}
    domains = valid_domains()

    new_specs: dict[str, list] = {}
    reused: list[dict] = []
    not_ok: list[str] = []
    excluded: list[dict] = []
    for num in sorted(rows):
        slug = rows[num]
        key = slug.lower()
        if num in EXCLUDED:
            want, reason = EXCLUDED[num]
            if key != want.lower():
                raise SystemExit("EXCLUDED row mismatch: %s != %s" % (slug, want))
            excluded.append({"num": num, "slug": slug, "reason": reason})
            continue
        old = by_slug.get(key)
        if old is not None:
            reused.append({
                "num": num, "slug": slug,
                "existing_num": old.get("num"),
                "existing_list_id": old.get("list_id"),
                "existing_source": old.get("source"),
                "existing_domain": old.get("domain"),
                "license": old.get("license"),
            })
            continue
        api = (audit_by.get(key) or {}).get("api") or {}
        if not api.get("ok"):
            not_ok.append(slug)
            continue
        desc = str(api.get("description") or "")
        topics = list(api.get("topics") or [])
        lang = str(api.get("language") or "")
        domain = classify(desc, topics, slug, lang, domains)
        new_specs[str(num)] = [prettify_name(slug), domain, short_summary(desc, slug), []]

    lic_new = Counter()
    for num_s in new_specs:
        num = int(num_s)
        api = (audit_by.get(rows[num].lower()) or {}).get("api") or {}
        lic_new[api.get("license_spdx") or "NONE"] += 1
    dom_new = Counter(v[1] for v in new_specs.values())

    OUT_SPECS.write_text(json.dumps(new_specs, indent=1, ensure_ascii=False), encoding="utf-8")
    OUT_REUSED.write_text(json.dumps(reused, indent=1, ensure_ascii=False), encoding="utf-8")
    stats = {
        "list_id": "500_1224_1337",
        "rows": len(rows),
        "new": len(new_specs),
        "reused": len(reused),
        "not_verified": not_ok,
        "excluded": excluded,
        "domains": dict(dom_new.most_common()),
        "licenses_new": dict(lic_new.most_common()),
        "reused_slugs": [r["slug"] for r in reused],
    }
    OUT_STATS.write_text(json.dumps(stats, indent=1, ensure_ascii=False), encoding="utf-8")
    print("rows=%d new=%d reused=%d not_ok=%d excluded=%d"
          % (len(rows), len(new_specs), len(reused), len(not_ok), len(excluded)))
    print("domains:", dict(dom_new.most_common()))
    print("licenses(new):", dict(lic_new.most_common(10)))
    print("sample new:", list(new_specs.items())[:5])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
