"""Classify the 635 cloned-but-not-integrated repos into OKTIMAS domains.

Signals (all measured, deterministic):
    * repo name tokens (camelCase split)          weight 3
    * GitHub topics                               weight 3
    * GitHub description                          weight 1
    * primary language                            (category hint, weight 1)

A repo goes to the best-scoring category when its score >= 2, else `general`.

Output: brain/data/programme_b4_seed.txt  (num|name|slug|category)
        docs/PROGRAMME_B4_CLASSIFY.md    (per-domain counts + samples)
"""
from __future__ import annotations

import json
import re
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "brain" / "data"

# category -> keywords (short words must match a whole token, longer ones substring)
RULES = [
    ("memory", ["memory", "mem", "recall", "remember", "mnemo", "brain", "cortex", "engram",
                "context", "knowledge", "wiki", "notes", "embed", "embedding", "vector", "rag",
                "graph", "kb", "cache", "index", "mem0", "memgpt", "graphiti", "memori",
                "semantic", "retrieval", "long-term"]),
    ("agents", ["agent", "swarm", "crew", "team", "orchestrat", "workflow", "autogen",
                "langgraph", "mcp", "harness", "copilot", "assistant", "buddy", "bot",
                "llm", "gpt", "openhands", "dify", "n8n", "claude", "skill", "skills",
                "tool", "tools", "prompt", "chatbot", "ai"]),
    ("web3", ["web3", "ethereum", "solana", "bitcoin", "blockchain", "wallet", "token",
              "nft", "defi", "swap", "chain", "solidity", "evm", "crypto", "staking", "dex",
              "smartcontract", "onchain", "hardhat", "foundry", "viem", "wagmi", "contracts",
              "ledger", "mining"]),
    ("security", ["security", "secur", "vuln", "malware", "recon", "osint", "pentest",
                  "exploit", "cve", "threat", "hunt", "firewall", "waf", "garak", "nmap",
                  "ssl", "tls", "cert", "suricata", "zeek", "yara", "sigma", "iam", "oauth",
                  "sso", "ldap", "keycloak", "jwt", "auth", "honeypot", "ids", "ips",
                  "casbin", "opa", "openfga", "spicedb", "vault", "secrets", "crack",
                  "bruteforce", "phish", "ransom", "ctf", "forensic", "incident",
                  "privacy", "encrypt", "cryptography", "password", "2fa", "fido", "webauthn",
                  "vulnerability", "exploit", "malware", "antivirus", "sandbox"]),
    ("finance", ["finance", "trade", "trading", "stock", "quant", "tax", "invoice", "billing",
                 "payment", "pay", "bank", "cfo", "erp", "accounting", "payroll", "budget",
                 "expense", "fintech", "bookkeep", "investment", "portfolio", "market",
                 "crypto", "banking", "credit", "loan", "insurance", "subscription"]),
    ("legal", ["legal", "law", "compliance", "gdpr", "terms", "license", "policy", "regulat",
               "court", "contract", "attorney", "lawyer", "tax"]),
    ("marketing", ["marketing", "seo", "ads", "advert", "growth", "funnel", "crm", "sales",
                   "lead", "shopify", "ecommerce", "shop", "store", "cart", "checkout",
                   "campaign", "brand", "content", "publish", "analytics", "affiliate",
                   "newsletter", "social-media", "influencer"]),
    ("social", ["chat", "slack", "discord", "telegram", "whatsapp", "mattermost", "bridge",
                "message", "notify", "ntfy", "push", "sms", "mail", "email", "newsletter",
                "twitter", "reddit", "mastodon", "bluesky", "nostr", "matrix", "irc",
                "forum", "comment", "poll", "vote", "zulip", "element", "community"]),
    ("media", ["video", "audio", "music", "image", "photo", "film", "movie", "camera", "draw",
               "paint", "render", "animation", "anim", "ffmpeg", "media", "stream", "player",
               "graphic", "chart", "design", "manim", "obs", "podcast", "tts", "speech",
               "voice", "asr", "transcri", "subtitle", "blender", "mesh", "cad", "3d",
               "sprite", "font", "svg", "codec", "cinema", "slicer", "g-code", "gcode",
               "audio", "sound", "music", "video", "image", "render", "animation"]),
    ("gaming", ["game", "unity", "godot", "emulator", "rpg", "minecraft", "roguelike",
                "chess", "poker", "doom", "quake", "wotlk", "azeroth", "arcade", "retro",
                "gameplay", "pokemon", "mario", "zelda", "dungeon", "gaming", "game-engine",
                "game-server", "mmorpg"]),
    ("science", ["science", "bio", "chem", "physics", "astro", "genom", "gene", "protein",
                 "lab", "math", "nlp", "vision", "ocr", "dataset", "train", "neural",
                 "deep", "torch", "transformers", "quantum", "fem", "cfd", "climate",
                 "weather", "geo", "gis", "earth", "ocean", "medical", "health", "clinic",
                 "ehr", "fhir", "dicom", "disease", "drug", "molecule", "material",
                 "stat", "numer", "optimi", "signal", "fmri", "eeg", "ecg", "cancer",
                 "llm", "machine-learning", "deep-learning", "data-science", "research",
                 "scientific", "biology", "genomics", "bioinformatics", "chemistry",
                 "physics", "astronomy", "simulation", "benchmark", "evaluation", "eval",
                 "language-model", "speech-recognition", "computer-vision"]),
    ("devtools", ["dev", "code", "cli", "git", "lint", "format", "build", "ci", "cd", "docker",
                  "k8s", "kubernetes", "terraform", "infra", "server", "deploy", "monitor",
                  "log", "trace", "metric", "prometheus", "grafana", "ide", "editor", "vim",
                  "neovim", "vscode", "terminal", "shell", "dotfiles", "package", "npm",
                  "pypi", "wasm", "compiler", "rust", "golang", "bench", "criterion", "ycsb",
                  "tunnel", "proxy", "gateway", "router", "dns", "vpn", "ssh",
                  "pipeline", "release", "version", "debug", "devops", "container",
                  "cli-tool", "command-line", "developer-tools", "test-framework", "mocking",
                  "benchmark", "profiler", "linter", "formatter", "git-hooks", "ci-cd"]),
    ("data", ["db", "sql", "database", "sqlite", "postgres", "mysql", "mongo", "redis", "kafka",
              "queue", "etl", "dataframe", "parquet", "csv", "duckdb", "clickhouse", "elastic",
              "search", "spark", "warehouse", "lake", "ckan", "crawl", "scraper", "spider",
              "extract", "parser", "scraping", "mining", "pandas", "data", "big-data",
              "streaming", "analytics", "pipeline", "data-engineering", "storage", "database",
              "time-series", "nosql", "orm", "migration", "indexing", "full-text-search"]),
    ("web", ["web", "http", "api", "sdk", "client", "framework", "fastapi", "flask", "django",
             "express", "react", "vue", "angular", "frontend", "next", "blog", "cms", "site",
             "docs", "doc", "ui", "ux", "css", "html", "tailwind", "component", "template",
             "theme", "desktop", "android", "ios", "flutter", "mobile", "electron", "tauri",
             "browser", "extension", "plugin", "dashboard", "website", "webapp", "web-app",
             "landing", "portfolio", "static-site", "static-site-generator", "markdown"]),
    ("business", ["bos", "hr", "portal", "admin", "management", "manager", "workspace",
                  "project", "task", "ticket", "support", "helpdesk", "workflow", "crm",
                  "planning", "scheduler", "calendar", "meeting", "event", "booking",
                  "reservation", "inventory", "crm", "erp", "organization", "team"]),
    ("knowledge", ["knowledge", "wiki", "graph", "ontology", "semantic", "rdf", "sparql",
                   "wikidata", "schema", "taxonomy", "knowledge-graph", "kg", "linked-data",
                   "json-ld", "owl", "triplestore"]),
    ("context", ["context", "compress", "summary", "summar", "token", "prompt", "chunk",
                 "compression", "long-context"]),
    ("research", ["paper", "research", "academic", "scholar", "citation", "bibtex", "arxiv",
                  "journal", "survey", "bibliography", "doi", "openalex", "crossref"]),
    ("voice", ["voip", "sip", "webrtc", "telephony", "call", "asterisk", "pjsip",
               "phone", "ivr", "dialer", "conference", "audio-call"]),
]

