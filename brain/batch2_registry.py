"""Batch-2 tool registrations (16 repos), installed into the existing registry.

Kept in a separate file so large registry rewrites don't fight OneDrive.
`brain/tool_registry.py` only calls install(TOOLS) at the end.
"""
from typing import Any, Dict

REPOS = ("lancedb", "pinecone", "graphrag", "neo4j", "neo4j_graphrag",
         "memgraph", "sentence_transformers", "flagembedding", "rerankers",
         "colbert", "llmlingua", "gptcache", "redis", "locomo",
         "rag_techniques", "prompt_guide")


def _bridge(repo: str):
    def call(op="check", text="", payload="", k=4, name=""):
        from brain.repo_batch2 import tool_batch2
        return tool_batch2(op=op, repo=repo, text=text, payload=payload,
                           k=k, name=name)
    call.__name__ = "tool_" + repo
    return call


TOOLS_BATCH2: Dict[str, Dict[str, Any]] = {
    r: {"func": _bridge(r),
        "desc": r + " native port (repo_batch2, stdlib-only/offline): "
                "check | stats | add | index | search | query | run. Local state.",
        "params": ["op", "text", "payload", "k", "name"]}
    for r in REPOS
}


def install(tools: Dict[str, Dict[str, Any]]) -> int:
    added = 0
    for name, spec in TOOLS_BATCH2.items():
        if name not in tools:
            tools[name] = spec
            added += 1
    return added
