"""Resolve GitHub owner/repo for queue entries that had names only.

Queries the public GitHub search API (unauthenticated, 10 req/min) and caches
results in docs/repo_resolution_f.json. Idempotent: already-resolved names are
skipped.

Usage:
    python -B scripts/resolve_missing_repos.py
"""

from __future__ import annotations

import json
import os
import time
import urllib.parse
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
BASE = os.path.dirname(HERE)
OUT = os.path.join(BASE, "docs", "repo_resolution_f.json")

# queue_id -> (display name, search query hint)
TARGETS = [
    (81, "OpenAI Agents SDK", "openai-agents-python"),
    (93, "MCP Servers", "modelcontextprotocol servers"),
    (94, "MCP Org/SDK", "modelcontextprotocol python-sdk"),
    (109, "n8n Workflow Collection", "n8n-workflows"),
    (110, "Awesome n8n Templates", "awesome-n8n-templates"),
    (116, "Claude Code", "claude-code"),
    (123, "Awesome Cursor Rules", "awesome-cursorrules"),
    (128, "LibreChat", "LibreChat"),
    (141, "Awesome RLHF", "Awesome-RLHF"),
    (149, "LTX-Video", "LTX-Video"),
    (152, "MoneyPrinterTurbo", "MoneyPrinterTurbo"),
    (153, "ShortGPT", "ShortGPT"),
    (155, "SadTalker", "SadTalker"),
    (156, "LivePortrait", "LivePortrait"),
    (157, "Wav2Lip", "Wav2Lip"),
    (158, "Coqui TTS", "TTS coqui"),
    (164, "RVC", "Retrieval-based-Voice-Conversion-WebUI"),
    (167, "AudioCraft", "audiocraft"),
    (168, "ACE-Step", "ACE-Step"),
    (169, "YuE", "YuE"),
    (170, "DiffRhythm", "DiffRhythm"),
    (171, "Stable Audio Tools", "stable-audio-tools"),
    (172, "Demucs", "demucs"),
    (173, "ComfyUI-Manager", "ComfyUI-Manager"),
    (175, "Diffusers", "diffusers"),
    (176, "Fooocus", "Fooocus"),
    (177, "AUTOMATIC1111 WebUI", "stable-diffusion-webui"),
    (178, "Kohya_ss", "kohya_ss"),
    (179, "AI-Toolkit", "ai-toolkit"),
    (181, "IP-Adapter", "IP-Adapter"),
    (182, "InstantID", "InstantID"),
    (183, "GEO Research Code", "generative-engine-optimization"),
    (184, "llms.txt", "llms-txt"),
    (185, "Schema.org", "schemaorg"),
    (188, "Advertools", "advertools"),
    (190, "Vale", "vale"),
    (192, "Stanford STORM", "storm"),
    (193, "Responsible AI Toolbox", "responsible-ai-toolbox"),
    (195, "AI Fairness 360", "AIF360"),
    (198, "AI Incident Database", "aiid"),
    (199, "Next.js SaaS Starter", "saas-starter"),
    (201, "Open SaaS", "open-saas"),
    (203, "Chatbot UI", "chatbot-ui"),
    (322, "LanceDB", "lancedb"),
    (324, "Microsoft GraphRAG", "graphrag"),
    (325, "LightRAG", "LightRAG"),
    (331, "rerankers", "rerankers"),
    (333, "rank_bm25", "rank_bm25"),
    (334, "LLMLingua", "LLMLingua"),
    (335, "GPTCache", "GPTCache"),
    (338, "LoCoMo", "locomo"),
    (339, "RAG Techniques", "RAG_Techniques"),
    (360, "Peter Yang's no-ai-slop", "no-ai-slop"),
    (361, "trycompai open-source CRM", "crm trycompai"),
    (363, "genesis-blackbox", "blackbox genesis"),
]


def load_cache() -> dict:
    if os.path.exists(OUT):
        try:
            return json.load(open(OUT, encoding="utf-8"))
        except Exception:
            return {}
    return {}


def search(query: str) -> dict | None:
    q = urllib.parse.quote(query + " in:name")
    url = "https://api.github.com/search/repositories?q=%s&sort=stars&order=desc&per_page=5" % q
    req = urllib.request.Request(url, headers={"User-Agent": "oktimas-resolver"})
    try:
        with urllib.request.urlopen(req, timeout=25) as resp:
            data = json.loads(resp.read().decode("utf-8"))
    except Exception as exc:  # noqa: BLE001
        print("  search fail:", query, type(exc).__name__, exc)
        return None
    items = data.get("items") or []
    for it in items:
        return {
            "full_name": it["full_name"],
            "stars": it.get("stargazers_count", 0),
            "license": ((it.get("license") or {}).get("spdx_id") or "unverified"),
            "language": it.get("language") or "",
            "description": (it.get("description") or "")[:160],
            "archived": bool(it.get("archived")),
        }
    return None


def main() -> int:
    cache = load_cache()
    todo = [(qid, name, hint) for qid, name, hint in TARGETS if str(qid) not in cache]
    print("resolving %d of %d (cached %d)" % (len(todo), len(TARGETS), len(cache)))
    for i, (qid, name, hint) in enumerate(todo, 1):
        print("[%d/%d] %s -> %s" % (i, len(todo), name, hint))
        hit = search(hint)
        if hit:
            cache[str(qid)] = {"queue_id": qid, "name": name, "query": hint, **hit}
            print("   =", hit["full_name"], hit["stars"], hit["license"])
        else:
            cache[str(qid)] = {"queue_id": qid, "name": name, "query": hint,
                               "full_name": None, "error": "no result"}
            print("   = NO RESULT")
        with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(cache, fh, indent=1, ensure_ascii=False)
        time.sleep(7)
    ok = sum(1 for v in cache.values() if v.get("full_name"))
    print("done: %d resolved, %d unresolved" % (ok, len(cache) - ok))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