LANG_HINTS = {
    "go": "devtools", "rust": "devtools", "c": "devtools", "c++": "devtools",
    "java": "devtools", "kotlin": "devtools", "php": "web", "javascript": "web",
    "typescript": "web", "html": "web", "css": "web", "shell": "devtools",
    "dart": "web", "swift": "web", "ruby": "web", "python": "science",
}

CATEGORY_TO_DOMAIN = {
    "memory": "memory", "agents": "agents", "web3": "web3", "security": "soc",
    "finance": "finance", "legal": "legal", "marketing": "marketing", "social": "social",
    "media": "media", "gaming": "simulation", "science": "research",
    "devtools": "dev-toolchain", "data": "vector", "web": "product",
    "business": "business", "knowledge": "kg", "context": "context",
    "research": "research", "voice": "voice", "general": "general",
}


def tokens_of(text: str) -> set:
    parts = re.sub(r"[^A-Za-z0-9]+", " ", text).split()
    out = set()
    for part in parts:
        out.add(part.lower())
        out.update(t.lower() for t in re.findall(r"[A-Z]+(?=[A-Z][a-z])|[A-Z]?[a-z]+", part))
    return out


def hits(text: str, kws: list) -> int:
    if not text:
        return 0
    toks = tokens_of(text)
    low = text.lower()
    n = 0
    for kw in set(kws):
        if len(kw) < 5:
            if kw in toks:
                n += 1
        elif kw in low:
            n += 1
    return n


