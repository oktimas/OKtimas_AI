# Batch: 46 memory repos -> empire specs + canon extensions (Hassan, 2026-12-07).
# Backs up specs json, appends specs, extends programme_extensions EXTRA_SLUGS.
import json
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPECS = ROOT / "brain" / "data" / "empire_specs.json"
EXT = ROOT / "brain" / "programme_extensions.py"

# (slug, name, license, license_detail, domain, summary)
ACCEPTED = [
    ("AKMessi/rlm-paper-implementation", "rlm-paper-implementation", "MIT", "MIT License text found", "long-context", "Recursive Language Model (10M+ tokens)."),
    ("Agripp87/memoria_mcp", "memoria_mcp", "Apache-2.0", "Apache License 2.0 text found", "memory", "Persistent, plain-text memory over MCP (Markdown)."),
    ("AlekseiMarchenko/agent-memory-benchmark", "agent-memory-benchmark", "Apache-2.0", "Apache License 2.0 text found", "benchmark", "Definitive benchmark for agent memory systems."),
    ("BAI-LAB/MemoryOS", "MemoryOS", "Apache-2.0", "Apache License 2.0 text found", "memory", "Hierarchical memory management (OS-inspired)."),
    ("CaviraOSS/LongMemory", "LongMemory", "Apache-2.0", "Apache License 2.0 text found", "memory", "TypeScript Hydrograph memory engine."),
    ("EfficientContext/ContextPilot", "ContextPilot", "Apache-2.0", "Apache License 2.0 text found", "long-context", "Accelerating long context inference with optimization."),
    ("EverMind-AI/EverMemOS", "EverMemOS", "Apache-2.0", "Apache License 2.0 text found", "memory", "Self-organizing memory operating system."),
    ("Felo-Inc/memclaw", "memclaw", "MIT", "MIT License text found", "memory", "Governed shared memory for AI agent fleets."),
    ("Gentleman-Programming/engram", "engram", "MIT", "MIT License text found", "memory", "Go binary + SQLite memory for coding agents."),
    ("Glitch-Cat-Club/graph-memory-starter", "graph-memory-starter", "MIT", "MIT License text found", "rag-graph", "Knowledge-graph memory on SQLite tables."),
    ("GuyMannDude/mnemo-cortex", "mnemo-cortex", "MIT", "MIT License text found", "memory", "Cognitive coprocessor with active, local memory."),
    ("MemMachine/MemMachine", "MemMachine", "Apache-2.0", "Apache License 2.0 text found", "memory", "Interoperable memory layer with extensible storage."),
    ("MemPalace/mempalace", "mempalace", "MIT", "MIT License text found", "memory", "Open-source AI memory system with ChromaDB."),
    ("ModernRelay/omnigraph", "omnigraph", "MIT", "MIT License text found", "rag-graph", "Object-storage-native graph engine for agent memory."),
    ("Open330/context-compress", "context-compress", "MIT", "MIT License text found", "long-context", "Agent-driven context compression with FTS5."),
    ("PFCLEEAI/efficient-context-RAG", "efficient-context-RAG", "MIT", "MIT License text found", "long-context", "Progressive loading + semantic RAG."),
    ("Puppyone/puppyone", "puppyone", "Apache-2.0", "Apache License 2.0 text found", "memory", "Filesystem-shaped agent memory with auto-versioning."),
    ("Sahil-SS9/Toolaria", "Toolaria", "MIT", "MIT License text found", "long-context", "Proof tool for context management."),
    ("SuanmoSuanyangTechnology/MemoryBear", "MemoryBear", "Apache-2.0", "Apache License 2.0 text found", "memory", "Memory layer with human-like episodic and semantic recall."),
    ("Taha-azizi/contextpress", "contextpress", "Apache-2.0", "Apache License 2.0 text found", "long-context", "Context compression with token budget enforcement."),
    ("Tencent/TencentDB-Agent-Memory", "TencentDB-Agent-Memory", "MIT", "MIT terms in custom Tencent license header", "memory", "Team-level memory hub for AI agents."),
    ("agent-memory-atlas-archive/codexofc--kept", "codexofc--kept", "Apache-2.0", "Apache License 2.0 text found", "memory", "Local semantic memory for coding agents (Rust)."),
    ("agentscope-ai/ReMe", "ReMe", "Apache-2.0", "Apache License 2.0 text found", "memory", "Memory management kit for agents."),
    ("akitaonrails/ai-memory", "ai-memory", "MIT", "MIT License text found", "memory", "Long-term memory for agent coding CLIs."),
    ("backnotprop/prompt-tower", "prompt-tower", "AGPL-3.0", "AGPL-3.0 text found - adapter only, no upstream code copied", "long-context", "Context management for long-context LLMs."),
    ("basicmachines-co/basic-memory", "basic-memory", "AGPL-3.0", "AGPL-3.0 text found - adapter only, no upstream code copied", "memory", "Local-first Markdown memory over MCP."),
    ("doobidoo/mcp-memory-service", "mcp-memory-service", "Apache-2.0", "Apache License 2.0 text found", "memory", "Universal MCP memory service with semantic search."),
    ("garrytan/gbrain", "gbrain", "MIT", "MIT License text found", "rag-graph", "Local-first memory with Postgres + pgvector."),
    ("gingugu/gingugu", "gingugu", "MIT", "MIT License text found", "memory", "Local MCP server for long-term persistent memory."),
    ("jia-gao/leanctx", "leanctx", "MIT", "MIT License text found", "long-context", "Production-grade LLM context compression tool."),
    ("liliang-cn/cortexdb", "cortexdb", "MIT", "MIT License text found", "rag-graph", "AI memory + knowledge graph in one SQLite file."),
    ("moorcheh-ai/memanto", "memanto", "Apache-2.0", "Apache License 2.0 text found", "memory", "Typed semantic memory with information-theoretic retrieval."),
    ("oceanbase/PowerMem", "PowerMem", "Apache-2.0", "Apache License 2.0 text found", "memory", "Self-evolving memory with hybrid retrieval and decay."),
    ("omega-memory/omega-memory", "omega-memory", "Apache-2.0", "Apache License 2.0 text found", "memory", "MCP server exposing 25 memory tools."),
    ("qualixar/superlocalmemory", "superlocalmemory", "AGPL-3.0", "AGPL-3.0 text found - adapter only, no upstream code copied", "memory", "MCP server and plugins for cross-session memory."),
    ("ranxianglei/billion-context", "billion-context", "MIT", "MIT License text found", "long-context", "Compresses conversation into layered summaries."),
    ("remete618/widemem-ai", "widemem-ai", "Apache-2.0", "Apache License 2.0 text found", "memory", "Lightweight memory layer with importance scoring."),
    ("sachitrafa/cognitive-ai-memory", "cognitive-ai-memory", "CC-BY", "Creative Commons license text found", "memory", "Ebbinghaus-based persistent memory for Claude."),
    ("shaneholloman/mcp-knowledge-graph", "mcp-knowledge-graph", "MIT", "MIT License text found", "rag-graph", "MCP server for knowledge graph storage."),
    ("sujingkpo/dsh-smart-compact", "dsh-smart-compact", "MIT", "MIT License text found", "long-context", "Multi-topic intelligent context compression."),
    ("topoteretes/cognee-integrations", "cognee-integrations", "Apache-2.0", "Apache License 2.0 text found", "memory", "Integrations for Cognee's graph-vector memory."),
    ("trustgraph-ai/trustgraph", "trustgraph", "Apache-2.0", "Apache License 2.0 text found", "rag-graph", "Governance platform built around context graphs."),
    ("tuancookiez-hub/HyAtlas-Memory", "HyAtlas-Memory", "Apache-2.0", "Apache License 2.0 text found", "memory", "Go memory server with embedded vector store."),
    ("wangyu-ustc/MemoryLLM", "MemoryLLM", "MIT", "MIT License text found", "long-context", "Latent-space memory architecture with long-term store."),
    ("ylc0919/graph-memory", "graph-memory", "MIT", "MIT License text found", "rag-graph", "Knowledge Graph Context Engine for OpenClaw."),
    ("zensation-ai/zenbrain", "zenbrain", "Apache-2.0", "Apache License 2.0 text found", "memory", "7-layer neuroscience-inspired memory architecture."),
]

