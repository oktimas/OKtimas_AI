"""Wave 98 registry — 12 repos one-by-one status registry (OKTIMAS).
Agent resource guides + core infra wave.
ns = OKTIMAS memory namespace dedicated to that integration (w98_<id>).
Registered via brain.memory_layer.mem_add. Idempotent.
"""
from __future__ import annotations
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from brain import memory_layer as ml
REPOS = [
    ("awesome-agents-kyrolabs", "https://github.com/kyrolabs/awesome-agents"),
    ("awesome-mcp-servers", "https://github.com/punkpeye/awesome-mcp-servers"),
    ("awesome-llm-apps", "https://github.com/Shubhamsaboo/awesome-llm-apps"),
    ("GenAI_Agents", "https://github.com/NirDiamant/GenAI_Agents"),
    ("ai-agents-for-beginners", "https://github.com/microsoft/ai-agents-for-beginners"),
    ("500-AI-Agents-Projects", "https://github.com/ashishpatel26/500-AI-Agents-Projects"),
    ("Prompt-Engineering-Guide", "https://github.com/dair-ai/Prompt-Engineering-Guide"),
    ("awesome-chatgpt-prompts", "https://github.com/f/awesome-chatgpt-prompts"),
    ("system-prompts-and-models-of-ai-tools", "https://github.com/x1xhlol/system-prompts-and-models-of-ai-tools"),
    ("fastapi", "https://github.com/tiangolo/fastapi"),
    ("next.js", "https://github.com/vercel/next.js"),
    ("docker-compose", "https://github.com/docker/compose"),
]
def register_all() -> dict:
    """Register all repos in memory layer ns=w98_<id> — one by one."""
    done, skipped = 0, 0
    for rid, url in REPOS:
        ns = f"w98_{rid}"
        existing = ml.mem_search(url, ns=ns, k=1)
        if "registered" in existing or url in existing:
            skipped += 1
            continue
        ml.mem_add(f"registered {rid} :: {url}", ns=ns)
        done += 1
    return {"total": len(REPOS), "registered": done, "already": skipped}
def status() -> str:
    r = register_all()
    missing = [rid for rid, url in REPOS
               if not (url in ml.mem_search(url, ns=f"w98_{rid}", k=1)
                       or "registered" in ml.mem_search(url, ns=f"w98_{rid}", k=1))]
    if not missing:
        return (f"Wave98 registry: {r['total']}/{len(REPOS)} repos registered"
                f" — 100% COMPLETE (already={r['already']})")
    return f"Wave98 registry: missing {len(missing)}: {missing[:10]}"
if __name__ == "__main__":
    print(status())