def classify(slug: str, info: dict) -> tuple[str, float]:
    repo = slug.split("/")[-1]
    desc = str(info.get("desc") or "")
    topics = " ".join(info.get("topics") or [])
    lang = str(info.get("lang") or "").lower()
    best, best_score = "general", 0.0
    for cat, kws in RULES:
        score = 3.0 * hits(repo, kws) + 3.0 * hits(topics, kws) + 1.0 * hits(desc, kws)
        if LANG_HINTS.get(lang) == cat:
            score += 0.5
        if score > best_score + 0.01:
            best, best_score = cat, score
    if best_score < 2.0:
        return "general", 0.0
    return best, best_score


def main() -> int:
    slugs = (ROOT / "_cloned_gaps.txt").read_text(encoding="utf-8").split()
    descs = json.loads((DATA / "_b4_descriptions.json").read_text(encoding="utf-8"))
    seeds, by_cat, examples = [], defaultdict(list), {}
    for i, slug in enumerate(slugs, 1):
        info = descs.get(slug, {})
        cat, score = classify(slug, info)
        name = slug.split("/")[-1]
        by_cat[cat].append(slug)
        examples.setdefault(cat, []).append("%s (%s)" % (slug, (info.get("desc") or "")[:50]))
        seeds.append("%d|%s|%s|%s" % (i, name, slug, cat))
    (DATA / "programme_b4_seed.txt").write_text("\n".join(seeds) + "\n", encoding="utf-8")

    lines = ["# Programme B4 — cloned-but-not-integrated repos classification", "",
             "Signals: repo name (3), GitHub topics (3), GitHub description (1), language hint (0.5).", "",
             "| domain | count | samples |", "|---|---:|---|"]
    for cat, items in sorted(by_cat.items(), key=lambda kv: -len(kv[1])):
        lines.append("| %s | %d | %s |" % (cat, len(items), ", ".join(examples[cat][:3])))
    lines += ["", "Total: **%d**" % len(slugs)]
    (ROOT / "docs" / "PROGRAMME_B4_CLASSIFY.md").write_text("\n".join(lines) + "\n",
                                                           encoding="utf-8")
    print({k: len(v) for k, v in sorted(by_cat.items(), key=lambda kv: -len(kv[1]))})
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