# Reference-only (no usable license -> no adapter, established policy):
BLOCKED_NO_LICENSE = [
    "Compartment/compartment", "ReinerBRO/HeLa-Mem", "genglinliu/PMBench",
    "growth-kinetics/diffmem", "menik1126/ParallelComp", "thu-coai/Glyph",
]


def main() -> int:
    sys.path.insert(0, str(ROOT))
    from brain import empire_repos as er

    specs = er.specs()
    existing = {s["slug"].lower() for s in specs}
    nums = {s["num"] for s in specs}
    next_num = max(nums) + 1 if nums else 1
    doms = set(er.DOMAIN_OPS)

    rows, skipped = [], []
    for slug, name, lic, detail, dom, summary in ACCEPTED:
        if slug.lower() in existing:
            skipped.append(slug)
            continue
        assert dom in doms, f"unknown domain {dom}"
        assert next_num not in nums, f"num collision {next_num}"
        rows.append({
            "num": next_num, "slug": slug, "name": name, "license": lic,
            "domain": dom, "summary": summary, "extra_ops": [],
            "link_status": "ok", "license_verified": True,
            "license_detail": detail,
        })
        nums.add(next_num)
        next_num += 1

    if not rows:
        print("nothing to add")
        return 0

    # backup + append to specs json
    shutil.copy2(SPECS, SPECS.with_suffix(".backup_before_memory54_2026-12-07.json"))
    raw = json.loads(SPECS.read_text(encoding="utf-8"))
    raw.extend(rows)
    SPECS.write_text(json.dumps(raw, indent=1, ensure_ascii=False), encoding="utf-8")

    # extend canon (programme_extensions EXTRA_SLUGS)
    ext_src = EXT.read_text(encoding="utf-8")
    if ext_src.rstrip().endswith(")"):
        block = "\n    # --- batch memory54 (Hassan approved, 2026-12-07) ---\n" + "".join(
            f'    "{s}",\n' for s in (r["slug"] for r in rows))
        idx = ext_src.rstrip().rfind(")")
        ext_src = ext_src[:idx] + block + ext_src[idx:]
        EXT.write_text(ext_src, encoding="utf-8")

    print(f"specs appended: {len(rows)} (nums {rows[0]['num']}..{rows[-1]['num']})")
    print(f"already-specced skipped: {skipped}")
    print(f"blocked-no-license (reference-only): {BLOCKED_NO_LICENSE}")
    print("NEXT: python scripts/gen_empire_modules.py && python scripts/build_empire_manifest.py")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
